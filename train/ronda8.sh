#!/usr/bin/env bash
# Ronda 8: ventana temporal. Hasta ahora la entrada era [t-2, t-1, t] (--lags 2,1,0).
# El test es una serie horaria continua, asi que tambien hay horas FUTURAS (lag negativo):
# el GFS es pronostico, en operacion esas horas ya existen.
# Base: w96 de la ronda 6 (media 0.3894, ensemble 0.3973).
# Uso (desde la raiz del repo, dentro de tmux):  setsid nohup bash train/ronda8.sh > logs/ronda8.log 2>&1 &
set -u
export PYTHONUNBUFFERED=1
mkdir -p logs
E="python train/experimentos.py --model unet --target gfs --loss-w metric --ema 0.998 --epochs 40 --stop-at 21 --width 96 --seeds 3"

# GPU 0: ventanas centradas (pasado + futuro)
(
  CUDA_VISIBLE_DEVICES=0 $E --name lag_c2 --lags 2,1,0,-1,-2 > logs/lag_c2.log 2>&1
  CUDA_VISIBLE_DEVICES=0 $E --name lag_c6 --lags 6,3,2,1,0,-1,-2,-3,-6 > logs/lag_c6.log 2>&1
) &

# GPU 1: solo pasado mas largo (no depende del futuro) y centrada +-3 hora a hora
(
  CUDA_VISIBLE_DEVICES=1 $E --name lag_p6 --lags 6,5,4,3,2,1,0 > logs/lag_p6.log 2>&1
  CUDA_VISIBLE_DEVICES=1 $E --name lag_c3 --lags 3,2,1,0,-1,-2,-3 > logs/lag_c3.log 2>&1
) &

wait
echo "Ronda 8 terminada. Resumen (referencia: w96 media 0.3894, ensemble 0.3973):"
grep -h "semillas\|Ensemble val" logs/lag_c2.log logs/lag_c6.log logs/lag_p6.log logs/lag_c3.log
