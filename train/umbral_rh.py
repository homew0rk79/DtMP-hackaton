"""Calibra el umbral de alerta de humedad relativa sobre la validacion (WRF real).

Evento: RH real (WRF) >= --evento. Alerta: RH predicha >= tau. Para cada tau reporta
POD (aciertos / eventos), FAR (falsas alarmas / alertas), CSI y sesgo de frecuencia
(alertas / eventos). El tau recomendado es el que maximiza CSI.

Uso: python train/umbral_rh.py --run big24_ctx_ens [--evento 85]
"""
import argparse

import numpy as np

from experimentos import RUNS, VAL_START, load


def tabla(pred, true, evento, taus):
    obs = true >= evento
    filas = []
    for tau in taus:
        al = pred >= tau
        a, f, m = (al & obs).sum(), (al & ~obs).sum(), (~al & obs).sum()
        filas.append((tau, a / max(a + m, 1), f / max(a + f, 1), a / max(a + f + m, 1), (a + f) / max(a + m, 1)))
    return filas


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--run', required=True, help='corrida (no --full) con val_pred.npy')
    p.add_argument('--evento', type=float, nargs='+', default=[80, 85, 90, 95])
    a = p.parse_args()

    _, Y, t, _, _, _ = load()
    true = Y[t >= VAL_START][..., 0]
    pred = np.load(RUNS / a.run / 'val_pred.npy')[..., 0]
    print(f'RMSE RH val: {np.sqrt(((pred - true) ** 2).mean()):.2f} % · sesgo medio {np.mean(pred - true):+.2f} %')

    for ev in a.evento:
        f = tabla(pred, true, ev, np.arange(ev - 15, min(ev + 6, 101), 1.0))
        best = max(f, key=lambda r: r[3])
        print(f'\nEvento RH >= {ev:.0f} % (frecuencia {np.mean(true >= ev):.1%})')
        print('  tau    POD    FAR    CSI   sesgo')
        for r in f:
            mark = '  <- mejor CSI' if r is best else ''
            print(f'  {r[0]:4.0f}  {r[1]:.3f}  {r[2]:.3f}  {r[3]:.3f}  {r[4]:.2f}{mark}')
