"""
API del producto · Hackathon IA PUCP 2026

Lee las predicciones ya calculadas (app/salidas/prediccion.npz) y el relieve
(data/static.npz) y las entrega como JSON. NO descarga el GFS ni corre el modelo:
eso lo hace el pipeline (por ahora, app/ejemplo_producto.py).

Si el pipeline vuelve a generar prediccion.npz, la API lo recarga sola en la
siguiente consulta (compara la fecha de modificación del archivo).

Uso (desde la raíz del repositorio, con el venv activo):
    pip install fastapi uvicorn numpy
    uvicorn app.api.main:app --reload
    abre http://127.0.0.1:8000/docs
"""
import json
import os
import sys
import threading
import time
from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.scripts.rancha import UMBRAL_HR, UMBRAL_HR_MARGEN, evaluar

# ---------------------------------------------------------------------------
# Rutas (relativas a la raíz del repo, funcione desde donde se lance)
# ---------------------------------------------------------------------------
RAIZ = Path(__file__).resolve().parents[2]            # app/api/main.py -> raíz
STATIC_PATH = RAIZ / "data" / "static.npz"
PRED_PATH = RAIZ / "app" / "salidas" / "prediccion.npz"
FRONT_DIST = RAIZ / "app" / "frontend" / "dist"       # React compilado (npm run build)
ZONAS_PATH = RAIZ / "app" / "zonas.json"             # comunidades: nombre, lat, lon

# Variables: índice en la última dimensión de Y y unidad para mostrar
VARIABLES = {
    "RH": {"idx": 0, "unidad": "%", "nombre": "Humedad relativa"},
    "T": {"idx": 1, "unidad": "°C", "nombre": "Temperatura"},
    "U": {"idx": 2, "unidad": "m/s", "nombre": "Viento oeste→este"},
    "V": {"idx": 3, "unidad": "m/s", "nombre": "Viento sur→norte"},
    "VEL": {"idx": None, "unidad": "m/s", "nombre": "Velocidad del viento"},
}
UMBRAL_HELADA_C = 0.0


# ---------------------------------------------------------------------------
# Carga de datos
# ---------------------------------------------------------------------------
def a_hora_lima(t_utc: str) -> str:
    """'2026120208' (UTC) -> '2026-12-02 03:00' (Lima, UTC-5)."""
    return (datetime.strptime(str(t_utc), "%Y%m%d%H") - timedelta(hours=5)).strftime("%Y-%m-%d %H:00")


def cargar_static(app: FastAPI):
    if not STATIC_PATH.exists():
        raise RuntimeError(f"No encuentro {STATIC_PATH}. Baja static.npz de Kaggle a data/.")
    s = np.load(STATIC_PATH)
    app.state.lats = s["wrf_lats"].astype(float)     # (70,) sur -> norte
    app.state.lons = s["wrf_lons"].astype(float)     # (35,) oeste -> este
    app.state.dem = s["dem"].astype(float)           # (70, 35) metros


def cargar_prediccion(app: FastAPI):
    """Carga prediccion.npz si existe. Si no, deja Y = None (la API responde 503)."""
    app.state.Y = None
    app.state.times = None
    app.state.pred_mtime = None
    if not PRED_PATH.exists():
        return
    p = np.load(PRED_PATH)
    Y = p["Y"].astype(np.float32)
    if Y.ndim != 4 or Y.shape[1:] != (70, 35, 4):
        raise RuntimeError(f"prediccion.npz tiene forma {Y.shape}, se esperaba (N, 70, 35, 4)")
    app.state.Y = Y
    app.state.times = [str(t) for t in p["times"]]
    app.state.pred_mtime = PRED_PATH.stat().st_mtime


def datos(app: FastAPI):
    """Devuelve Y y times, recargando el archivo si el pipeline lo actualizó."""
    if PRED_PATH.exists() and PRED_PATH.stat().st_mtime != app.state.pred_mtime:
        anterior = (app.state.Y, app.state.times, app.state.pred_mtime)
        try:
            cargar_prediccion(app)
        except Exception as e:
            # Archivo a medio escribir (el actualizador lo está guardando) o dañado:
            # se sigue con el pronóstico anterior y se reintenta en la próxima consulta.
            app.state.Y, app.state.times, app.state.pred_mtime = anterior
            print(f"[api] No se pudo recargar prediccion.npz, se usa el anterior: {e!r}", flush=True)
    if app.state.Y is None:
        raise HTTPException(503, "Aún no hay predicciones. Si la actualización automática está activa, "
                                 "espera unos segundos; si no, corre: python app/ejemplo_producto.py --horas 48")
    return app.state.Y, app.state.times


