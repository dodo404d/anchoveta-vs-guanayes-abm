"""
Corridas del modelo completo con mediciones en el tiempo (fases 5 y 6).

correr_simulacion() hace una corrida y devuelve su resumen y su serie de tiempo;
la usan el experimento 4 y el análisis de sensibilidad. Las réplicas se reparten
en procesos con multiprocessing (un hilo de álgebra lineal por proceso).
"""

import os

for variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(variable, "1")

import csv
import sys

import numpy as np

RAIZ = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(RAIZ, "codigo", "modelo"))

from aves import ZAMBULLIRSE  # noqa: E402
from simulacion import Simulacion  # noqa: E402

# Columnas de la serie de tiempo
SERIE = ["tiempo_s", "aves_vivas", "capturas_por_ave", "energia_media", "anchovetas_vivas",
         "profundidad_media", "polarizacion", "bandada_media", "fraccion_zambullendo",
         "capturas_guanay", "capturas_piquero"]


def correr_simulacion(numero_aves, semilla, pasos, cada=300, escenario="normal", intensidad=None,
                      cambios=None, realce=True):
    """
    Una corrida completa. Mide cada `cada` pasos. Devuelve (resumen, serie):
    resumen es un diccionario con los valores finales y serie un arreglo con
    las columnas de SERIE.
    """
    sim = Simulacion(escenario, numero_aves, semilla=semilla, realce=realce,
                     intensidad=intensidad, cambios=cambios)
    serie = []
    zambullendo = 0.0
    vivas = 0.0
    for t in range(1, pasos + 1):
        sim.paso()
        aves = sim.aves
        zambullendo += np.sum(aves.estados == ZAMBULLIRSE)
        vivas += aves.vivas()
        if t % cada == 0:
            bandadas = sim.bandadas()
            vivas_ahora = aves.vivas()
            energia = aves.energia[aves.estados != 5]
            serie.append([t * sim.dt, vivas_ahora, aves.capturas.sum() / numero_aves,
                          energia.mean() if len(energia) else 0.0,
                          sim.total_peces() / sim.peces_iniciales, sim.profundidad_media(),
                          sim.polarizacion_media(), np.mean(bandadas) if bandadas else 0.0,
                          np.sum(aves.estados == ZAMBULLIRSE) / max(vivas_ahora, 1),
                          sim.capturas_por_especie()["guanay"], sim.capturas_por_especie()["piquero"]])
    serie = np.array(serie)
    # Promedios del último tercio de la corrida para las variables que oscilan
    final = serie[int(2 * len(serie) / 3):]
    resumen = {
        "capturas_por_ave": serie[-1, 2],
        "energia_media": serie[-1, 3],
        "aves_vivas": serie[-1, 1],
        "anchovetas_vivas": serie[-1, 4],
        "profundidad_media": final[:, 5].mean(),
        "polarizacion": np.nanmean(final[:, 6]),
        "bandada_media": final[:, 7].mean(),
        "fraccion_zambullendo": zambullendo / max(vivas, 1),
        "capturas_guanay": serie[-1, 9],
        "capturas_piquero": serie[-1, 10],
    }
    return resumen, serie


def escribir_csv(ruta, encabezado, filas):
    """Escribe un CSV completo."""
    with open(ruta, "w", newline="", encoding="utf-8") as archivo:
        escritor = csv.writer(archivo, lineterminator="\n")
        escritor.writerow(encabezado)
        escritor.writerows(filas)


def leer_csv(ruta):
    """Lee un CSV como lista de diccionarios."""
    with open(ruta, encoding="utf-8") as archivo:
        return list(csv.DictReader(archivo))
