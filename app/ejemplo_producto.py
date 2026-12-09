"""Genera pronósticos WRF y un mapa de heladas.

    python app/ejemplo_producto.py --horas 48
    python app/ejemplo_producto.py --ensemble runs/full_big36_ctx/members.json --horas 48
    python app/ejemplo_producto.py --desde 2026-07-01 --hasta 2026-07-02

Escribe prediccion.npz y alerta_heladas.png en app/salidas/.
"""
import argparse
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile

import numpy as np

APP = Path(__file__).resolve().parent          # carpeta app/
RAIZ = APP.parent                                # raíz del repositorio

if not __package__:
    sys.path.insert(0, str(RAIZ))

from app.gfs_forecast import get_gfs_forecast
from app.inferencia import predict_pronostico


def alerta_heladas(Y, times, umbral_c=0.0):
    """Para cada píxel: ¿habrá helada en el periodo? y la hora (Lima) de la mínima."""
    T_c = Y[..., 1] - 273.15                               # (N, 70, 35)
    tmin = T_c.min(axis=0)
    hora_min = np.asarray(times)[T_c.argmin(axis=0)]
    helada = tmin < umbral_c
    return tmin, hora_min, helada


def a_hora_lima(t_utc):
    return (datetime.strptime(str(t_utc), "%Y%m%d%H") - timedelta(hours=5)).strftime("%a %d/%m %H:00")


def guardar_mapa(tmin, helada, static, titulo, ruta):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    lats, lons = static["wrf_lats"], static["wrf_lons"]
    ext = [lons.min(), lons.max(), lats.min(), lats.max()]
    fig, ax = plt.subplots(1, 2, figsize=(9, 8), constrained_layout=True)
    im = ax[0].imshow(tmin, origin="lower", extent=ext, cmap="coolwarm")   # origin=lower: fila 0 = sur
    ax[0].set_title("Temperatura mínima (°C)")
    fig.colorbar(im, ax=ax[0], shrink=0.7)
    ax[1].imshow(static["dem"], origin="lower", extent=ext, cmap="gray")
    ax[1].contourf(np.linspace(ext[0], ext[1], tmin.shape[1]), np.linspace(ext[2], ext[3], tmin.shape[0]),
                   helada.astype(float), levels=[0.5, 1.5], colors=["#4aa3ff"], alpha=0.6)
    ax[1].set_title("Zonas con helada (azul) sobre el relieve")
    for a in ax:
        a.set_xlabel("Longitud"); a.set_ylabel("Latitud")
    fig.suptitle(titulo)
    fig.savefig(ruta, dpi=130)
    plt.close(fig)


def guardar_prediccion(ruta, Y, times, *, modelo):
    """Publica el archivo completo para que la API nunca lea una escritura parcial."""
    if not len(times) or Y.shape != (len(times), 70, 35, 4) or not np.isfinite(Y).all():
        raise ValueError("El modelo debe devolver un mapa WRF válido por fecha.")
    Y = Y.copy()
    np.clip(Y[..., 0], 0, 100, out=Y[..., 0])
    with NamedTemporaryFile(dir=ruta.parent, suffix=".npz", delete=False) as archivo:
        temporal = Path(archivo.name)
    try:
        np.savez_compressed(temporal, Y=Y, times=times, modelo=modelo)
        temporal.replace(ruta)
    finally:
        temporal.unlink(missing_ok=True)


