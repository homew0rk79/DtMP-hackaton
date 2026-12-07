#!/usr/bin/env bash
# Ronda 4: ajuste del decay de EMA y ConvLSTM para dar diversidad al ensemble.
# Base (ganadora de la ronda 3): --target gfs --loss-w metric --ema 0.998  ->  ema_lw (media 0.385)
# Uso (desde la raiz del repo, dentro de tmux):  bash train/ronda4.sh
set -u
export PYTHONUNBUFFERED=1
mkdir -p logs
E="python train/experimentos.py --target gfs --loss-w metric --seeds 3"

# GPU 0: EMA mas lento (promedia mas pasos)
(
  CUDA_VISIBLE_DEVICES=0 $E --model unet --name ema999 --ema 0.999 > logs/ema999.log 2>&1
  CUDA_VISIBLE_DEVICES=0 $E --model unet --name ema9995 --ema 0.9995 > logs/ema9995.log 2>&1
) &

# GPU 1: ConvLSTM con la configuracion base (otra arquitectura = errores distintos)
(
  CUDA_VISIBLE_DEVICES=1 $E --model convlstm --name lstm_ema_lw --ema 0.998 > logs/lstm_ema_lw.log 2>&1
) &

wait

# Ensemble mixto: las 3 U-Net de la ronda 3 + las 3 ConvLSTM
python train/experimentos.py --ensemble ema_lw_s0 ema_lw_s1 ema_lw_s2 \
  lstm_ema_lw_s0 lstm_ema_lw_s1 lstm_ema_lw_s2 --out mix_r4 > logs/mix_r4.log 2>&1

echo "Ronda 4 terminada. Resumen:"
grep -h "semillas\|Ensemble val" logs/ema999.log logs/ema9995.log logs/lstm_ema_lw.log logs/mix_r4.log
