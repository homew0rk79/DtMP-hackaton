"""Prueba GET /api/rancha/mapa con fastapi.testclient. Uso: python app/scripts/probar_rancha_mapa.py

Necesita data/static.npz y app/salidas/prediccion.npz. Si la predicción ya no cubre 24 horas
futuras (archivo viejo), fija la ventana al inicio del archivo para poder probar igual.
"""
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.stdout.reconfigure(encoding="utf-8")  # tildes en la consola de Windows
from fastapi.testclient import TestClient  # noqa: E402

import app.api.main as main  # noqa: E402
from app.scripts.rancha import UMBRAL_HR, UMBRAL_HR_MARGEN, evaluar  # noqa: E402

fallas = 0


def ok(cond, msg):
    global fallas
    fallas += not cond
    print(f'{"OK " if cond else "FALLA"} {msg}')


with TestClient(main.app) as c:
    r = c.get("/api/rancha/mapa")
    if r.status_code == 503:
        print("Aviso: la predicción no cubre 24 h futuras; se prueba desde la primera hora del archivo.")
        main.horas_futuras_continuas = lambda times: (0, len(times))
        r = c.get("/api/rancha/mapa")
    ok(r.status_code == 200, f"responde 200 ({r.status_code})")
    d = r.json()

    for v in ("24h", "48h"):
        w = d["ventanas"][v]
        ok(len(w["color"]) == 70 and all(len(f) == 35 for f in w["color"]), f"{v}: color de 70x35")
        colores = {x for f in w["color"] for x in f}
        ok(colores <= {"rojo", "amarillo", "verde"}, f"{v}: colores válidos {sorted(colores)}")
        causas = {x for f in w["causa"] for x in f}
        ok(causas <= {None, "frio", "calor", "seco", "corto"}, f"{v}: causas válidas {sorted(causas, key=str)}")
        rojo_sin_causa = all((col == "rojo") == (ca is None)
                             for fc, fa in zip(w["color"], w["causa"]) for col, ca in zip(fc, fa))
        ok(rojo_sin_causa, f"{v}: causa es null solo en los píxeles rojos")
        cuenta = {k: sum(f.count(k) for f in w["color"]) for k in ("rojo", "amarillo", "verde")}
        frio = sum(f.count("frio") for f in w["causa"])
        print(f"     {v}: {cuenta}, verde por frío: {frio}")

    # Mismo resultado que /api/rancha en cada zona (el semáforo de /api/rancha usa 48 h)
    for z in c.get("/api/zonas").json():
        a = c.get("/api/rancha", params={"zona": z["nombre"]}).json()
        zi = main.app.state.zonas[z["nombre"]]
        i, j = zi["fila"], zi["col"]
        m48, m24 = d["ventanas"]["48h"], d["ventanas"]["24h"]
        iguales = (m48["color"][i][j] == a["color"]
                   and all(d["ventanas"][v]["horas_favorables"][n][i][j] == a["horas_favorables"][n][v]
                           for v in ("24h", "48h") for n in ("estricto", "margen")))
        ok(iguales, f'{z["nombre"]}: igual a /api/rancha ({a["color"]}, 24h {m24["color"][i][j]})')
        if a["color"] == "verde":
            ok(main.MOTIVOS[m48["causa"][i][j]] == a["motivo"], f'{z["nombre"]}: misma causa ({a["motivo"]})')

    # Píxeles al azar contra evaluar() directo
    Y, times = main.datos(main.app)
    k0, k1 = main.horas_futuras_continuas(times)
    rng = np.random.default_rng(0)
    bien = True
    for _ in range(20):
        i, j = int(rng.integers(70)), int(rng.integers(35))
        hr, t = Y[k0:k1, i, j, 0], Y[k0:k1, i, j, 1] - 273.15
        for v, h in (("24h", 24), ("48h", 48)):
            e, m = evaluar(hr[:h], t[:h], UMBRAL_HR), evaluar(hr[:h], t[:h], UMBRAL_HR_MARGEN)
            w = d["ventanas"][v]
            bien &= (w["horas_favorables"]["estricto"][i][j] == e["horas_favorables"]
                     and w["horas_favorables"]["margen"][i][j] == m["horas_favorables"]
                     and w["causa"][i][j] == e["causa"])
    ok(bien, "20 píxeles al azar coinciden con evaluar()")

    # Caché: la segunda llamada no recalcula; si cambia la clave, sí
    t0 = time.perf_counter(); c.get("/api/rancha/mapa"); t_cache = time.perf_counter() - t0
    main._cache_mapa["clave"] = None
    t0 = time.perf_counter(); r2 = c.get("/api/rancha/mapa"); t_nuevo = time.perf_counter() - t0
    ok(t_cache < t_nuevo / 5, f"caché: {t_cache * 1000:.0f} ms con caché vs {t_nuevo * 1000:.0f} ms recalculando")
    ok(r2.json() == d, "recalcular da el mismo resultado")
    print(f"     tamaño de la respuesta: {len(r.content) / 1024:.0f} KB; horas analizadas: {d['horas_analizadas']}"
          f" ({d['desde_lima']} -> {d['hasta_lima']})")

print("Todo bien" if not fallas else f"{fallas} falla(s)")
sys.exit(1 if fallas else 0)
