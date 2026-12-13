"""
Prueba 04: ¿el realce local mejora la búsqueda de las aves y forma bandadas?

Versión mínima en el plano de la superficie (sin cardumen 3D): los cardúmenes
son parches que aparecen y desaparecen. Un ave en BUSCAR hace una caminata
aleatoria correlacionada; si ve un parche accesible, pasa a COMER. Con realce
local, si ve a otra ave comiendo vuela hacia ella.
La profundidad de cada parche sale del escenario: normal (3-34 m, rango de
Weimerskirch et al. 2012) o El Niño fuerte (75-120 m, Castillo et al. 2025).
El resto de valores son supuestos de prueba.
"""

import sys
import numpy as np

PARAMETROS_PRUEBA = {
    "lado": 3000.0,            # [m] lado del área, supuesto (escala comprimida)
    "velocidad_ave": 10.0,     # [m/s] supuesto
    "radio_deteccion": 60.0,   # [m] ve un parche, supuesto
    "radio_social": 800.0,     # [m] ve aves comiendo, supuesto
    "numero_parches": 4,       # supuesto
    "radio_parche": 30.0,      # [m] supuesto
    "vida_media_parche": 600.0,  # [s] supuesto
    "buceo_maximo": 32.0,      # [m] guanay, Weimerskirch et al. 2012
    "giro_maximo": 0.5,        # [rad/s] desvío aleatorio máximo al buscar, supuesto
}

PROFUNDIDADES = {"normal": (3.0, 34.0), "nino_fuerte": (75.0, 120.0)}


def nuevo_parche(lado, escenario, generador):
    """Crea un parche con posición al azar y profundidad según el escenario."""
    minimo, maximo = PROFUNDIDADES[escenario]
    return {
        "x": generador.uniform(0.2 * lado, lado),
        "y": generador.uniform(0.0, lado),
        "profundidad": generador.uniform(minimo, maximo),
    }


def correr(numero_aves, con_realce, escenario, semilla, pasos=3600):
    """Simula una hora (paso de 1 s) y devuelve indicadores de forrajeo."""
    generador = np.random.default_rng(semilla)
    q = PARAMETROS_PRUEBA
    lado = q["lado"]
    parches = [nuevo_parche(lado, escenario, generador) for _ in range(q["numero_parches"])]
    # Las aves salen de la isla, en el borde izquierdo
    x = np.zeros(numero_aves)
    y = np.full(numero_aves, lado / 2)
    rumbo = generador.uniform(-np.pi / 2, np.pi / 2, numero_aves)
    estado = np.array(["BUSCAR"] * numero_aves, dtype=object)
    primer_hallazgo = np.full(numero_aves, np.nan)
    segundos_comiendo = 0
    tamanos_bandada = []

    for t in range(pasos):
        # Los parches desaparecen al azar y aparecen en otro lugar
        for indice in range(len(parches)):
            if generador.random() < 1.0 / q["vida_media_parche"]:
                parches[indice] = nuevo_parche(lado, escenario, generador)
        comiendo = estado == "COMER"
        for ave in range(numero_aves):
            # ¿Hay un parche accesible a la vista?
            parche_visto = None
            for parche in parches:
                distancia = np.hypot(parche["x"] - x[ave], parche["y"] - y[ave])
                if distancia < q["radio_deteccion"] and parche["profundidad"] <= q["buceo_maximo"]:
                    parche_visto = parche
                    break
            if parche_visto is not None:
                distancia = np.hypot(parche_visto["x"] - x[ave], parche_visto["y"] - y[ave])
                if distancia < q["radio_parche"]:
                    estado[ave] = "COMER"
                    if np.isnan(primer_hallazgo[ave]):
                        primer_hallazgo[ave] = t
                    continue
                rumbo[ave] = np.arctan2(parche_visto["y"] - y[ave], parche_visto["x"] - x[ave])
            else:
                estado[ave] = "BUSCAR"
                objetivo = None
                if con_realce and np.any(comiendo):
                    dx = x[comiendo] - x[ave]
                    dy = y[comiendo] - y[ave]
                    distancias = np.hypot(dx, dy)
                    cercana = np.argmin(distancias)
                    if distancias[cercana] < q["radio_social"]:
                        objetivo = (x[comiendo][cercana], y[comiendo][cercana])
                if objetivo is not None:
                    rumbo[ave] = np.arctan2(objetivo[1] - y[ave], objetivo[0] - x[ave])
                else:
                    rumbo[ave] += generador.uniform(-q["giro_maximo"], q["giro_maximo"])
            x[ave] += q["velocidad_ave"] * np.cos(rumbo[ave])
            y[ave] += q["velocidad_ave"] * np.sin(rumbo[ave])
            # Bordes reflejantes
            if x[ave] < 0 or x[ave] > lado:
                rumbo[ave] = np.pi - rumbo[ave]
                x[ave] = np.clip(x[ave], 0, lado)
            if y[ave] < 0 or y[ave] > lado:
                rumbo[ave] = -rumbo[ave]
                y[ave] = np.clip(y[ave], 0, lado)
        comiendo = estado == "COMER"
        segundos_comiendo += np.sum(comiendo)
        if t % 60 == 0 and np.any(comiendo):
            # Tamaño de bandada: aves comiendo en el mismo parche
            for parche in parches:
                en_parche = np.hypot(x[comiendo] - parche["x"], y[comiendo] - parche["y"]) < q["radio_parche"]
                if np.sum(en_parche) > 0:
                    tamanos_bandada.append(np.sum(en_parche))

    return {
        "fraccion_comiendo": segundos_comiendo / (pasos * numero_aves),
        "minuto_primer_hallazgo": np.nanmean(primer_hallazgo) / 60 if np.any(~np.isnan(primer_hallazgo)) else np.nan,
        "aves_que_comieron": np.mean(~np.isnan(primer_hallazgo)),
        "bandada_media": np.mean(tamanos_bandada) if tamanos_bandada else 0.0,
    }


def main():
    """Imprime los indicadores por condición."""
    print("escenario\taves\trealce\tfraccion_comiendo\tmin_primer_hallazgo\taves_que_comieron\tbandada_media")
    casos = []
    for numero in [10, 50, 150]:
        for realce in [False, True]:
            casos.append(("normal", numero, realce))
    casos.append(("nino_fuerte", 50, True))
    for escenario, numero, realce in casos:
        resultados = [correr(numero, realce, escenario, semilla) for semilla in range(3)]
        media = {clave: np.nanmean([r[clave] for r in resultados]) for clave in resultados[0]}
        print(f"{escenario}\t{numero}\t{realce}\t{media['fraccion_comiendo']:.3f}\t"
              f"{media['minuto_primer_hallazgo']:.1f}\t{media['aves_que_comieron']:.2f}\t"
              f"{media['bandada_media']:.1f}")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
