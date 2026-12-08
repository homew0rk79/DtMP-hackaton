"""Inferencia con las corridas exportadas por train/experimentos.py."""

import json
from pathlib import Path

import numpy as np
import torch

from train import experimentos as runner


class Ensemble:
    def __init__(self, manifest, static_path):
        manifest = Path(manifest).resolve()
        self.runs = manifest.parent.parent
        self.nombre = manifest.parent.name
        names = json.loads(manifest.read_text(encoding="utf-8"))
        if (not isinstance(names, list) or not names
                or any(not isinstance(n, str) or not n or n in {".", ".."}
                       or Path(n).name != n or ":" in n for n in names)
                or len(set(names)) != len(names)):
            raise ValueError(f"Lista de miembros inválida en {manifest}.")

        self.members = []
        for name in names:
            folder = self.runs / name
            for filename in ("config.json", "model.pt", "stats.npz"):
                if not (folder / filename).is_file():
                    raise FileNotFoundError(folder / filename)
            config = json.loads((folder / "config.json").read_text(encoding="utf-8"))
            lags = tuple(int(lag) for lag in config.get("lags", "2,1,0").split(","))
            if config["name"] != name or lags.count(0) != 1:
                raise ValueError(f"Configuración inconsistente en {folder / 'config.json'}.")
            self.members.append((folder, config, lags))

        self.past_hours = max(max(lags) for _, _, lags in self.members)
        self.future_hours = max(-min(lags) for _, _, lags in self.members)
        with np.load(static_path, allow_pickle=False) as static:
            self.grid = runner.make_grid(static)

    def _predict_member(self, folder, config, lags, windows, times, device, batch_size):
        with np.load(folder / "stats.npz", allow_pickle=False) as stats:
            mean, std = stats["mu_x"], stats["sd_x"]
            r_mean, r_std = stats["r_mu"], stats["r_sd"]
            static = stats["static"]
            clim = stats["clim"]

        normalized = (windows - mean) / std
        dyn = runner.interp(normalized, self.grid)
        scalars = runner.scalars(times, config.get("doy", False))
        ctx, ctx_map = config.get("ctx", False), config.get("ctx_map", "none")
        gfs = None
        if ctx or ctx_map != "none":
            gfs = np.ascontiguousarray(
                normalized.transpose(0, 1, 4, 2, 3).reshape(len(times), -1, 17, 13)
            )

        if config["target"] == "clim":
            base = clim[runner.hour(times)]
        elif config["target"] == "gfs":
            interpolated = dyn[:, lags.index(0)] * std[:, None, None] + mean[:, None, None]
            base = interpolated.transpose(0, 2, 3, 1)
        else:
            raise ValueError(f"Base de predicción desconocida en {folder}.")

        model = runner.Downscaler(
            config["model"], static, scalars.shape[1], config["width"], config["aux_dem"],
            n_t=len(lags), p=config.get("dropout", 0.0), ctx=ctx, ctx_map=ctx_map, grid=self.grid,
        )
        state = torch.load(folder / "model.pt", map_location="cpu", weights_only=True)
        model.load_state_dict(state)
        del state
        return runner.predict(model.to(device), dyn, scalars, base, r_mean, r_std, device,
                              G=gfs, bs=batch_size)

    def predict(self, X, times, *, indices=None, on_member=None):
        """Promedia mapas físicos. Conserva las horas de contexto fuera de indices."""
        X = np.asarray(X, dtype=np.float32)
        times = np.asarray(times, dtype=str)
        if X.ndim != 4 or X.shape[1:] != (17, 13, 4) or times.shape != (len(X),):
            raise ValueError("Se espera una serie GFS (N, 17, 13, 4) con N fechas UTC.")
        indices = np.arange(len(times)) if indices is None else np.asarray(indices)
        target_times = times[indices]
        if len(target_times) == 0:
            return np.empty((0, 70, 35, 4), dtype=np.float32)

        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        batch_size = 32 if device.type == "cuda" else 8
        windows = {}
        total = np.zeros((len(target_times), 70, 35, 4), dtype=np.float32)
        for folder, config, lags in self.members:
            if lags not in windows:
                windows[lags] = runner.windows(X, times, lags)[indices]
            total += self._predict_member(
                folder, config, lags, windows[lags], target_times, device, batch_size,
            )
            if on_member is not None:
                on_member(folder.name)
        total /= len(self.members)
        return total
