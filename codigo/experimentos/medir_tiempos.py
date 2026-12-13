"""
Mide el tiempo por paso del cardumen dentro del ambiente, para decidir la escala
de tiempo (decisión E4). Conviene correrlo en la laptop de la presentación, sin
otros programas pesados abiertos.

Ejecutar desde la raíz del proyecto:  python codigo/experimentos/medir_tiempos.py
"""

import os

for variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(variable, "1")

import sys
import time

import numpy as np

RAIZ = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(RAIZ, "codigo", "modelo"))

from ambiente import Ambiente  # noqa: E402
from anchoveta import Cardumen  # noqa: E402


def medir(numero, pasos_previos=600, pasos=600):
    """Milisegundos por paso de un cardumen ya formado."""
    ambiente = Ambiente("normal", np.random.default_rng(0))
    cardumen = Cardumen(ambiente, np.random.default_rng(0), numero=numero)
    for _ in range(pasos_previos):
        cardumen.paso()
    inicio = time.perf_counter()
    for _ in range(pasos):
        cardumen.paso()
    return 1000.0 * (time.perf_counter() - inicio) / pasos


def main():
    """Imprime la tabla de tiempos."""
    paso_tiempo = 0.1
    print("peces\tms_por_paso\tminutos_por_hora_simulada")
    for numero in (100, 200, 300, 500):
        ms = medir(numero)
        minutos = ms * (3600.0 / paso_tiempo) / 1000.0 / 60.0
        print(f"{numero}\t{ms:.2f}\t{minutos:.1f}")


if __name__ == "__main__":
    main()
