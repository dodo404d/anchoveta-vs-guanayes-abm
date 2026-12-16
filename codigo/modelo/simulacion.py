"""
Bucle principal del modelo (fase 4): ambiente, cardúmenes de anchoveta y aves.

En cada paso de 0.1 s:
  1. Cada cardumen se mueve; sus anchovetas ven a las aves que están bajo el agua.
  2. Las aves deciden y se mueven en orden aleatorio; las capturas se aplican
     al final del paso (así ninguna ave ve un índice que cambió a mitad de paso).
  3. Si en la columna vuelve a haber agua apta, los cardúmenes que salieron de
     la caja vuelven a entrar desde la costa, uno cada intervalo_regreso.
  4. El ambiente avanza (plancton y reloj).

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
    Devuelve (CARDUMEN, ANCHOVETA, HUIDA, AVES, ESPECIES); AVES lleva además
    los parámetros de APRENDIZAJE.
    """
    import copy
    tablas = {"CARDUMEN": dict(P.CARDUMEN), "ANCHOVETA": dict(P.ANCHOVETA), "HUIDA": dict(P.HUIDA),
              "AVES": dict(P.AVES), "ESPECIES": copy.deepcopy(P.ESPECIES), "APRENDIZAJE": dict(P.APRENDIZAJE)}
    for clave, valor in (cambios or {}).items():
        destino = tablas[clave[0]]
        for parte in clave[1:-1]:
            destino = destino[parte]
        if clave[-1] not in destino:
            raise KeyError("Parámetro desconocido: " + " / ".join(clave))
        destino[clave[-1]] = type(destino[clave[-1]])(valor)
    aves = dict(tablas["AVES"], **tablas["APRENDIZAJE"])
    return (tablas["CARDUMEN"], tablas["ANCHOVETA"], tablas["HUIDA"], aves, tablas["ESPECIES"])


def profundidad_habitable(ambiente, p=P.CARDUMEN, a=P.ANCHOVETA):
    """
    Profundidad [m] donde las reglas dejarían al cardumen al empezar:
    - de noche, o si toda el agua está más fría que la temperatura máxima,
      la profundidad_inicial (mediana de 7 m en año normal, Weimerskirch et al. 2012);
    - de día con agua caliente arriba, 5 m bajo la isoterma de la temperatura
      máxima (la regla PROFUNDIZAR lo lleva ahí), sin bajar de la franja de
      ESPESOR_BORDE_OXICLINA + 2 m sobre el piso (la oxiclina o el fondo)
      [derivado de las reglas].
    """
    isoterma = ambiente.profundidad_isoterma(a["temperatura_maxima"] - a.get("anticipacion_temperatura", 0.0))
    evita_calor = ambiente.es_de_dia() or a["evita_calor_de_noche"]
    if isoterma is None or not evita_calor:
        return p["profundidad_inicial"]
    piso = ambiente.piso() - P.ESPESOR_BORDE_OXICLINA - 2.0
    return max(p["profundidad_inicial"], min(isoterma + 5.0, piso))


