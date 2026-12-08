"""Análisis de coherencia entre los datos del reto y la regla CARAH (Wu et al., 2023, Tabla 2, p. 1477).
Uso: python analisis_datos_carah.py RUTA_A_Data [paso_pixeles]   (solo numpy)
Compara el WRF (objetivo) con el GFS interpolado bilinealmente a la grilla de 3 km, sobre train.npz.
Solo usa la data oficial; NO es la métrica de Kaggle ni valida contra estaciones."""
import sys, datetime, json
import numpy as np
D = sys.argv[1]; STEP = int(sys.argv[2]) if len(sys.argv) > 2 else 2
tr = np.load(f'{D}/train.npz'); st = np.load(f'{D}/static.npz')
X, Y, t, dem = tr['X'], tr['Y'], tr['times'], st['dem']
wl, wo, gl, go = st['wrf_lats'], st['wrf_lons'], st['gfs_lats'], st['gfs_lons']
def interp(A):  # (N,17,13) -> (N,70,35); GFS fila 0 = norte, WRF fila 0 = sur
    A = A[:, ::-1, :]; ga = gl[::-1]
    i = np.clip(np.searchsorted(ga, wl) - 1, 0, len(ga) - 2); w = (wl - ga[i]) / (ga[i + 1] - ga[i])
    B = A[:, i, :] * (1 - w)[None, :, None] + A[:, i + 1, :] * w[None, :, None]
    j = np.clip(np.searchsorted(go, wo) - 1, 0, len(go) - 2); v = (wo - go[j]) / (go[j + 1] - go[j])
    return B[:, :, j] * (1 - v)[None, None, :] + B[:, :, j + 1] * v[None, None, :]
RHw, Tw = Y[..., 0], Y[..., 1] - 273.15
RHg, Tg = interp(X[..., 0]), interp(X[..., 1]) - 273.15
h = np.array([datetime.datetime.strptime(s, '%Y%m%d%H') for s in t]).astype('datetime64[h]').astype(int)
brk = np.r_[0, np.where(np.diff(h) > 1)[0] + 1, len(t)]       # bloques de horas consecutivas
MILD = {7: 16.5, 8: 16, 9: 15.5, 10: 15, 11: 14, 12: 13.5, 13: 13, 14: 11.5, 15: 10.75, 16: 10.75, 17: 10.75}
def umbral(T):  # Tabla 2, nivel leve
    if T < 7 or T >= 27: return np.inf
    return MILD[int(np.floor(T))] if T < 18 else 10.75
def episodios(RH, T):
    n = np.zeros(RH.shape[1:], int); hrs = np.zeros(RH.shape[1:], int); dias = 0.0
    for a, b in zip(brk[:-1], brk[1:]):
        if b - a < 24: continue
        dias += (b - a) / 24; r = RH[a:b] > 90; Tt = T[a:b]
        for i in range(RH.shape[1]):
            for j in range(RH.shape[2]):
                idx = np.where(r[:, i, j])[0]
                if len(idx) == 0: continue
                g = np.where(np.diff(idx) > 1)[0]
                seg = [[s, e] for s, e in zip([idx[0]] + [idx[k + 1] for k in g], [idx[k] for k in g] + [idx[-1]])]
                m = [seg[0]]
                for s, e in seg[1:]:
                    if s - m[-1][1] - 1 <= 3: m[-1][1] = e     # interrupción <= 3 h sigue siendo continuo
                    else: m.append([s, e])
                for s, e in m:
                    d = e - s + 1
                    if d >= umbral(Tt[s:e + 1, i, j].mean()): n[i, j] += 1; hrs[i, j] += d
    return n, hrs, dias
sub = (slice(None), slice(0, 70, STEP), slice(0, 35, STEP))
nw, hw, dias = episodios(RHw[sub], Tw[sub]); ng, hg, _ = episodios(RHg[sub], Tg[sub]); d = dem[0:70:STEP, 0:35:STEP]
out = {'dias_en_bloques_>=24h': round(dias, 1), 'paso_pixeles': STEP, 'bandas': {}}
for lo, hi in [(0, 3500), (3500, 4000), (4000, 4500), (4500, 6000)]:
    m = (d >= lo) & (d < hi); k = m.sum() * dias
    out['bandas'][f'{lo}-{hi}m'] = dict(pixeles=int(m.sum()), inicios_por_pixel_dia_WRF=round(nw[m].sum() / k, 3), inicios_por_pixel_dia_GFS=round(ng[m].sum() / k, 3),
                                         horas_episodio_por_pixel_dia_WRF=round(hw[m].sum() / k, 2), horas_episodio_por_pixel_dia_GFS=round(hg[m].sum() / k, 2))
out['corr_espacial_horas_WRF_vs_GFS'] = round(float(np.corrcoef(hw.ravel(), hg.ravel())[0, 1]), 2)
out['HR_MAE_GFS_vs_WRF'] = round(float(np.abs(RHg - RHw).mean()), 1); out['T_MAE_GFS_vs_WRF'] = round(float(np.abs(Tg - Tw).mean()), 2)
print(json.dumps(out, indent=1, ensure_ascii=False))
