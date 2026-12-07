#!/usr/bin/env bash
# Ronda 7: w96 gano la ronda 6 (media 0.3894, ensemble 0.3973 vs ~0.385 / ~0.395 con ancho 48).
#  GPU 0: candidato para Kaggle -> w96 con TODA la data (como ronda 5).
#  GPU 1: seguir subiendo la capacidad -> w128 con validacion.
# Al final: ensemble mixto de lo que ya hay en validacion, para ver si mezclar anchos suma.
# Uso (desde la raiz del repo, dentro de tmux):  setsid nohup bash train/ronda7.sh > logs/ronda7.log 2>&1 &
set -u
export PYTHONUNBUFFERED=1
mkdir -p logs
E="python train/experimentos.py --model unet --target gfs --loss-w metric --ema 0.998 --epochs 40 --stop-at 21 --seeds 3"

CUDA_VISIBLE_DEVICES=0 $E --name full_w96 --width 96 --full > logs/full_w96.log 2>&1 &
CUDA_VISIBLE_DEVICES=1 $E --name w128 --width 128 > logs/w128.log 2>&1 &
wait

python train/experimentos.py --ensemble w96_s0 w96_s1 w96_s2 w64_s0 w64_s1 w64_s2 \
  stop26_s0 stop26_s1 stop26_s2 --out mix_r7 > logs/mix_r7.log 2>&1

echo "Ronda 7 terminada. Resumen (referencia: w96 media 0.3894, ensemble 0.3973):"
grep -h "semillas\|Ensemble val" logs/w128.log logs/mix_r7.log
tail -n 1 logs/full_w96.log