# ---------------------------------------------------------------------------
# Utilidades
# ---------------------------------------------------------------------------
def campo_variable(Y: np.ndarray, var: str) -> np.ndarray:
    """Extrae una variable en unidades para mostrar. Y: (..., 4) -> (...)."""
    if var == "T":
        return Y[..., 1] - 273.15
    if var == "VEL":
        return np.hypot(Y[..., 2], Y[..., 3])
    return Y[..., VARIABLES[var]["idx"]]


def a_json(a: np.ndarray, dec: int = 2):
    """np.ndarray -> listas de Python. NaN/inf -> None (JSON no los acepta)."""
    a = np.round(a.astype(float), dec)
    return np.where(np.isfinite(a), a, None).tolist()


def pixel_mas_cercano(app: FastAPI, lat: float, lon: float):
    lats, lons = app.state.lats, app.state.lons
    margen = 0.05
    if not (lats.min() - margen <= lat <= lats.max() + margen and lons.min() - margen <= lon <= lons.max() + margen):
        raise HTTPException(404, f"({lat}, {lon}) está fuera del dominio del modelo")
    return int(np.abs(lats - lat).argmin()), int(np.abs(lons - lon).argmin())


def validar_var(var: str) -> str:
    var = var.upper()
    if var not in VARIABLES:
        raise HTTPException(404, f"Variable '{var}' no existe. Usa una de: {list(VARIABLES)}")
    return var


# ---------------------------------------------------------------------------
# Actualización automática del pronóstico
# ---------------------------------------------------------------------------
# Un hilo en segundo plano revisa cada REVISION_MIN minutos la edad de prediccion.npz y,
# si tiene INTERVALO_ACTUALIZACION_H horas o más (o no existe), descarga el GFS (con caché)
# y corre el modelo con los mismos pasos que main() de app/ejemplo_producto.py (no lo modifica).
# Mientras tanto la API sigue respondiendo con el último pronóstico.
# Para desactivarlo: ACTUALIZAR_AUTOMATICO=0
INTERVALO_ACTUALIZACION_H = 3
REVISION_MIN = 10                  # cada cuánto se revisa la edad del archivo
HORAS_PRONOSTICO = 48
ACTUALIZAR_AUTOMATICO = os.getenv("ACTUALIZAR_AUTOMATICO", "1") != "0"

_lock_actualizacion = threading.Lock()
_estado_actualizacion = {"actualizando": False, "ultimo_error": None}


def edad_prediccion_h():
    """Horas desde que se generó prediccion.npz, o None si no existe."""
    if not PRED_PATH.exists():
        return None
    return (time.time() - PRED_PATH.stat().st_mtime) / 3600


def actualizar_pronostico() -> bool:
    """Descarga el GFS y corre el modelo. Devuelve True si terminó bien.
    Si ya hay una actualización en curso, no hace nada."""
    if not _lock_actualizacion.acquire(blocking=False):
        return False
    _estado_actualizacion["actualizando"] = True
    try:
        # ejemplo_producto.py importa gfs_forecast e inferencia como módulos de la carpeta app/
        carpeta_app = str(RAIZ / "app")
        if carpeta_app not in sys.path:
            sys.path.insert(0, carpeta_app)
        from gfs_forecast import get_gfs_forecast
        from inferencia import predict_pronostico
        from ejemplo_producto import guardar_prediccion

        print("[actualizador] Actualizando el pronóstico…", flush=True)
        X, times = get_gfs_forecast(forecast_hours=HORAS_PRONOSTICO,
                                    cache_path=str(RAIZ / "app" / "gfs_cache.npz"))
        if len(times) == 0:
            raise RuntimeError("GFS no devolvió horas completas")
        # Mismos pasos que main() de app/ejemplo_producto.py
        Y = predict_pronostico(X, times, static_path=STATIC_PATH)
        if Y.shape != (len(times), 70, 35, 4) or not np.isfinite(Y).all():
            raise ValueError("El modelo debe devolver un mapa WRF válido por fecha.")
        np.clip(Y[..., 0], 0, 100, out=Y[..., 0])
        PRED_PATH.parent.mkdir(exist_ok=True)
        guardar_prediccion(PRED_PATH, Y, times)   # escritura atómica
        _estado_actualizacion["ultimo_error"] = None
        print(f"[actualizador] Listo: {len(times)} horas, de {times[0]} a {times[-1]} UTC", flush=True)
        return True
    except Exception as e:
        # Sin internet, error del modelo, etc.: se registra y se sigue con el último pronóstico
        _estado_actualizacion["ultimo_error"] = repr(e)
        print(f"[actualizador] Error, se mantiene el pronóstico anterior: {e!r}", flush=True)
        return False
    finally:
        _estado_actualizacion["actualizando"] = False
        _lock_actualizacion.release()


