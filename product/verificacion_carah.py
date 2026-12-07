"""Verificación de la decisión CARAH (riesgo de rancha) contra el WRF: POD, FAR y CSI por banda de altitud.

Uso (solo numpy):
  python verificacion_carah.py RUTA_A_Data                       # línea base: GFS interpolado vs WRF
  python verificacion_carah.py RUTA_A_Data runs/big24/val_pred.npy   # además, un modelo (val_pred.npy de experimentos.py)

Unidad de evaluación: ventana de 24 h consecutivas (sin solapar) por píxel. "Evento" = la regla CARAH
(HR > umbral, interrupciones <= 3 h, T media del periodo, duración mínima de la Tabla 2 de Wu et al., 2023,
p. 1477) marca al menos un periodo con infección leve dentro de la ventana, igual que app/scripts/rancha.py.
La verdad es el WRF (objetivo del reto), NO observaciones. Divisiones:
  - "val": últimas dos semanas de junio (times >= 2024061600), la validación local del equipo.
  - "train>=24h": todo train.npz en bloques de >= 24 h consecutivas (para tener más eventos).
Para un modelo se usa solo "val" (val_pred.npy cubre solo esas horas, en unidades físicas: HR %, T K).
"""
import sys, json, datetime
import numpy as np

D = sys.argv[1]
MODELOS = sys.argv[2:]
tr = np.load(f'{D}/train.npz'); st = np.load(f'{D}/static.npz')
X, Y, t, dem = tr['X'], tr['Y'], tr['times'].astype(str), st['dem']
wl, wo, gl, go = st['wrf_lats'], st['wrf_lons'], st['gfs_lats'], st['gfs_lons']

MILD = {7: 16.5, 8: 16, 9: 15.5, 10: 15, 11: 14, 12: 13.5, 13: 13, 14: 11.5, 15: 10.75, 16: 10.75, 17: 10.75}


def horas_min(T):
    if T < 7 or T >= 27: return None
    return MILD[int(np.floor(T))] if T < 18 else 10.75


def hay_riesgo(hr, T, umbral):
    """Misma lógica que app/scripts/rancha.py::evaluar (devuelve True/False)."""
    idx = np.flatnonzero(np.clip(hr, 0, 100) > umbral)
    if idx.size == 0: return False
    per = [[idx[0], idx[0]]]
    for k in idx[1:]:
        if k - per[-1][1] - 1 <= 3: per[-1][1] = k
        else: per.append([k, k])
    for s, e in per:
        m = horas_min(T[s:e + 1].mean())
        if m is not None and e - s + 1 >= m: return True
    return False


def interp(A):  # (N,17,13) -> (N,70,35); GFS fila 0 = norte, WRF fila 0 = sur (bilineal, como analisis_datos_carah.py)
    A = A[:, ::-1, :]; ga = gl[::-1]
    i = np.clip(np.searchsorted(ga, wl) - 1, 0, len(ga) - 2); w = (wl - ga[i]) / (ga[i + 1] - ga[i])
    B = A[:, i, :] * (1 - w)[None, :, None] + A[:, i + 1, :] * w[None, :, None]
    j = np.clip(np.searchsorted(go, wo) - 1, 0, len(go) - 2); v = (wo - go[j]) / (go[j + 1] - go[j])
    return B[:, :, j] * (1 - v)[None, None, :] + B[:, :, j + 1] * v[None, None, :]


h = np.array([datetime.datetime.strptime(s, '%Y%m%d%H') for s in t]).astype('datetime64[h]').astype(int)
BANDAS = [(0, 3500), (3500, 4000), (4000, 4500), (4500, 6000)]


def ventanas(mask):
    """Índices [a, a+24) de ventanas de 24 h consecutivas dentro de la selección `mask`."""
    sel = np.flatnonzero(mask); out = []
    brk = np.r_[0, np.where(np.diff(h[sel]) > 1)[0] + 1, len(sel)]
    for a, b in zip(brk[:-1], brk[1:]):
        for s in range(a, b - 23, 24): out.append(sel[s:s + 24])
    return out


def eventos(RH, T, wins, umbral, pos):
    """matriz bool (n_ventanas, 70, 35). RH, T indexados con `pos` (índice global -> fila)."""
    E = np.zeros((len(wins), 70, 35), bool)
    for k, w in enumerate(wins):
        r = RH[[pos[i] for i in w]]; tt = T[[pos[i] for i in w]]
        cand = np.argwhere((r > umbral).sum(0) >= 10)       # filtro rápido: al menos 10 h húmedas
        for i, j in cand: E[k, i, j] = hay_riesgo(r[:, i, j], tt[:, i, j], umbral)
    return E


def tabla(E_ref, E_pred):
    res = {}
    for lo, hi in BANDAS:
        m = (dem >= lo) & (dem < hi)
        a, b = E_ref[:, m], E_pred[:, m]
        hit, miss, fa = int((a & b).sum()), int((a & ~b).sum()), int((~a & b).sum())
        res[f'{lo}-{hi}m'] = dict(eventos_WRF=int(a.sum()), ventanas_pixel=int(a.size),
                                  tasa_evento_WRF=round(a.mean(), 3),
                                  POD=round(hit / max(hit + miss, 1), 3), FAR=round(fa / max(hit + fa, 1), 3),
                                  CSI=round(hit / max(hit + miss + fa, 1), 3))
    m = np.ones_like(dem, bool); a, b = E_ref[:, m], E_pred[:, m]
    hit, miss, fa = int((a & b).sum()), int((a & ~b).sum()), int((~a & b).sum())
    res['todo'] = dict(eventos_WRF=int(a.sum()), POD=round(hit / max(hit + miss, 1), 3),
                       FAR=round(fa / max(hit + fa, 1), 3), CSI=round(hit / max(hit + miss + fa, 1), 3))
    return res


RHw, Tw = Y[..., 0], Y[..., 1] - 273.15
RHg, Tg = interp(X[..., 0]), interp(X[..., 1]) - 273.15
salida = {'nota': 'verdad = WRF, no observaciones; ventana = 24 h; evento = CARAH leve en la ventana'}
for nombre, mask in [('val', t >= '2024061600'), ('train>=24h', np.ones(len(t), bool))]:
    wins = ventanas(mask)
    pos = {i: i for i in range(len(t))}
    ref = eventos(RHw, Tw, wins, 90, pos)
    salida[nombre] = {'n_ventanas': len(wins), 'GFS_interp': {}}
    for u in (90, 85, 80):
        salida[nombre]['GFS_interp'][f'HR>{u}'] = tabla(ref, eventos(RHg, Tg, wins, u, pos))
    if nombre == 'val':
        for f in MODELOS:
            P = np.load(f); vi = np.flatnonzero(mask)
            assert len(P) == len(vi), f'{f}: {len(P)} horas, se esperaban {len(vi)} (validación)'
            posv = {int(g): k for k, g in enumerate(vi)}
            RHm, Tm = P[..., 0], P[..., 1] - 273.15
            salida[nombre][f] = {}
            for u in (90, 85, 80):
                salida[nombre][f][f'HR>{u}'] = tabla(ref, eventos(RHm, Tm, wins, u, posv))
print(json.dumps(salida, indent=1, ensure_ascii=False))
