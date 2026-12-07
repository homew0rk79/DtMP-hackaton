#!/usr/bin/env bash
# Ronda 17: contexto ESPACIAL del GFS completo (ronda 16 lo metio como un vector global y aun asi
# bajo RH ~3%; big24_ctx val 0.4027, Kaggle full_big36_ctx 0.49761).
#  conv: CNN dilatada sobre el GFS 17x13, muestreada en la posicion de cada pixel WRF
#  attn: atencion cruzada pixel WRF -> 221 puntos GFS con sesgo por posicion relativa (tipo grafo)
# Uso (desde la raiz del repo, dentro de tmux):  setsid nohup bash train/ronda17.sh > logs/ronda17.log 2>&1 &
set -u
export PYTHONUNBUFFERED=1
mkdir -p logs
X="python train/experimentos.py"
E="$X --model unet --target gfs --loss-w metric --ema 0.998 --epochs 40 --stop-at 21 --width 96 --seeds 3"
seeds() { local M=""; for n in "$@"; do for s in 0 1 2; do M="$M ${n}_s$s"; done; done; echo $M; }

(
  CUDA_VISIBLE_DEVICES=0 $E --name map_conv --ctx-map conv > logs/map_conv.log 2>&1
  CUDA_VISIBLE_DEVICES=0 $E --name full_map_conv --ctx-map conv --full > logs/full_map_conv.log 2>&1
) &
(
  CUDA_VISIBLE_DEVICES=1 $E --name map_attn --ctx-map attn > logs/map_attn.log 2>&1
  CUDA_VISIBLE_DEVICES=1 $E --name full_map_attn --ctx-map attn --full > logs/full_map_attn.log 2>&1
) &
wait

# Validacion: sobre big24_ctx (24 + 6 ctx), cuanto suma cada una y las dos juntas
V30=$(seeds w96 w64 stop26 w128 lag_c2 lag_c3 wd1e3 wd1e2 ctx_w96 ctx_w48)
$X --ensemble $V30 $(seeds map_conv) --out v_conv > logs/v_conv.log 2>&1
$X --ensemble $V30 $(seeds map_attn) --out v_attn > logs/v_attn.log 2>&1
$X --ensemble $V30 $(seeds map_conv map_attn) --out v_both > logs/v_both.log 2>&1

# Kaggle: big36_ctx + las dos (42 modelos)
F36=$(seeds full_w96 full_lag_c3 full_wd1e3 full_wd1e2 full_lag_c2 full_ema_lw full_w64 full_w128 \
            full_stop26 full_lstm full_ctx_w96 full_ctx_w48)
$X --ensemble $F36 $(seeds full_map_conv full_map_attn) --out full_big42_map > logs/full_big42_map.log 2>&1

echo "Ronda 17 terminada. Referencias: w96 media 0.3894 / ens 0.3973 · ctx_w96 0.3895 · big24_ctx 0.4027"
grep -h "semillas\|Ensemble val" logs/map_conv.log logs/map_attn.log
echo "--- big24_ctx + conv:";  grep -h "Ensemble val" logs/v_conv.log
echo "--- big24_ctx + attn:";  grep -h "Ensemble val" logs/v_attn.log
echo "--- big24_ctx + ambas:"; grep -h "Ensemble val" logs/v_both.log
echo "--- Kaggle:"; tail -n 1 logs/full_big42_map.log
