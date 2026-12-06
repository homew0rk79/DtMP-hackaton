"""Prueba la regla CARAH con casos cuya respuesta se conoce. Uso: python app/scripts/probar_rancha.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from app.scripts.rancha import evaluar

casos = [
    ("12 h húmedas a 15 °C -> riesgo", [95] * 12 + [60] * 36, [15] * 48, True, None),
    ("12 h húmedas a 5 °C -> frío", [95] * 12 + [60] * 36, [5] * 48, False, "frio"),
    ("todo seco a 15 °C -> seco", [60] * 48, [15] * 48, False, "seco"),
    ("6 h húmedas a 15 °C -> corto", [95] * 6 + [60] * 42, [15] * 48, False, "corto"),
    ("5 h + corte de 2 h + 5 h a 15 °C -> un periodo de 12 h", [95] * 5 + [80] * 2 + [95] * 5 + [60] * 36, [15] * 48, True, None),
    ("seco y frío -> frío", [60] * 48, [3] * 48, False, "frio"),
]
for nombre, hr, t, riesgo, causa in casos:
    r = evaluar(hr, t)
    ok = r["riesgo"] == riesgo and r["causa"] == causa
    print(f'{"OK " if ok else "FALLA"} {nombre}: {r}')