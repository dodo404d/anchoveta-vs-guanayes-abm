#!/usr/bin/env bash
# Prueba corta en la VM: corre una versión mínima de cada experimento para revisar
# que el entorno funciona y medir tiempos. Al terminar BORRA lo que escribió, para
# que correr_todo.sh empiece limpio.
#
# Uso (dentro de la VM, en ~/guanayes):  ./nube/prueba_corta.sh

set -euo pipefail
cd "$(dirname "$0")/.."
source .venv/bin/activate
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
PROCESOS=$(nproc --all)   # --all: nproc a secas respeta OMP_NUM_THREADS=1 y daría 1

echo "== comprobaciones del modelo"
(cd codigo/modelo && python verificar_cardumen.py | tail -1 && python verificar_aves.py | tail -1)

echo "== experimento 3 (2 réplicas)"
time python codigo/experimentos/exp3_realce_local.py realce --replicas 2 --procesos "$PROCESOS"

echo "== experimento 4 (1 réplica, 1 min simulado)"
time python codigo/experimentos/exp4_barrido_nino.py --replicas 1 --pasos 600 --procesos "$PROCESOS"

echo "== LHS-PRCC en año normal (30 muestras, 5 min simulados)"
time python codigo/sensibilidad/lhs_prcc.py --escenario normal --muestras 30 --pasos 3000 --procesos "$PROCESOS"

echo "== se borran los resultados de la prueba"
rm -rf resultados/exp3 resultados/exp4 resultados/lhs_prcc resultados/lhs_prcc_normal
rm -f figuras/f04_*.png figuras/f05_*.png figuras/f06_*.png
echo "prueba lista: si no hubo errores, lanzar ./nube/correr_todo.sh dentro de tmux"
