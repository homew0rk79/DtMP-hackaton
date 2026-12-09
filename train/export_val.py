"""Exporta val_pred.npy de una corrida con sus horas: python train/export_val.py big24_ctx"""
import sys

import numpy as np

from experimentos import RUNS, VAL_START, VARS, load

run = sys.argv[1]
_, _, t, _, _, _ = load()
p = np.load(RUNS / run / 'val_pred.npy')
times = t[t >= VAL_START]
np.savez_compressed(f'{run}_val.npz', pred=p, times=times, vars=VARS)
print(f'{run}_val.npz', p.shape, times[0], times[-1])
