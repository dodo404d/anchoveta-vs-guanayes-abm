"""
Prueba 02: ¿aparecen los estados colectivos de Couzin et al. (2002)?

Corre cuatro combinaciones de (delta_ro, delta_ra) que en la Fig. 3 del paper
corresponden a enjambre, toro, grupo paralelo dinámico y grupo muy paralelo,
con la regla métrica original y con la variante topológica (k = 7 vecinos).
Reporta polarización p y momento angular m promediados en los últimos pasos.
"""

import sys
import numpy as np
import prototipo_couzin as pc

COMBINACIONES = {
    "enjambre": (0.0, 10.0),
    "toro": (1.5, 14.0),
    "paralelo_dinamico": (5.0, 10.0),
    "muy_paralelo": (12.0, 10.0),
}


def correr(delta_ro, delta_ra, k_vecinos, semilla, numero=100, pasos=2000):
    """Devuelve p, m y número de grupos medios en el último 25 % de los pasos."""
    generador = np.random.default_rng(semilla)
    p = pc.parametros_base()
    p["delta_ro"] = delta_ro
    p["delta_ra"] = delta_ra
    p["k_vecinos"] = k_vecinos
    posiciones, direcciones = pc.condicion_inicial(numero, 6.0, generador)
    radio_enlace = p["rr"] + delta_ro + delta_ra
    registro = []
    for t in range(pasos):
        posiciones, direcciones = pc.paso(posiciones, direcciones, p, generador)
        if t >= 0.75 * pasos and t % 10 == 0:
            registro.append(pc.metricas(posiciones, direcciones, radio_enlace))
    p_media = np.mean([r["polarizacion"] for r in registro])
    m_media = np.mean([r["momento_angular"] for r in registro])
    g_media = np.mean([r["numero_grupos"] for r in registro])
    return p_media, m_media, g_media


def main():
    """Imprime p y m por estado, regla y réplica."""
    print("estado\tregla\treplica\tp\tm\tgrupos")
    for estado, (dro, dra) in COMBINACIONES.items():
        for regla, k in [("metrica", None), ("topologica_k7", 7)]:
            for replica in range(3):
                p_media, m_media, g_media = correr(dro, dra, k, semilla=replica)
                print(f"{estado}\t{regla}\t{replica}\t{p_media:.2f}\t{m_media:.2f}\t{g_media:.1f}")
                sys.stdout.flush()


if __name__ == "__main__":
    main()
