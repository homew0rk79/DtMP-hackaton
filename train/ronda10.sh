#!/usr/bin/env bash
# Ronda 10: LightGBM por pixel (otra familia de modelos) y su mezcla con la U-Net w96.
# Corre en CPU. Requiere:  pip install lightgbm
# Uso (desde la raiz del repo, dentro de tmux):  setsid nohup bash train/ronda10.sh > logs/ronda10.log 2>&1 &
set -u
export PYTHONUNBUFFERED=1
mkdir -p logs
G="python train/gbm.py --threads 16"

# 1) Con validacion: dos configuraciones en paralelo
$G --name gbm > logs/gbm.log 2>&1 &
$G --name gbm_small --leaves 63 --lr 0.03 > logs/gbm_small.log 2>&1 &
wait

# 2) Mezcla en validacion con las 3 U-Net w96: elige el peso w del LightGBM
python train/gbm.py --blend w96_s0 w96_s1 w96_s2 --with gbm --out blend_gbm > logs/blend_gbm.log 2>&1
python train/gbm.py --blend w96_s0 w96_s1 w96_s2 --with gbm_small --out blend_gbm_small > logs/blend_gbm_small.log 2>&1

echo "Ronda 10 terminada. Referencia: w96 ensemble 0.3973"
grep -h "Listo" logs/gbm.log logs/gbm_small.log
echo "--- mezcla con gbm:";       grep -h "mejor w" logs/blend_gbm.log
echo "--- mezcla con gbm_small:"; grep -h "mejor w" logs/blend_gbm_small.log
