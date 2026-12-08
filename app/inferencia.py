"""Inferencia con la CNN de train/starter_notebook.ipynb."""

from datetime import datetime
from functools import cache
from pathlib import Path
from threading import Lock

import numpy as np
import torch
from torch import nn
from torch.nn import functional as F

if __package__:
    from .gfs_forecast import make_windows
else:
    from gfs_forecast import make_windows


_ROOT = Path(__file__).resolve().parent.parent
_WEIGHTS_PATH = _ROOT / "models" / "modelo.pt"
_STATS_PATH = _ROOT / "models" / "norm_stats.npz"
_STATIC_PATH = _ROOT / "data" / "static.npz"
_LOAD_LOCK = Lock()
_INPUT_SHAPE = (3, 17, 13, 4)
_OUTPUT_SHAPE = (70, 35, 4)
_BATCH_SIZE = 128


class _StarterNet(nn.Module):
    def __init__(self, grid, dem):
        super().__init__()
        self.register_buffer("grid", grid, persistent=False)
        self.register_buffer("dem", dem, persistent=False)
        # Los nombres de las capas coinciden con el state_dict del starter.
        self.enc = nn.Sequential(
            nn.Conv2d(14, 64, 3, padding=1),
            nn.GELU(),
            nn.Conv2d(64, 64, 3, padding=1),
            nn.GELU(),
        )
        self.static = nn.Parameter(torch.zeros(1, 8, 70, 35))
        self.dec = nn.Sequential(
            nn.Conv2d(73, 64, 3, padding=1),
            nn.GELU(),
            nn.Conv2d(64, 64, 3, padding=1),
            nn.GELU(),
            nn.Conv2d(64, 4, 1),
        )

    def forward(self, x, hours):
        batch_size = x.shape[0]
        x = x.permute(0, 1, 4, 2, 3).reshape(batch_size, 12, 17, 13)
        angle = 2 * np.pi * hours / 24
        hour_channels = torch.stack([angle.sin(), angle.cos()], dim=1)
        hour_channels = hour_channels[:, :, None, None].expand(batch_size, 2, 17, 13)
        features = self.enc(torch.cat([x, hour_channels], dim=1))
        features = F.grid_sample(
            features, self.grid.expand(batch_size, -1, -1, -1), align_corners=True
        )
        dem = self.dem.expand(batch_size, -1, -1, -1)
        static = self.static.expand(batch_size, -1, -1, -1)
        return self.dec(torch.cat([features, dem, static], dim=1)).permute(0, 2, 3, 1)


def _load_model(device, static_path):
    with np.load(static_path) as static:
        gfs_lats, gfs_lons = static["gfs_lats"], static["gfs_lons"]
        lat, lon = np.meshgrid(static["wrf_lats"], static["wrf_lons"], indexing="ij")
        gy = (lat - gfs_lats[0]) / (gfs_lats[-1] - gfs_lats[0]) * 2 - 1
        gx = (lon - gfs_lons[0]) / (gfs_lons[-1] - gfs_lons[0]) * 2 - 1
        grid = torch.tensor(np.stack([gx, gy], axis=-1)[None], dtype=torch.float32)
        dem = static["dem"]
        dem = torch.tensor((dem - dem.mean()) / dem.std(), dtype=torch.float32)[None, None]

    model = _StarterNet(grid, dem)
    weights = torch.load(_WEIGHTS_PATH, map_location="cpu", weights_only=True)
    model.load_state_dict(weights, strict=True)
    return model.to(device).eval()


@cache
def _load_inference(static_path):
    expected_shapes = {
        "mu_x": (4,),
        "sd_x": (4,),
        "clim_all": (24, *_OUTPUT_SHAPE),
        "anom_sd": (4,),
    }
    try:
        with np.load(_STATS_PATH) as archive:
            stats = {}
            for name, shape in expected_shapes.items():
                if name not in archive:
                    raise ValueError(f"Falta {name} en {_STATS_PATH}.")
                value = np.asarray(archive[name], dtype=np.float32)
                if value.shape != shape or not np.isfinite(value).all():
                    raise ValueError(f"{name} debe tener forma {shape} y valores finitos.")
                stats[name] = value
    except FileNotFoundError as exc:
        raise FileNotFoundError(
            f"Falta {_STATS_PATH}. Exporta mu_x, sd_x, clim_all y anom_sd "
            "del entrenamiento que produjo modelo.pt."
        ) from exc
    if np.any(stats["sd_x"] <= 0):
        raise ValueError("sd_x debe tener valores positivos.")

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = _load_model(device, static_path)
    climatology = torch.as_tensor(stats["clim_all"], device=device)
    anomaly_scale = torch.as_tensor(stats["anom_sd"], device=device)
    return model, device, stats["mu_x"], stats["sd_x"], climatology, anomaly_scale


def predict(Xw, times, *, static_path=_STATIC_PATH):
    """Convierte ventanas GFS y fechas UTC (YYYYMMDDHH) a mapas WRF float32.

    Recibe (N, 3, 17, 13, 4) con fila 0 al norte y devuelve (N, 70, 35, 4)
    con fila 0 al sur. Los canales son RH (%), T (K), U y V (m/s).
    """
    Xw = np.asarray(Xw, dtype=np.float32)
    times = np.asarray(times, dtype=str)
    if Xw.ndim != 5 or Xw.shape[1:] != _INPUT_SHAPE:
        raise ValueError(f"Xw debe tener forma (N, 3, 17, 13, 4), recibió {Xw.shape}.")
    if times.shape != (len(Xw),):
        raise ValueError("times debe contener una fecha UTC por ventana de Xw.")
    try:
        if any(len(time) != 10 or not time.isdecimal() for time in times):
            raise ValueError("Fecha fuera de formato.")
        hours = [datetime.strptime(time, "%Y%m%d%H").hour for time in times]
    except ValueError as exc:
        raise ValueError("Las fechas de times deben usar el formato UTC YYYYMMDDHH.") from exc
    if not hours:
        return np.empty((0, *_OUTPUT_SHAPE), dtype=np.float32)

    # Evita inicializaciones simultáneas en la primera llamada de la app.
    with _LOAD_LOCK:
        model, device, mean, std, climatology, anomaly_scale = _load_inference(
            Path(static_path).resolve()
        )

    output = np.empty((len(Xw), *_OUTPUT_SHAPE), dtype=np.float32)
    with torch.inference_mode():
        for start in range(0, len(Xw), _BATCH_SIZE):
            batch = slice(start, start + _BATCH_SIZE)
            x = torch.as_tensor((Xw[batch] - mean) / std, device=device)
            h = torch.tensor(hours[batch], dtype=torch.long, device=device)
            anomaly = model(x, h.float())
            output[batch] = (climatology[h] + anomaly * anomaly_scale).cpu().numpy()
    return output


def predict_pronostico(X, times, *, static_path=_STATIC_PATH):
    """Recibe la serie GFS sin ventanas y devuelve un mapa WRF por fecha UTC."""
    X = np.asarray(X, dtype=np.float32)
    times = np.asarray(times, dtype=str)
    if X.ndim != 4 or X.shape[1:] != _INPUT_SHAPE[1:]:
        raise ValueError(f"X debe tener forma (N, 17, 13, 4), recibió {X.shape}.")
    if times.shape != (len(X),):
        raise ValueError("times debe contener una fecha UTC por mapa GFS.")
    Xw, times = make_windows(X, times, k=_INPUT_SHAPE[0])
    return predict(Xw, times, static_path=static_path)