def bucle_actualizacion():
    """Corre en un hilo aparte durante toda la vida de la API."""
    while True:
        edad = edad_prediccion_h()
        if edad is None or edad >= INTERVALO_ACTUALIZACION_H:
            actualizar_pronostico()
        time.sleep(REVISION_MIN * 60)


# ---------------------------------------------------------------------------
# App
# ---------------------------------------------------------------------------
@asynccontextmanager
async def lifespan(app: FastAPI):
    cargar_static(app)
    cargar_prediccion(app)
    cargar_zonas(app)
    if ACTUALIZAR_AUTOMATICO:
        threading.Thread(target=bucle_actualizacion, name="actualizador", daemon=True).start()
    yield


app = FastAPI(title="Hackathon IA PUCP · API de pronóstico a 3 km", version="0.1.0", lifespan=lifespan)

# Solo para desarrollo, si el frontend corre en otro puerto sin el proxy de Vite
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["GET"],
    allow_headers=["*"],
)


@app.get("/api/estado")
def estado():
    """¿Hay predicciones? ¿De cuándo son?"""
    hay = PRED_PATH.exists()
    if hay:
        datos(app)
    return {
        "hay_prediccion": hay,
        "actualizado": (datetime.fromtimestamp(app.state.pred_mtime).strftime("%Y-%m-%d %H:%M")
                        if app.state.pred_mtime else None),
        "n_horas": len(app.state.times) if app.state.times else 0,
        "desde_lima": a_hora_lima(app.state.times[0]) if app.state.times else None,
        "hasta_lima": a_hora_lima(app.state.times[-1]) if app.state.times else None,
        "actualizando": _estado_actualizacion["actualizando"],
        "ultimo_error": _estado_actualizacion["ultimo_error"],
    }


@app.get("/api/meta")
def meta():
    """Todo lo que el frontend necesita una sola vez: ejes, horas, variables, relieve."""
    _, times = datos(app)
    return {
        "lats": a_json(app.state.lats, 4),              # 70 valores, sur -> norte
        "lons": a_json(app.state.lons, 4),              # 35 valores, oeste -> este
        "horas_utc": times,
        "horas_lima": [a_hora_lima(t) for t in times],
        "variables": {k: {"unidad": v["unidad"], "nombre": v["nombre"]} for k, v in VARIABLES.items()},
        "dem": a_json(app.state.dem, 0),                # (70, 35) metros
    }


@app.get("/api/campo")
def campo(
    var: str = Query("T", description="RH, T, U, V o VEL"),
    hora: int = Query(0, ge=0, description="Índice de la hora (0 = primera)"),
):
    """Mapa 70x35 de una variable a una hora. Fila 0 = sur."""
    Y, times = datos(app)
    var = validar_var(var)
    if hora >= len(times):
        raise HTTPException(404, f"hora debe estar entre 0 y {len(times) - 1}")
    z = campo_variable(Y[hora], var)
    return {
        "var": var,
        "unidad": VARIABLES[var]["unidad"],
        "hora_utc": times[hora],
        "hora_lima": a_hora_lima(times[hora]),
        "min": round(float(np.nanmin(z)), 2),
        "max": round(float(np.nanmax(z)), 2),
        "z": a_json(z),
    }


@app.get("/api/serie")
def serie(lat: float = Query(..., description="Latitud, p. ej. -9.28"),
          lon: float = Query(..., description="Longitud, p. ej. -77.65")):
    """Serie de tiempo de todas las variables en el píxel de 3 km más cercano."""
    Y, times = datos(app)
    i, j = pixel_mas_cercano(app, lat, lon)
    punto = Y[:, i, j, :]                                 # (N, 4)
    return {
        "pixel": {"fila": i, "col": j,
                  "lat": round(float(app.state.lats[i]), 4), "lon": round(float(app.state.lons[j]), 4),
                  "altitud_m": round(float(app.state.dem[i, j]))},
        "horas_lima": [a_hora_lima(t) for t in times],
        "series": {v: a_json(campo_variable(punto, v)) for v in VARIABLES},
    }


