#!/usr/bin/env bash
# Ronda 5: candidato para Kaggle entrenado con TODA la data (incluye la ultima quincena de junio).
# Config ganadora: U-Net, --target gfs --loss-w metric --ema 0.998, plan de 40 epocas cortado en la 21.
# Uso (desde la raiz del repo):  bash train/ronda5.sh
set -u
export PYTHONUNBUFFERED=1
mkdir -p logs
E="python train/experimentos.py --model unet --target gfs --loss-w metric --ema 0.998 --epochs 40 --stop-at 21"

# GPU 0: control. Con validacion y la semilla 0 debe repetir EXACTO el 0.3865 de ema_lw_s0
# (modo determinista). Si da otro numero, algo cambio y no hay que confiar en el --full.
CUDA_VISIBLE_DEVICES=0 $E --name check_stop21 > logs/check_stop21.log 2>&1 &

# GPU 1: el candidato real, 3 semillas con toda la data + su ensemble (con submission)
CUDA_VISIBLE_DEVICES=1 $E --name full_ema_lw --full --seeds 3 > logs/full_ema_lw.log 2>&1 &

wait
echo "Ronda 5 terminada."
grep -h "Listo" logs/check_stop21.log
tail -n 1 logs/full_ema_lw.log
