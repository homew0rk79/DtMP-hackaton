#!/usr/bin/env bash
# Ronda 13: mas diversidad para el ensemble full. Kaggle: full_big18 = 0.49574 > full_top12 = 0.49430
# (sumar configs distintas, aunque sean algo peores, ayuda). Se agregan las configs de big24 que faltan
# en full (w64, w128, stop26) y una ConvLSTM (otra arquitectura).
# Uso (desde la raiz del repo, dentro de tmux):  setsid nohup bash train/ronda13.sh > logs/ronda13.log 2>&1 &
set -u
export PYTHONUNBUFFERED=1
mkdir -p logs
E="python train/experimentos.py --model unet --target gfs --loss-w metric --ema 0.998 --epochs 40 --seeds 3 --full"

(
  CUDA_VISIBLE_DEVICES=0 $E --name full_w64 --width 64 --stop-at 21 > logs/full_w64.log 2>&1
  CUDA_VISIBLE_DEVICES=0 $E --name full_w128 --width 128 --stop-at 21 > logs/full_w128.log 2>&1
) &
(
  CUDA_VISIBLE_DEVICES=1 $E --name full_stop26 --width 96 --stop-at 26 > logs/full_stop26.log 2>&1
  CUDA_VISIBLE_DEVICES=1 python train/experimentos.py --model convlstm --target gfs --loss-w metric --ema 0.998 \
    --epochs 40 --stop-at 21 --seeds 3 --full --name full_lstm > logs/full_lstm.log 2>&1
) &
wait

# big18 + las 3 configs U-Net nuevas (30 modelos)
B="full_w96 full_lag_c3 full_wd1e3 full_wd1e2 full_lag_c2 full_ema_lw"
M=""; for n in $B full_w64 full_w128 full_stop26; do for s in 0 1 2; do M="$M ${n}_s$s"; done; done
python train/experimentos.py --ensemble $M --out full_big27 > logs/full_big27.log 2>&1

# lo mismo + ConvLSTM (30 modelos)
for s in 0 1 2; do M="$M full_lstm_s$s"; done
python train/experimentos.py --ensemble $M --out full_big30 > logs/full_big30.log 2>&1

echo "Ronda 13 terminada. Submissions:"
tail -n 1 logs/full_big27.log logs/full_big30.log