@app.get("/api/heladas")
def heladas(umbral_c: float = UMBRAL_HELADA_C):
    """Mínima del periodo por píxel, máscara de helada y resumen (como ejemplo_producto.py)."""
    Y, times = datos(app)
    T_c = Y[..., 1] - 273.15                              # (N, 70, 35)
    tmin = T_c.min(axis=0)
    helada = tmin < umbral_c
    i, j = np.unravel_index(tmin.argmin(), tmin.shape)
    return {
        "umbral_c": umbral_c,
        "periodo_lima": [a_hora_lima(times[0]), a_hora_lima(times[-1])],
        "porcentaje_area": round(100 * float(helada.mean()), 1),
        "punto_mas_frio": {
            "lat": round(float(app.state.lats[i]), 4), "lon": round(float(app.state.lons[j]), 4),
            "altitud_m": round(float(app.state.dem[i, j])), "tmin_c": round(float(tmin[i, j]), 1),
            "hora_lima": a_hora_lima(times[int(T_c[:, i, j].argmin())]),
        },
        "tmin": a_json(tmin),
        "helada": helada.astype(int).tolist(),
    }



# ---------------------------------------------------------------------------
# Rancha (regla CARAH) por zona
# ---------------------------------------------------------------------------
MENSAJES = {
    "rojo": "Riesgo de rancha. Revisa tu cultivo o considera una aplicación preventiva.",
    "amarillo": "Posible riesgo de rancha. Vigila tu cultivo.",
    "verde": "Sin riesgo de rancha.",
}
MOTIVOS = {
    "frio": "Hace mucho frío para la rancha.",
    "calor": "Hace mucho calor para la rancha.",
    "seco": "El aire está seco.",
    "corto": "La humedad no dura lo suficiente.",
}


def cargar_zonas(app: FastAPI):
    """Lee app/zonas.json y guarda el píxel y la altitud del modelo de cada comunidad."""
    app.state.zonas = {}
    if not ZONAS_PATH.exists():
        return
    for z in json.loads(ZONAS_PATH.read_text(encoding="utf-8")):
        try:
            i, j = pixel_mas_cercano(app, z["lat"], z["lon"])
        except HTTPException:
            print(f"Aviso: {z['nombre']} está fuera del dominio del modelo; se omite.")
            continue
        app.state.zonas[z["nombre"]] = {**z, "fila": i, "col": j,
                                        "altitud_m": round(float(app.state.dem[i, j]))}


def horas_futuras_continuas(times):
    """Índices [k0, k1): desde la hora actual (UTC) hasta el primer hueco en la serie."""
    ahora = datetime.now(timezone.utc).strftime("%Y%m%d%H")
    k0 = next((k for k, t in enumerate(times) if t >= ahora), len(times))
    k1 = k0 + 1
    while k1 < len(times):
        salto = datetime.strptime(times[k1], "%Y%m%d%H") - datetime.strptime(times[k1 - 1], "%Y%m%d%H")
        if salto > timedelta(hours=1):
            break
        k1 += 1
    return k0, min(k1, len(times))


@app.get("/api/zonas")
def zonas():
    """Comunidades disponibles, con la altitud del píxel del modelo."""
    return [{"nombre": z["nombre"], "lat": z["lat"], "lon": z["lon"], "altitud_m": z["altitud_m"]}
            for z in app.state.zonas.values()]


@app.get("/api/rancha")
def rancha(zona: str = Query(..., description="Nombre exacto de /api/zonas, p. ej. Carhuaz")):
    """Alerta de rancha de una zona para las próximas 24 y 48 h (regla CARAH)."""
    Y, times = datos(app)
    z = app.state.zonas.get(zona)
    if z is None:
        raise HTTPException(404, f"Zona '{zona}' no existe. Consulta /api/zonas")

    k0, k1 = horas_futuras_continuas(times)
    if k1 - k0 < 24:
        raise HTTPException(503, "Hay menos de 24 horas futuras continuas. Genera de nuevo con --horas 48")
    hr = Y[k0:k1, z["fila"], z["col"], 0]
    t = Y[k0:k1, z["fila"], z["col"], 1] - 273.15

    niveles = {}
    for nivel, umbral in (("estricto", UMBRAL_HR), ("margen", UMBRAL_HR_MARGEN)):
        niveles[nivel] = {f"{h}h": evaluar(hr[:h], t[:h], umbral) for h in (24, 48)}
    estricto, margen = niveles["estricto"]["48h"], niveles["margen"]["48h"]

    # Semáforo PROVISIONAL: rojo = riesgo con el umbral estricto; amarillo = solo con margen
    color = "rojo" if estricto["riesgo"] else "amarillo" if margen["riesgo"] else "verde"
    ref = estricto if estricto["riesgo"] else margen

    def rango(a):
        return [round(float(a.min()), 1), round(float(a.max()), 1)]
    detalle = {f"{h}h": {"hr": rango(hr[:h]), "t": rango(t[:h])} for h in (24, 48)}
    return {
        "zona": z["nombre"],
        "altitud_m": z["altitud_m"],
        "color": color,
        "mensaje": MENSAJES[color],
        "motivo": None if color != "verde" else MOTIVOS[estricto["causa"]],
        "inicio_lima": a_hora_lima(times[k0 + ref["inicio"]]) if ref["inicio"] is not None else None,
        "horas_favorables": {nivel: {h: r["horas_favorables"] for h, r in v.items()} for nivel, v in niveles.items()},
        "horas_analizadas": min(k1 - k0, 48),
        "umbral_hr": {"estricto": UMBRAL_HR, "margen": UMBRAL_HR_MARGEN},
        "detalle": detalle,
        "limitaciones": "No predice lluvia ni mojado de hoja. La regla CARAH no está validada en Áncash. No es un diagnóstico.",
    }


