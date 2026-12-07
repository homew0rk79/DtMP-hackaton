#!/usr/bin/env bash
# Ronda 16: contexto de gran escala. La interpolacion a la grilla WRF solo usa 8x4 de los 17x13
# puntos GFS (~14%): el modelo nunca vio el flujo de fuera del dominio. --ctx agrega un codificador
# del GFS completo inyectado en el cuello de la U-Net. Referencias: w96 media 0.3894 / ens 0.3973,
# w48 (ema_lw) media ~0.385. Kaggle: full_big30 0.49700.
# Uso (desde la raiz del repo, dentro de tmux):  setsid nohup bash train/ronda16.sh > logs/ronda16.log 2>&1 &
set -u
export PYTHONUNBUFFERED=1
mkdir -p logs
X="python train/experimentos.py"
E="$X --model unet --target gfs --loss-w metric --ema 0.998 --epochs 40 --stop-at 21 --seeds 3 --ctx"
seeds() { local M=""; for n in "$@"; do for s in 0 1 2; do M="$M ${n}_s$s"; done; done; echo $M; }

# Validacion primero y, en la misma GPU, la version full para Kaggle
(
  CUDA_VISIBLE_DEVICES=0 $E --name ctx_w96 --width 96 > logs/ctx_w96.log 2>&1
  CUDA_VISIBLE_DEVICES=0 $E --name full_ctx_w96 --width 96 --full > logs/full_ctx_w96.log 2>&1
) &
(
  CUDA_VISIBLE_DEVICES=1 $E --name ctx_w48 --width 48 > logs/ctx_w48.log 2>&1
  CUDA_VISIBLE_DEVICES=1 $E --name full_ctx_w48 --width 48 --full > logs/full_ctx_w48.log 2>&1
) &
wait

# Validacion: ctx solo, y ctx + big24 (lo que aporta al ensemble actual)
V24=$(seeds w96 w64 stop26 w128 lag_c2 lag_c3 wd1e3 wd1e2)
$X --ensemble $(seeds ctx_w96 ctx_w48) --out ctx6 > logs/ctx6.log 2>&1
$X --ensemble $V24 $(seeds ctx_w96 ctx_w48) --out big24_ctx > logs/big24_ctx.log 2>&1

# Kaggle: ctx solo (6 modelos), y big30 + ctx (36 modelos)
F30=$(seeds full_w96 full_lag_c3 full_wd1e3 full_wd1e2 full_lag_c2 full_ema_lw full_w64 full_w128 full_stop26 full_lstm)
$X --ensemble $(seeds full_ctx_w96 full_ctx_w48) --out full_ctx6 > logs/full_ctx6.log 2>&1
$X --ensemble $F30 $(seeds full_ctx_w96 full_ctx_w48) --out full_big36_ctx > logs/full_big36_ctx.log 2>&1

echo "Ronda 16 terminada. Referencias: w96 media 0.3894 / ens 0.3973 · big24 0.4010"
grep -h "semillas\|Ensemble val" logs/ctx_w96.log logs/ctx_w48.log
echo "--- ctx6:";      grep -h "Ensemble val" logs/ctx6.log
echo "--- big24_ctx:"; grep -h "Ensemble val" logs/big24_ctx.log
echo "--- Kaggle:"
tail -n 1 logs/full_ctx6.log logs/full_big36_ctx.log
