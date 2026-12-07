"""Regla CARAH de riesgo de rancha (Wu et al., 2023, p. 1477), nivel leve.

Misma lógica que product/analisis_datos_carah.py, pero para la serie horaria de UN píxel.
Entrada: humedad relativa (%) y temperatura (°C), hora por hora y sin huecos.
"""
import numpy as np

UMBRAL_HR = 90.0            # periodo húmedo según CARAH
UMBRAL_HR_MARGEN = 85.0     # PROVISIONAL: calibrar con el error de HR del modelo (Rol A)
MAX_INTERRUPCION_H = 3      # una interrupción de hasta 3 h sigue siendo el mismo periodo

# Horas mínimas de periodo húmedo según la T media del periodo (nivel leve, Tabla 2 de Wu et al.)
_MIN_HORAS = {7: 16.5, 8: 16, 9: 15.5, 10: 15, 11: 14, 12: 13.5, 13: 13,
              14: 11.5, 15: 10.75, 16: 10.75, 17: 10.75}


def horas_minimas(t_media):
    """Horas húmedas necesarias para infectar, o None si no hay infección (frío o calor)."""
    if t_media < 7 or t_media >= 27:
        return None
    return _MIN_HORAS[int(np.floor(t_media))] if t_media < 18 else 10.75


def periodos_humedos(hr, umbral):
    """Lista de [inicio, fin] (índices de hora) con HR > umbral, uniendo cortes de <= 3 h."""
    idx = np.flatnonzero(np.asarray(hr) > umbral)
    if idx.size == 0:
        return []
    periodos = [[int(idx[0]), int(idx[0])]]
    for k in idx[1:]:
        if k - periodos[-1][1] - 1 <= MAX_INTERRUPCION_H:
            periodos[-1][1] = int(k)
        else:
            periodos.append([int(k), int(k)])
    return periodos


def evaluar(hr, t, umbral_hr=UMBRAL_HR):
    """Aplica CARAH a una serie horaria de un píxel.

    Devuelve: riesgo (bool), horas_favorables (int), inicio (índice de hora o None)
    y causa cuando no hay riesgo: "frio", "calor", "seco" o "corto".
    """
    hr = np.clip(np.asarray(hr, dtype=float), 0, 100)
    t = np.asarray(t, dtype=float)
    periodos = periodos_humedos(hr, umbral_hr)

    horas, inicio, frio, calor = 0, None, False, False
    for s, e in periodos:
        duracion = e - s + 1
        t_media = t[s:e + 1].mean()
        minimo = horas_minimas(t_media)
        if minimo is None:
            frio, calor = frio or t_media < 7, calor or t_media >= 27
            continue
        if duracion >= minimo:
            horas += duracion
            inicio = s if inicio is None else inicio

    if horas > 0:
        causa = None
    elif not periodos:
        # sin humedad alta: si además hace frío, el motivo que se muestra es el frío
        causa = "frio" if t.size and t.mean() < 7 else "seco"
    elif frio:
        causa = "frio"
    elif calor:
        causa = "calor"
    else:
        causa = "corto"
    return {"riesgo": horas > 0, "horas_favorables": int(horas), "inicio": inicio, "causa": causa}