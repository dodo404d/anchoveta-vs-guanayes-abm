"""
Prueba 05: ¿cuántos vecinos k necesita la regla topológica para no fragmentarse?

La prueba 02 mostró que con k = 7 el cardumen se rompe en muchos grupos y no
aparece el toro. Aquí se barre k con N = 300 en dos estados (toro y paralelo
dinámico) y se mide el número de grupos, p, m y el tiempo por paso.
"""

import sys
import time
import numpy as np
import prototipo_couzin as pc


def correr(delta_ro, delta_ra, k_vecinos, semilla, numero=300, pasos=2000):
    """Devuelve p, m, grupos y fracción en el grupo mayor (último 25 %) y ms por paso."""
    generador = np.random.default_rng(semilla)
    p = pc.parametros_base()
    p.update({"delta_ro": delta_ro, "delta_ra": delta_ra, "k_vecinos": k_vecinos})
    posiciones, direcciones = pc.condicion_inicial(numero, 8.0, generador)
    radio_enlace = p["rr"] + delta_ro + delta_ra
    registro = []
    inicio = time.perf_counter()
    for t in range(pasos):
        posiciones, direcciones = pc.paso(posiciones, direcciones, p, generador)
        if t >= 0.75 * pasos and t % 20 == 0:
            registro.append(pc.metricas(posiciones, direcciones, radio_enlace))
    ms = 1000 * (time.perf_counter() - inicio) / pasos
    resumen = {clave: np.mean([r[clave] for r in registro])
               for clave in ["polarizacion", "momento_angular", "numero_grupos", "fraccion_grupo_mayor"]}
    resumen["ms"] = ms
    return resumen


def main():
    """Imprime la tabla del barrido de k."""
    print("estado\tk\treplica\tp\tm\tgrupos\tfraccion_mayor\tms_paso")
    for estado, (dro, dra) in {"toro": (1.5, 14.0), "paralelo_dinamico": (5.0, 10.0)}.items():
        for k in [7, 15, 30]:
            for replica in range(2):
                r = correr(dro, dra, k, replica)
                print(f"{estado}\t{k}\t{replica}\t{r['polarizacion']:.2f}\t{r['momento_angular']:.2f}\t"
                      f"{r['numero_grupos']:.1f}\t{r['fraccion_grupo_mayor']:.2f}\t{r['ms']:.1f}")
                sys.stdout.flush()


if __name__ == "__main__":
    main()
