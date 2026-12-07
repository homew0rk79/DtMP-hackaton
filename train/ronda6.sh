#!/usr/bin/env bash
# Ronda 6: capacidad y punto de corte, ahora que EMA bajo la varianza.
# Base: U-Net --target gfs --loss-w metric --ema 0.998, plan de 40 epocas (ema_lw @ stop 21 = 0.3865, s0).
# Las pruebas de ancho de la ronda 2 fueron SIN EMA (ruido +-0.02): hay que repetirlas.
# Uso (desde la raiz del repo, dentro de tmux):  setsid nohup bash train/ronda6.sh > logs/ronda6.log 2>&1 &
set -u
export PYTHONUNBUFFERED=1
mkdir -p logs
E="python train/experimentos.py --model unet --target gfs --loss-w metric --ema 0.998 --epochs 40 --seeds 3"

# GPU 0: mas capacidad (ancho 64 y 96), mismo corte
(
  CUDA_VISIBLE_DEVICES=0 $E --name w64 --width 64 --stop-at 21 > logs/w64.log 2>&1
  CUDA_VISIBLE_DEVICES=0 $E --name w96 --width 96 --stop-at 21 > logs/w96.log 2>&1
) &

# GPU 1: barrido del punto de corte con el ancho actual (48)
(
  CUDA_VISIBLE_DEVICES=1 $E --name stop16 --stop-at 16 > logs/stop16.log 2>&1
  CUDA_VISIBLE_DEVICES=1 $E --name stop26 --stop-at 26 > logs/stop26.log 2>&1
) &

wait
echo "Ronda 6 terminada. Resumen (referencia: ema_lw @ stop 21, media 3 semillas):"
grep -h "semillas\|Ensemble val" logs/w64.log logs/w96.log logs/stop16.log logs/stop26.log
