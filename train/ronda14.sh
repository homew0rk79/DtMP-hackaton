#!/usr/bin/env bash
# Ronda 14: diversidad de arquitectura. Kaggle: full_big27 0.49662 -> full_big30 0.49700 con solo
# 3 ConvLSTM (rinde por modelo mas que agregar U-Nets). Variantes de ConvLSTM + U-Net con cabeza DEM.
# Uso (desde la raiz del repo, dentro de tmux):  setsid nohup bash train/ronda14.sh > logs/ronda14.log 2>&1 &
set -u
export PYTHONUNBUFFERED=1
mkdir -p logs
L="python train/experimentos.py --model convlstm --target gfs --loss-w metric --ema 0.998 --epochs 40 --stop-at 21 --seeds 3 --full"
U="python train/experimentos.py --model unet --target gfs --loss-w metric --ema 0.998 --epochs 40 --stop-at 21 --seeds 3 --full"

(
  CUDA_VISIBLE_DEVICES=0 $L --name full_lstm_w96 --width 96 > logs/full_lstm_w96.log 2>&1
  CUDA_VISIBLE_DEVICES=0 $L --name full_lstm_c3 --lags 3,2,1,0,-1,-2,-3 > logs/full_lstm_c3.log 2>&1
) &
(
  CUDA_VISIBLE_DEVICES=1 $L --name full_lstm_wd --wd 1e-2 > logs/full_lstm_wd.log 2>&1
  CUDA_VISIBLE_DEVICES=1 $U --name full_aux --width 96 --aux-dem > logs/full_aux.log 2>&1
) &
wait

B="full_w96 full_lag_c3 full_wd1e3 full_wd1e2 full_lag_c2 full_ema_lw full_w64 full_w128 full_stop26 full_lstm"
M=""; for n in $B full_lstm_w96 full_lstm_c3 full_lstm_wd; do for s in 0 1 2; do M="$M ${n}_s$s"; done; done
python train/experimentos.py --ensemble $M --out full_big39 > logs/full_big39.log 2>&1

for s in 0 1 2; do M="$M full_aux_s$s"; done
python train/experimentos.py --ensemble $M --out full_big42 > logs/full_big42.log 2>&1

echo "Ronda 14 terminada. Submissions:"
tail -n 1 logs/full_big39.log logs/full_big42.log
