#!/usr/bin/env bash
# Ronda 12: versiones --full de las configuraciones que mas diversidad aportan al ensemble.
# En validacion: big24 (8 configs x 3) = 0.4010, top12 (w96, lag_c3, wd1e3, wd1e2) = 0.4004,
# vs w96 solo 0.3973. Ya existen full_w96 y full_ema_lw (w48).
# Uso (desde la raiz del repo, dentro de tmux):  setsid nohup bash train/ronda12.sh > logs/ronda12.log 2>&1 &
set -u
export PYTHONUNBUFFERED=1
mkdir -p logs
E="python train/experimentos.py --model unet --target gfs --loss-w metric --ema 0.998 --epochs 40 --stop-at 21 --width 96 --seeds 3 --full"

(
  CUDA_VISIBLE_DEVICES=0 $E --name full_lag_c3 --lags 3,2,1,0,-1,-2,-3 > logs/full_lag_c3.log 2>&1
  CUDA_VISIBLE_DEVICES=0 $E --name full_wd1e3 --wd 1e-3 > logs/full_wd1e3.log 2>&1
) &
(
  CUDA_VISIBLE_DEVICES=1 $E --name full_wd1e2 --wd 1e-2 > logs/full_wd1e2.log 2>&1
  CUDA_VISIBLE_DEVICES=1 $E --name full_lag_c2 --lags 2,1,0,-1,-2 > logs/full_lag_c2.log 2>&1
) &
wait

# Equivalente full de top12 (4 configs x 3)
M=""; for n in full_w96 full_lag_c3 full_wd1e3 full_wd1e2; do for s in 0 1 2; do M="$M ${n}_s$s"; done; done
python train/experimentos.py --ensemble $M --out full_top12 > logs/full_top12.log 2>&1

# Todo lo full disponible (6 configs x 3), incluye el w48 de full_ema_lw
M=""; for n in full_w96 full_lag_c3 full_wd1e3 full_wd1e2 full_lag_c2 full_ema_lw; do for s in 0 1 2; do M="$M ${n}_s$s"; done; done
python train/experimentos.py --ensemble $M --out full_big18 > logs/full_big18.log 2>&1

echo "Ronda 12 terminada. Submissions:"
tail -n 1 logs/full_top12.log logs/full_big18.log
