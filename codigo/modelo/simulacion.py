"""
Bucle principal del modelo (fase 4): ambiente, cardúmenes de anchoveta y aves.

En cada paso de 0.1 s:
  1. Cada cardumen se mueve; sus anchovetas ven a las aves que están bajo el agua.
  2. Las aves deciden y se mueven en orden aleatorio; las capturas se aplican
     al final del paso (así ninguna ave ve un índice que cambió a mitad de paso).
  3. El ambiente avanza (plancton y reloj).

Ejecutar desde codigo/modelo/ para una prueba rápida:  python simulacion.py
"""

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

import metricas as M
import parametros as P
from ambiente import Ambiente
from anchoveta import Cardumen
from aves import Aves, ZAMBULLIRSE


def parametros_con_cambios(cambios=None):
    """
    Copias de los diccionarios de parametros.py con los cambios pedidos.
    Devuelve (CARDUMEN, ANCHOVETA, HUIDA, AVES, ESPECIES).
    """
    import copy
    tablas = {"CARDUMEN": dict(P.CARDUMEN), "ANCHOVETA": dict(P.ANCHOVETA), "HUIDA": dict(P.HUIDA),
              "AVES": dict(P.AVES), "ESPECIES": copy.deepcopy(P.ESPECIES)}
    for clave, valor in (cambios or {}).items():
        destino = tablas[clave[0]]
        for parte in clave[1:-1]:
            destino = destino[parte]
        if clave[-1] not in destino:
            raise KeyError("Parámetro desconocido: " + " / ".join(clave))
        destino[clave[-1]] = type(destino[clave[-1]])(valor)
    return (tablas["CARDUMEN"], tablas["ANCHOVETA"], tablas["HUIDA"], tablas["AVES"], tablas["ESPECIES"])


class Simulacion:
    """Una corrida completa del modelo."""

    def __init__(self, escenario, numero_aves, semilla, realce=True, memoria=True,
                 numero_cardumenes=None, agentes_por_cardumen=None, contagio=True,
                 intensidad=None, cambios=None):
        """
        Crea el ambiente, reparte los cardúmenes al azar y suelta las aves desde la isla.
        intensidad: de 0 (normal) a 1 (El Niño fuerte); reemplaza al escenario (fase 5).
        cambios: valores que reemplazan a los de parametros.py, como
            {("AVES", "velocidad_vuelo"): 12.0, ("ESPECIES", "guanay", "velocidad_buceo"): 4.0}
            (análisis de sensibilidad, fase 6).
        """
        self.generador = np.random.default_rng(semilla)
        self.ambiente = Ambiente(escenario, self.generador, intensidad=intensidad)
        p, a, h, q, especies = parametros_con_cambios(cambios)
        self.p = p
        self.dt = p["paso_tiempo"]
        numero_cardumenes = p["numero_cardumenes"] if numero_cardumenes is None else numero_cardumenes
        self.cardumenes = []
        for _ in range(numero_cardumenes):
            # Lejos de la isla y de las paredes [supuesto]
            centro = (self.generador.uniform(150.0, 550.0), self.generador.uniform(50.0, 550.0),
                      -p["profundidad_inicial"])
            self.cardumenes.append(Cardumen(self.ambiente, self.generador, numero=agentes_por_cardumen,
                                            centro=centro, contagio=contagio, p=p, a=a, h=h))
        self.aves = Aves(self.ambiente, self.generador, numero_aves, realce=realce, memoria=memoria,
                         q=q, especies=especies)
        self.tiempo = 0.0
        self.peces_iniciales = sum(c.total_peces() for c in self.cardumenes)

    def paso(self):
        """Avanza un paso de tiempo."""
        amenazas = self.aves.amenazas()
        for cardumen in self.cardumenes:
            cardumen.paso(amenazas)
        capturas = self.aves.paso(self.cardumenes, self.dt, self.tiempo)
        # Se aplican de mayor a menor índice para que eliminar no corra los demás
        for k, indice in sorted(capturas, key=lambda c: (c[0], -c[1])):
            self.cardumenes[k].capturar_pez(indice)
        self.ambiente.actualizar(self.dt)
        self.tiempo += self.dt

    def bandadas(self):
        """
        Tamaño de cada bandada. Una bandada es un grupo de aves que se zambullen
        cerca unas de otras: dos aves están unidas si las separan menos de
        distancia_bandada en el plano, y las bandadas son las componentes conexas
        (un ave sola cuenta como bandada de 1). No depende del número de cardúmenes.
        """
        zambullendo = np.flatnonzero(self.aves.estados == ZAMBULLIRSE)
        if len(zambullendo) == 0:
            return []
        puntos = self.aves.posiciones[zambullendo, :2]
        pares = np.array(sorted(cKDTree(puntos).query_pairs(self.aves.q["distancia_bandada"])), dtype=int)
        n = len(zambullendo)
        if len(pares) == 0:
            return [1] * n
        enlaces = coo_matrix((np.ones(len(pares)), (pares[:, 0], pares[:, 1])), shape=(n, n))
        _, etiquetas = connected_components(enlaces, directed=False)
        return [int(c) for c in np.bincount(etiquetas)]

    def capturas_por_especie(self):
        """Capturas medias por ave de cada especie (guanay y piquero)."""
        resultado = {}
        for especie in ("guanay", "piquero"):
            de_especie = self.aves.especie == especie
            resultado[especie] = float(self.aves.capturas[de_especie].mean()) if np.any(de_especie) else float("nan")
        return resultado

    def polarizacion_media(self):
        """Polarización media de los cardúmenes (cada uno con su propia p)."""
        valores = [M.polarizacion(c.direcciones) for c in self.cardumenes if c.numero > 1]
        return float(np.mean(valores)) if valores else float("nan")

    def total_peces(self):
        """Anchovetas que quedan en todos los cardúmenes."""
        return sum(c.total_peces() for c in self.cardumenes)

    def profundidad_media(self):
        """Profundidad media de todas las anchovetas-agente."""
        posiciones = np.concatenate([c.posiciones for c in self.cardumenes])
        return M.profundidad_media(posiciones)


def main():
    """Prueba rápida: 5 minutos con 60 aves en cada escenario."""
    for escenario in P.ESCENARIOS:
        sim = Simulacion(escenario, 60, semilla=1)
        for _ in range(3000):
            sim.paso()
        a = sim.aves
        print(f"{escenario}: capturas {a.capturas.sum()}, aves vivas {a.vivas()}, "
              f"profundidad media {sim.profundidad_media():.1f} m, "
              f"aves que encontraron peces {np.mean(~np.isnan(a.primer_hallazgo)):.2f}")


if __name__ == "__main__":
    main()
