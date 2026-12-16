#!/usr/bin/env bash
# Corre en la máquina virtual de Google Cloud los experimentos que dependen del
# ambiente y de las aves. Segunda ronda (15/12/2026): fondo real de 61 m, margen
# térmico, aprendizaje entre viajes y salida de la anchoveta hacia la costa.
#   1. experimento 2 (ataque y profundidad en los tres escenarios)
#   2. experimento 3 (realce local)
#   3. experimento 4 (barrido de El Niño)
#   4. LHS-PRCC en El Niño moderado
#   5. LHS-PRCC en año normal
# El experimento 1 (cardumen en espacio abierto) no depende de nada de eso.
# Si la VM se interrumpe, al volver a lanzarlo se salta lo que ya terminó.
# Los LHS-PRCC continúan desde la última corrida guardada; los experimentos 3 y 4
# se repiten completos (guardan sus resultados al final).
#
# Uso (dentro de la VM, en ~/guanayes):  ./nube/correr_todo.sh

set -euo pipefail
cd "$(dirname "$0")/.."
source .venv/bin/activate
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
PROCESOS=$(nproc --all)   # --all: nproc a secas respeta OMP_NUM_THREADS=1 y daría 1
mkdir -p resultados
REGISTRO=resultados/corridas_nube.log

anotar() {
    echo "$(date '+%Y-%m-%d %H:%M:%S')  $1" | tee -a "$REGISTRO"
}

anotar "inicio, $PROCESOS procesos"

if [ -f resultados/exp2/profundidad_resumen.csv ]; then
    anotar "experimento 2 ya hecho: se salta"
else
    anotar "experimento 2: empieza"
    python codigo/experimentos/exp2_ataque.py --procesos "$PROCESOS" 2>&1 | tee -a "$REGISTRO"
    anotar "experimento 2: listo"
fi

if [ -f resultados/exp3/realce_pruebas.csv ] && [ -f resultados/exp3/escenarios_replicas.csv ]; then
    anotar "experimento 3 ya hecho: se salta"
else
    anotar "experimento 3: empieza"
    python codigo/experimentos/exp3_realce_local.py --procesos "$PROCESOS" 2>&1 | tee -a "$REGISTRO"
    anotar "experimento 3: listo"
fi

if [ -f resultados/exp4/tabla_escenarios.csv ]; then
    anotar "experimento 4 ya hecho: se salta"
else
    anotar "experimento 4: empieza"
    python codigo/experimentos/exp4_barrido_nino.py --procesos "$PROCESOS" 2>&1 | tee -a "$REGISTRO"
    anotar "experimento 4: listo"
fi

for ESCENARIO in moderado normal; do
    if [ "$ESCENARIO" = "moderado" ]; then CARPETA=lhs_prcc; else CARPETA=lhs_prcc_normal; fi
    if [ -f "resultados/$CARPETA/prcc.csv" ]; then
        anotar "LHS-PRCC $ESCENARIO ya hecho: se salta"
    else
        anotar "LHS-PRCC $ESCENARIO: empieza"
        python codigo/sensibilidad/lhs_prcc.py --escenario "$ESCENARIO" --procesos "$PROCESOS" 2>&1 | tee -a "$REGISTRO"
        anotar "LHS-PRCC $ESCENARIO: listo"
    fi
done

tar -czf resultados_nube.tar.gz resultados
anotar "todo listo: resultados en ~/guanayes/resultados_nube.tar.gz"