# ---------------------------------------------------------------------------
# Rancha (regla CARAH) en todo el mapa
# ---------------------------------------------------------------------------
_cache_mapa = {"clave": None, "respuesta": None}


def calcular_mapa_rancha(Y: np.ndarray, k0: int, k1: int) -> dict:
    """Aplica evaluar() a los 70x35 píxeles, estricto y con margen, en 24 y 48 h.

    Mismo criterio PROVISIONAL de semáforo que /api/rancha, pero por ventana:
    rojo = riesgo con el umbral estricto; amarillo = solo con margen; verde = sin riesgo.
    """
    n = min(k1 - k0, 48)
    hr = Y[k0:k0 + n, :, :, 0]
    t = Y[k0:k0 + n, :, :, 1] - 273.15
    filas, cols = hr.shape[1:]
    ventanas = {}
    for h in (24, 48):
        color = [[None] * cols for _ in range(filas)]
        causa = [[None] * cols for _ in range(filas)]
        horas = {"estricto": [[0] * cols for _ in range(filas)], "margen": [[0] * cols for _ in range(filas)]}
        for i in range(filas):
            for j in range(cols):
                e = evaluar(hr[:h, i, j], t[:h, i, j], UMBRAL_HR)
                m = evaluar(hr[:h, i, j], t[:h, i, j], UMBRAL_HR_MARGEN)
                color[i][j] = "rojo" if e["riesgo"] else "amarillo" if m["riesgo"] else "verde"
                causa[i][j] = e["causa"]          # None si hay riesgo estricto; frio/calor/seco/corto si no
                horas["estricto"][i][j] = e["horas_favorables"]
                horas["margen"][i][j] = m["horas_favorables"]
        ventanas[f"{h}h"] = {"color": color, "causa": causa, "horas_favorables": horas}
    return {"horas_analizadas": n, "ventanas": ventanas}


@app.get("/api/rancha/mapa")
def rancha_mapa():
    """Semáforo de rancha (CARAH) por píxel de 3 km para las próximas 24 y 48 h. Fila 0 = sur.

    Por ventana ("24h", "48h") y píxel: color (rojo/amarillo/verde), causa cuando no hay
    riesgo estricto (frio/calor/seco/corto; null si lo hay) y horas favorables (estricto y margen).
    Se cachea mientras no cambien prediccion.npz ni la hora actual (que mueve la ventana futura).
    """
    Y, times = datos(app)
    k0, k1 = horas_futuras_continuas(times)
    if k1 - k0 < 24:
        raise HTTPException(503, "Hay menos de 24 horas futuras continuas. Genera de nuevo con --horas 48")

    clave = (app.state.pred_mtime, k0, k1)
    if _cache_mapa["clave"] != clave:
        calculo = calcular_mapa_rancha(Y, k0, k1)
        _cache_mapa["respuesta"] = {
            "desde_lima": a_hora_lima(times[k0]),
            "hasta_lima": a_hora_lima(times[k0 + calculo["horas_analizadas"] - 1]),
            "horas_analizadas": calculo["horas_analizadas"],
            "umbral_hr": {"estricto": UMBRAL_HR, "margen": UMBRAL_HR_MARGEN},
            "ventanas": calculo["ventanas"],
            "limitaciones": "No predice lluvia ni mojado de hoja. La regla CARAH no está validada en Áncash. No es un diagnóstico.",
        }
        _cache_mapa["clave"] = clave
    return _cache_mapa["respuesta"]


if FRONT_DIST.exists():
    app.mount("/", StaticFiles(directory=FRONT_DIST, html=True), name="frontend")