class Simulacion:
    """Una corrida completa del modelo."""

    def __init__(self, escenario, numero_aves, semilla, realce=True, memoria=True,
                 numero_cardumenes=None, agentes_por_cardumen=None, contagio=True,
                 intensidad=None, cambios=None, inicio_habitable=False, aprendizaje=True):
        """
        Crea el ambiente, reparte los cardúmenes al azar y suelta las aves desde la isla.
        intensidad: de 0 (normal) a 1 (El Niño fuerte); reemplaza al escenario (fase 5).
        cambios: valores que reemplazan a los de parametros.py, como
            {("AVES", "velocidad_vuelo"): 12.0, ("ESPECIES", "guanay", "velocidad_buceo"): 4.0}
            (análisis de sensibilidad, fase 6).
        inicio_habitable: si True, los cardúmenes aparecen donde las reglas los
            dejarían (ver profundidad_habitable) y no a profundidad_inicial. Lo usa
            el visor; los experimentos de las fases 2-6 empiezan a profundidad_inicial.
        aprendizaje: si False, las aves salen de la isla con rumbo al azar, sin la
            regla de salida de su especie (para comparar).
        """
        self.generador = np.random.default_rng(semilla)
        # El fondo está en VOLUMEN (lo usa el ambiente); el LHS-PRCC lo cambia con
        # la clave ("VOLUMEN", "profundidad_fondo")
        cambios = dict(cambios or {})
        fondo = cambios.pop(("VOLUMEN", "profundidad_fondo"), None)
        self.ambiente = Ambiente(escenario, self.generador, intensidad=intensidad, profundidad_fondo=fondo)
        p, a, h, q, especies = parametros_con_cambios(cambios)
        self.a = a
        self.p = p
        self.dt = p["paso_tiempo"]
        numero_cardumenes = p["numero_cardumenes"] if numero_cardumenes is None else numero_cardumenes
        profundidad = profundidad_habitable(self.ambiente, p, a) if inicio_habitable else p["profundidad_inicial"]
        self.cardumenes = []
        for _ in range(numero_cardumenes):
            # Lejos de la isla y de las paredes [supuesto]
            centro = (self.generador.uniform(150.0, 550.0), self.generador.uniform(50.0, 550.0),
                      -profundidad)
            self.cardumenes.append(Cardumen(self.ambiente, self.generador, numero=agentes_por_cardumen,
                                            centro=centro, contagio=contagio, p=p, a=a, h=h))
        self.aves = Aves(self.ambiente, self.generador, numero_aves, realce=realce, memoria=memoria,
                         q=q, especies=especies, aprendizaje=aprendizaje)
        self.tiempo = 0.0
        self.peces_iniciales = sum(c.total_peces() for c in self.cardumenes)
        # Momento en que puede entrar el siguiente cardumen que salió (None: aún no hay refugio)
        self.proximo_regreso = None

    def saltar(self, segundos):
        """
        Adelanta el reloj del día sin simular ese tiempo (visor). Solo cambia lo
        que depende del tiempo y no de las decisiones de los agentes: la hora, el
        plancton y las memorias que ya habrían vencido. Las posiciones, la energía
        y las capturas quedan igual; después del salto, los agentes reaccionan a
        la nueva hora con sus reglas de siempre.
        """
        # Salida y regreso durante el salto: cuentan las horas de luz sin refugio y,
        # si hay agua apta, los que estaban afuera ya habrían vuelto
        luz = self.ambiente.segundos_de_luz(segundos)
        for cardumen in self.cardumenes:
            cardumen.sumar_sin_refugio(luz)
        if self.ambiente.hay_refugio(self.a["temperatura_maxima"]):
            for cardumen in self.cardumenes:
                if cardumen.afuera:
                    cardumen.regresar(self.lugar_de_regreso(dentro=True))
            self.proximo_regreso = None
        self.ambiente.saltar(segundos)
        for cardumen in self.cardumenes:
            cardumen.alerta[:] = 0                       # la memoria de huida dura 10 pasos
        aves = self.aves
        aves.recuerdo = np.maximum(aves.recuerdo - segundos, 0.0)
        aves.descanso = np.maximum(aves.descanso - segundos, 0.0)
        # Los rumbos de la balsa envejecen lo mismo que el salto
        aves.balsa = [(t - segundos, angulo) for t, angulo in aves.balsa]

    def segundos_hasta_la_salida(self, margen=10.0):
        """
        Cuántos segundos de reloj hay que saltar para que a la anchoveta más
        cercana a irse le falten `margen` segundos de luz sin refugio para
        emigrar (botón del visor para ver la salida). None si nadie puede irse:
        queda agua apta o la caja está vacía. La búsqueda es por bisección
        sobre las horas de luz del salto, que crecen con su duración.
        """
        tmax = self.a["temperatura_maxima"]
        con_peces = [c for c in self.cardumenes if c.numero > 0]
        if not con_peces or self.ambiente.hay_refugio(tmax, espesor=0.0):
            return None
        acumulado = max(float(c.sin_refugio.max()) for c in con_peces)
        falta = self.a["tolerancia_sin_refugio"] - acumulado - margen
        if falta <= 0.0:
            return 0.0
        corto, largo = 0.0, falta * 2.0 + 24.0 * 3600.0 / P.CICLO_DIA["factor_tiempo"]
        for _ in range(60):
            medio = 0.5 * (corto + largo)
            if self.ambiente.segundos_de_luz(medio) < falta:
                corto = medio
            else:
                largo = medio
        return largo

    def lugar_de_regreso(self, dentro=False):
        """
        Punto por donde entra un cardumen que vuelve: el borde de la costa (x = 0)
        a lo largo de la caja y a la profundidad donde lo dejarían sus reglas. En
        los saltos en el tiempo (dentro=True) aparece ya dentro, en la zona donde
        estaría tras nadar ese rato.
        """
        amb = self.ambiente
        x = self.generador.uniform(150.0, 550.0) if dentro else 8.0
        y = self.generador.uniform(100.0, amb.ancho_y - 100.0)
        return (x, y, -profundidad_habitable(amb, self.p, self.a))

    def regreso(self):
        """
        Regla de regreso: mientras en la columna haya agua apta, los cardúmenes que
        salieron entran desde la costa, uno cada intervalo_regreso segundos.
        """
        if not any(c.afuera for c in self.cardumenes):
            self.proximo_regreso = None
            return
        if not self.ambiente.hay_refugio(self.a["temperatura_maxima"]):
            self.proximo_regreso = None
            return
        if self.proximo_regreso is None:
            self.proximo_regreso = self.tiempo
        if self.tiempo >= self.proximo_regreso:
            for cardumen in self.cardumenes:
                if cardumen.afuera:
                    cardumen.regresar(self.lugar_de_regreso())
                    break
            self.proximo_regreso = self.tiempo + self.a["intervalo_regreso"]

    def paso(self):
        """Avanza un paso de tiempo."""
        amenazas = self.aves.amenazas()
        for cardumen in self.cardumenes:
            cardumen.paso(amenazas)
        capturas = self.aves.paso(self.cardumenes, self.dt, self.tiempo)
        # Se aplican de mayor a menor índice para que eliminar no corra los demás
        for k, indice in sorted(capturas, key=lambda c: (c[0], -c[1])):
            self.cardumenes[k].capturar_pez(indice)
        self.regreso()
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
        """Anchovetas que quedan en todos los cardúmenes (dentro de la caja)."""
        return sum(c.total_peces() for c in self.cardumenes)

    def peces_afuera(self):
        """Anchovetas que salieron de la caja y no han vuelto."""
        return sum(c.peces_afuera() for c in self.cardumenes)

    def profundidad_media(self):
        """Profundidad media de todas las anchovetas-agente (NaN si no queda ninguna en la caja)."""
        posiciones = np.concatenate([c.posiciones for c in self.cardumenes])
        if len(posiciones) == 0:
            return float("nan")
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
