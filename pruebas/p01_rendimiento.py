"""
Prueba 01: rendimiento del paso de Couzin en la laptop.

Compara tres variantes con un cardumen ya formado:
- métrica vectorizada: todos los vecinos dentro de ra (Couzin 2002);
- topológica vectorizada: solo los k vecinos más cercanos dentro de ra;
- métrica con bucle por pez (estilo del curso), solo para N pequeño.
"""

import sys
import time
import numpy as np
import prototipo_couzin as pc


def medir(numero, k_vecinos, vectorizado, pasos, generador):
    """Tiempo medio por paso (ms) y pares de vecinos por pez."""
    p = pc.parametros_base()
    p["delta_ro"] = 6.0   # grupo paralelo dinámico: cardumen compacto y en movimiento
    p["delta_ra"] = 6.0
    p["k_vecinos"] = k_vecinos
    radio = 1.0 * numero ** (1.0 / 3.0)
    posiciones, direcciones = pc.condicion_inicial(numero, radio, generador)
    for _ in range(30):  # calentamiento: el cardumen se compacta
        posiciones, direcciones = pc.paso(posiciones, direcciones, p, generador)
    inicio = time.perf_counter()
    for _ in range(pasos):
        posiciones, direcciones = pc.paso(posiciones, direcciones, p, generador,
                                          vectorizado=vectorizado)
    tiempo = 1000.0 * (time.perf_counter() - inicio) / pasos
    ra = p["rr"] + p["delta_ro"] + p["delta_ra"]
    from scipy.spatial import cKDTree
    pares_por_pez = 2 * len(cKDTree(posiciones).query_pairs(ra)) / numero
    return tiempo, pares_por_pez


def main():
    """Imprime la tabla de tiempos por paso."""
    generador = np.random.default_rng(1)
    print("N\tmetrica_ms\tpares_por_pez\ttopologica_k7_ms\tbucle_ms")
    for numero in [100, 250, 500, 1000, 2000]:
        t_met, pares = medir(numero, None, True, 10, generador)
        t_top, _ = medir(numero, 7, True, 20, generador)
        texto_bucle = "-"
        if numero <= 250:
            t_bucle, _ = medir(numero, None, False, 3, generador)
            texto_bucle = f"{t_bucle:.0f}"
        print(f"{numero}\t{t_met:.1f}\t{pares:.0f}\t{t_top:.2f}\t{texto_bucle}")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
