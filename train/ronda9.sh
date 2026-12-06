#!/usr/bin/env bash
# Ronda 9: cambio de estacion. Train = feb-jun (lluvias/transicion), test = jul-ago (epoca seca).
# Hipotesis: lo reciente (mas parecido al invierno) deberia pesar mas.
# La ventana temporal no ayudo (ronda 8): se queda --lags 2,1,0.
# Base: w96 (media 0.3894, ensemble 0.3973).
# Uso (desde la raiz del repo, dentro de tmux):  setsid nohup bash train/ronda9.sh > logs/ronda9.log 2>&1 &
set -u
export PYTHONUNBUFFERED=1
mkdir -p logs
E="python train/experimentos.py --model unet --target gfs --loss-w metric --ema 0.998 --epochs 40 --stop-at 21 --width 96 --seeds 3"

# GPU 0: muestreo por recencia (usa toda la data, pero repite mas lo reciente)
(
  CUDA_VISIBLE_DEVICES=0 $E --name rec30 --recency 30 > logs/rec30.log 2>&1
  CUDA_VISIBLE_DEVICES=0 $E --name rec15 --recency 15 > logs/rec15.log 2>&1
) &

# GPU 1: cortar lo viejo (menos data, pero mas parecida al test)
(
  CUDA_VISIBLE_DEVICES=1 $E --name from_apr --fit-from 2024040100 > logs/from_apr.log 2>&1
  CUDA_VISIBLE_DEVICES=1 $E --name from_may --fit-from 2024050100 > logs/from_may.log 2>&1
) &

wait
echo "Ronda 9 terminada. Resumen (referencia: w96 media 0.3894, ensemble 0.3973):"
grep -h "semillas\|Ensemble val" logs/rec30.log logs/rec15.log logs/from_apr.log logs/from_may.log
