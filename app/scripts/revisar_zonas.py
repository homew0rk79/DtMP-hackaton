"""Revisa que cada comunidad de app/zonas.json caiga dentro de la grilla del modelo."""
import json
from pathlib import Path
import numpy as np

RAIZ = Path(__file__).resolve().parents[2]
s = np.load(RAIZ / "data" / "static.npz")
lats, lons, dem = s["wrf_lats"], s["wrf_lons"], s["dem"]

for z in json.load(open(RAIZ / "app" / "zonas.json", encoding="utf-8")):
    dentro = lats.min() <= z["lat"] <= lats.max() and lons.min() <= z["lon"] <= lons.max()
    i, j = np.abs(lats - z["lat"]).argmin(), np.abs(lons - z["lon"]).argmin()
    print(f'{z["nombre"]:20} dentro={dentro}  píxel=({i},{j})  altitud modelo={dem[i, j]:.0f} m')