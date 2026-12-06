#!/usr/bin/env bash
# Ronda 11: regularizacion. El problema de fondo es sobreajuste (EMA y ensembles fueron lo que
# mas sumo). El weight decay solo se probo en la ronda 2, sin EMA y con ruido +-0.02; dropout nunca.
# Base: w96 (wd 1e-4, sin dropout): media 0.3894, ensemble 0.3973.
# Uso (desde la raiz del repo, dentro de tmux):  setsid nohup bash train/ronda11.sh > logs/ronda11.log 2>&1 &
set -u
export PYTHONUNBUFFERED=1
mkdir -p logs
E="python train/experimentos.py --model unet --target gfs --loss-w metric --ema 0.998 --epochs 40 --stop-at 21 --width 96 --seeds 3"

# GPU 0: dropout espacial
(
  CUDA_VISIBLE_DEVICES=0 $E --name drop10 --dropout 0.1 > logs/drop10.log 2>&1
  CUDA_VISIBLE_DEVICES=0 $E --name drop20 --dropout 0.2 > logs/drop20.log 2>&1
) &

# GPU 1: weight decay mas fuerte (AdamW)
(
  CUDA_VISIBLE_DEVICES=1 $E --name wd1e3 --wd 1e-3 > logs/wd1e3.log 2>&1
  CUDA_VISIBLE_DEVICES=1 $E --name wd1e2 --wd 1e-2 > logs/wd1e2.log 2>&1
) &

wait
echo "Ronda 11 terminada. Resumen (referencia: w96 media 0.3894, ensemble 0.3973):"
grep -h "semillas\|Ensemble val" logs/drop10.log logs/drop20.log logs/wd1e3.log logs/wd1e2.log