def pronostico_ensemble(ensemble, horas, desde=None, hasta=None):
    if desde:
        inicio = date.fromisoformat(desde)
        fin = date.fromisoformat(hasta or desde)
        if fin < inicio:
            raise ValueError("--hasta debe ser igual o posterior a --desde.")
        X, times = get_gfs_forecast(
            start_date=(inicio - timedelta(days=(ensemble.past_hours + 23) // 24)).isoformat(),
            end_date=(fin + timedelta(days=(ensemble.future_hours + 23) // 24)).isoformat(),
        )
        primero = inicio.strftime("%Y%m%d") + "00"
        siguiente = (fin + timedelta(days=1)).strftime("%Y%m%d") + "00"
    else:
        inicio = datetime.now(timezone.utc)
        X, times = get_gfs_forecast(
            forecast_hours=horas + ensemble.future_hours,
            past_hours=ensemble.past_hours,
            cache_path=str(APP / "gfs_cache.npz"),
        )
        primero = inicio.strftime("%Y%m%d%H")
        siguiente = (inicio + timedelta(hours=horas)).strftime("%Y%m%d%H")
    indices = np.flatnonzero((times >= primero) & (times < siguiente))
    if not len(indices):
        raise RuntimeError("GFS no devolvió horas completas dentro del periodo solicitado.")
    print(f"Ensemble {ensemble.nombre}: {len(ensemble.members)} miembros, {len(indices)} horas.", flush=True)
    return ensemble.predict(X, times, indices=indices), times[indices]


def main():
    ap = argparse.ArgumentParser(description="Ejemplo de producto: alerta de heladas")
    ap.add_argument("--static", default=str(RAIZ / "data" / "static.npz"), help="ruta a static.npz (de Kaggle)")
    ap.add_argument("--horas", type=int, default=48, help="horas de pronóstico hacia adelante")
    ap.add_argument("--desde", help="fecha pasada YYYY-MM-DD (opcional)")
    ap.add_argument("--hasta", help="fecha pasada YYYY-MM-DD (opcional)")
    ap.add_argument("--ensemble", type=Path, help="ruta a members.json del ensemble")
    a = ap.parse_args()
    if a.horas < 1:
        ap.error("--horas debe ser positivo.")

    static_path = Path(a.static).resolve()
    if not static_path.is_file():
        raise SystemExit(f"No encuentro {a.static}. Baja la data de Kaggle a la carpeta data/ (ver README).")
    with np.load(static_path) as archivo:
        static = dict(archivo)
    if a.ensemble:
        from app.ensemble import Ensemble

        ensemble = Ensemble(a.ensemble, static_path)
        Y, times = pronostico_ensemble(ensemble, a.horas, a.desde, a.hasta)
        modelo = ensemble.nombre
    else:
        if a.desde:
            X, times = get_gfs_forecast(start_date=a.desde, end_date=a.hasta or a.desde)
        else:
            X, times = get_gfs_forecast(forecast_hours=a.horas, cache_path=str(APP / "gfs_cache.npz"))
        if len(times) == 0:
            raise SystemExit("GFS no devolvió horas completas para generar el pronóstico.")
        Y = predict_pronostico(X, times, static_path=static_path)
        modelo = "baseline"

    salidas = APP / "salidas"
    salidas.mkdir(exist_ok=True)
    guardar_prediccion(salidas / "prediccion.npz", Y, times, modelo=modelo)
    tmin, hora_min, helada = alerta_heladas(Y, times)
    ruta = salidas / "alerta_heladas.png"
    periodo = f"{a_hora_lima(times[0])} a {a_hora_lima(times[-1])} (hora de Lima)"
    guardar_mapa(tmin, helada, static, f"Alerta de heladas · {periodo}", ruta)

    print(f"Periodo: {periodo}")
    print(f"Temperatura mínima en el dominio: {tmin.min():.1f} °C")
    print(f"Zonas con helada: {100 * helada.mean():.0f}% del territorio")
    if helada.any():
        i, j = np.unravel_index(tmin.argmin(), tmin.shape)
        print(f"Punto más frío: lat {static['wrf_lats'][i]:.2f}, lon {static['wrf_lons'][j]:.2f}, "
              f"{static['dem'][i, j]:.0f} m, {tmin[i, j]:.1f} °C el {a_hora_lima(hora_min[i, j])}")
    print("Mapa guardado en", ruta)


if __name__ == "__main__":
    main()
