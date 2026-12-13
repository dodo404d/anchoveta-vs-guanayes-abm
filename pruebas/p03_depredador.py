"""
Prueba 03: ¿la huida con memoria corta y contagio reduce las capturas?

Un depredador de prueba persigue al pez más cercano. Se comparan:
- sin_depredador: referencia;
- huida_individual: solo huye el pez que ve al depredador;
- huida_contagiada: además, un pez que ve a una vecina alarmada copia la
  última posición de la amenaza que ella recuerda (memoria de pocos pasos).
Todos los parámetros de huida y del depredador son supuestos de prueba.
"""

import sys
import numpy as np
from scipy.spatial import cKDTree
import prototipo_couzin as pc

PARAMETROS_PRUEBA = {
    "radio_deteccion": 4.0,      # [unidades] supuesto
    "memoria_pasos": 10,         # pasos que se recuerda la amenaza, supuesto
    "factor_huida": 1.5,         # velocidad de huida / velocidad normal, supuesto
    "factor_giro_huida": 2.0,    # giro más rápido al huir, supuesto
    "velocidad_depredador": 5.0, # [unidades/s] supuesto (más rápido que s = 3)
    "radio_captura": 0.6,        # [unidades] supuesto
    "pausa_captura": 20,         # pasos de manipulación tras una captura, supuesto
}


def correr(condicion, semilla, numero=300, pasos=1500):
    """Simula una condición y devuelve capturas y métricas medias del cardumen."""
    generador = np.random.default_rng(semilla)
    p = pc.parametros_base()
    p.update({"delta_ro": 5.0, "delta_ra": 10.0, "k_vecinos": 7})
    p.update(PARAMETROS_PRUEBA)
    posiciones, direcciones = pc.condicion_inicial(numero, 7.0, generador)
    for _ in range(300):  # el cardumen se forma antes del ataque
        posiciones, direcciones = pc.paso(posiciones, direcciones, p, generador)

    centro = posiciones.mean(axis=0)
    depredador = centro + np.array([25.0, 0.0, 0.0])
    alerta = np.zeros(len(posiciones), dtype=int)          # pasos de memoria restantes
    amenaza_recordada = np.zeros((len(posiciones), 3))     # última posición vista
    capturas = 0
    pausa = 0
    registro = []

    for t in range(pasos):
        huida = None
        if condicion != "sin_depredador":
            # 1. Detección directa del depredador
            distancia_dep = np.linalg.norm(posiciones - depredador, axis=1)
            ve_depredador = distancia_dep < p["radio_deteccion"]
            alerta[ve_depredador] = p["memoria_pasos"]
            amenaza_recordada[ve_depredador] = depredador
            # 2. Contagio: copiar la amenaza de una vecina alarmada
            if condicion == "huida_contagiada":
                _, vecinos = cKDTree(posiciones).query(posiciones, k=p["k_vecinos"] + 1)
                for pez in range(len(posiciones)):
                    if alerta[pez] > 0:
                        continue
                    for vecino in vecinos[pez, 1:]:
                        if vecino < len(posiciones) and alerta[vecino] > 1:
                            alerta[pez] = alerta[vecino] - 1
                            amenaza_recordada[pez] = amenaza_recordada[vecino]
                            break
            huida = np.zeros_like(posiciones)
            alarmados = alerta > 0
            huida[alarmados] = posiciones[alarmados] - amenaza_recordada[alarmados]
            alerta[alarmados] -= 1

        posiciones, direcciones = pc.paso(posiciones, direcciones, p, generador, huida=huida)

        if condicion != "sin_depredador":
            # 3. El depredador persigue al pez más cercano y captura si lo alcanza
            distancia_dep = np.linalg.norm(posiciones - depredador, axis=1)
            objetivo = np.argmin(distancia_dep)
            if pausa > 0:
                pausa -= 1
            elif distancia_dep[objetivo] < p["radio_captura"]:
                capturas += 1
                pausa = p["pausa_captura"]
                posiciones = np.delete(posiciones, objetivo, axis=0)
                direcciones = np.delete(direcciones, objetivo, axis=0)
                alerta = np.delete(alerta, objetivo)
                amenaza_recordada = np.delete(amenaza_recordada, objetivo, axis=0)
            else:
                rumbo = posiciones[objetivo] - depredador
                rumbo = rumbo / np.linalg.norm(rumbo)
                depredador = depredador + p["velocidad_depredador"] * p["tau"] * rumbo

        if t % 10 == 0:
            m = pc.metricas(posiciones, direcciones, radio_enlace=3.0)
            hueco = np.min(np.linalg.norm(posiciones - depredador, axis=1))
            m["hueco_depredador"] = hueco
            registro.append(m)

    resumen = {"capturas": capturas}
    for clave in ["polarizacion", "momento_angular", "vecino_cercano",
                  "numero_grupos", "hueco_depredador"]:
        resumen[clave] = np.mean([r[clave] for r in registro])
    return resumen


def main():
    """Imprime los resultados por condición y réplica."""
    print("condicion\treplica\tcapturas\tp\tm\tvecino_cercano\tgrupos\thueco")
    for condicion in ["sin_depredador", "huida_individual", "huida_contagiada"]:
        for replica in range(5):
            r = correr(condicion, semilla=replica)
            print(f"{condicion}\t{replica}\t{r['capturas']}\t{r['polarizacion']:.2f}\t"
                  f"{r['momento_angular']:.2f}\t{r['vecino_cercano']:.2f}\t"
                  f"{r['numero_grupos']:.1f}\t{r['hueco_depredador']:.2f}")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
