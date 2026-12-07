#!/usr/bin/env bash
# Ronda 15: pseudo-etiquetado (adaptacion a la estacion del test). Puesto 46 con 0.4970: los ajustes
# finos ya no alcanzan. El modelo nunca vio un GFS de jul-ago; aqui entrena tambien con esas horas,
# etiquetadas por el ensemble grande. Regla 7d: solo data oficial (las entradas del test lo son).
#  GPU 0 (simulacion con validacion): maestro big24 (val 0.4010) -> alumnos w96 con --pseudo
#  GPU 1 (para Kaggle): maestro full_big30 (0.49700) -> alumnos w96 --full con --pseudo
# Uso (desde la raiz del repo, dentro de tmux):  setsid nohup bash train/ronda15.sh > logs/ronda15.log 2>&1 &
set -u
export PYTHONUNBUFFERED=1
mkdir -p logs
X="python train/experimentos.py"
seeds() { local M=""; for n in "$@"; do for s in 0 1 2; do M="$M ${n}_s$s"; done; done; echo $M; }

# 1) Rehacer los ensembles maestros para que guarden val_pred.npy / test_pred.npy
V24=$(seeds w96 w64 stop26 w128 lag_c2 lag_c3 wd1e3 wd1e2)
F30=$(seeds full_w96 full_lag_c3 full_wd1e3 full_wd1e2 full_lag_c2 full_ema_lw full_w64 full_w128 full_stop26 full_lstm)
$X --ensemble $V24 --out big24 > logs/big24.log 2>&1
$X --ensemble $F30 --out full_big30 > logs/full_big30.log 2>&1

# 2) Alumnos
E="$X --model unet --target gfs --loss-w metric --ema 0.998 --epochs 40 --stop-at 21 --width 96 --seeds 3"
CUDA_VISIBLE_DEVICES=0 $E --name pse_w96 --pseudo big24 > logs/pse_w96.log 2>&1 &
CUDA_VISIBLE_DEVICES=1 $E --name full_pse_w96 --pseudo full_big30 --full > logs/full_pse_w96.log 2>&1 &
wait

# 3) Mezclas: maestro + alumnos
$X --ensemble $V24 $(seeds pse_w96) --out big24_pse > logs/big24_pse.log 2>&1
$X --ensemble $F30 $(seeds full_pse_w96) --out full_big30_pse > logs/full_big30_pse.log 2>&1

echo "Ronda 15 terminada. Referencias: w96 media 0.3894 / ens 0.3973 · big24 0.4010"
grep -h "Ensemble val" logs/big24.log
grep -h "semillas\|Ensemble val" logs/pse_w96.log
grep -h "Ensemble val" logs/big24_pse.log
echo "--- Kaggle:"
tail -n 1 logs/full_pse_w96.log logs/full_big30_pse.log
