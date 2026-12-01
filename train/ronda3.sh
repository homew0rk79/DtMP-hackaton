#!/usr/bin/env bash
# Ronda 3: EMA y perdida alineada con la metrica, 3 semillas cada una.
# Uso (desde la raiz del repo, dentro de tmux):  bash train/ronda3.sh
set -u
export PYTHONUNBUFFERED=1
mkdir -p logs
E="python train/experimentos.py --model unet --target gfs --seeds 3"

# GPU 0: referencia (mismas 3 semillas, sin cambios) y EMA
(
  CUDA_VISIBLE_DEVICES=0 $E --name ref > logs/ref.log 2>&1
  CUDA_VISIBLE_DEVICES=0 $E --name ema --ema 0.998 > logs/ema.log 2>&1
) &

# GPU 1: perdida alineada con la metrica, sola y combinada con EMA
(
  CUDA_VISIBLE_DEVICES=1 $E --name lw --loss-w metric > logs/lw.log 2>&1
  CUDA_VISIBLE_DEVICES=1 $E --name ema_lw --ema 0.998 --loss-w metric > logs/ema_lw.log 2>&1
) &

wait
echo "Ronda 3 terminada. Resumen:"
grep -h "semillas\|Ensemble val" logs/ref.log logs/ema.log logs/lw.log logs/ema_lw.log
