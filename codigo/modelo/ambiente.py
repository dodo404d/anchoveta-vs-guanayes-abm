"""
Ambiente 3D del modelo: volumen de aire y agua, límites, isla, perfiles por
escenario (oxiclina y temperatura), ciclo día-noche y campo de plancton.

El ambiente no es un agente: no decide nada. Solo responde consultas de los
agentes (¿esto es agua?, ¿qué temperatura hay aquí?, ¿cuánto plancton hay?) y
se actualiza en cada paso (el plancton se consume y se recupera).

Convención de ejes: x y y horizontales, z hacia arriba. z = 0 es la superficie
del mar, z < 0 es agua y z > 0 es aire.
"""

import csv
import numpy as np

import parametros as P


def leer_perfiles(ruta=P.RUTA_PERFILES):
    """Lee el CSV de perfiles: devuelve un diccionario columna -> arreglo."""
    columnas = {}
    with open(ruta, encoding="utf-8") as archivo:
        lector = csv.DictReader(archivo)
        for fila in lector:
            for clave, valor in fila.items():
                columnas.setdefault(clave, []).append(float(valor))
    return {clave: np.array(valores) for clave, valores in columnas.items()}


class Ambiente:
    """Estado del ambiente para un escenario de El Niño."""

    def __init__(self, escenario="normal", generador=None, profundidad_oxiclina=None, intensidad=None,
                 profundidad_fondo=None):
        """
        escenario: 'normal', 'nino_moderado' o 'nino_fuerte'.
        profundidad_oxiclina: si se da, reemplaza la del escenario.
        intensidad: si se da (0 = normal, 1 = El Niño fuerte), la oxiclina y la
            temperatura se interpolan entre los dos escenarios (barrido de la
            fase 5). El escenario moderado actual es intensidad 0.5 [derivado].
        profundidad_fondo: si se da, reemplaza la de parametros.py (LHS-PRCC).
        """
        if escenario not in P.ESCENARIOS:
            raise ValueError("Escenario desconocido: " + escenario)
        self.escenario = escenario
        self.intensidad = intensidad
        self.generador = generador if generador is not None else np.random.default_rng()
        datos = P.ESCENARIOS[escenario]
        if intensidad is not None:
            normal = P.ESCENARIOS["normal"]["profundidad_oxiclina"]
            fuerte = P.ESCENARIOS["nino_fuerte"]["profundidad_oxiclina"]
            profundidad_oxiclina = normal + intensidad * (fuerte - normal)
        if profundidad_oxiclina is None:
            profundidad_oxiclina = datos["profundidad_oxiclina"]
        self.profundidad_oxiclina = float(profundidad_oxiclina)

        v = P.VOLUMEN
        self.largo_x = v["largo_x"]
        self.ancho_y = v["ancho_y"]
        self.profundidad_fondo = float(v["profundidad_fondo"] if profundidad_fondo is None else profundidad_fondo)
        self.altura_aire = v["altura_aire"]
        self.isla = np.array([P.ISLA["x"], P.ISLA["y"], 0.0])

        perfiles = leer_perfiles()
        self._perfiles = perfiles
        self.perfil_profundidad = perfiles["profundidad_m"]
        self.perfil_temperatura = perfiles[datos["columna_temperatura"]]
        if intensidad is not None:
            normal = perfiles[P.ESCENARIOS["normal"]["columna_temperatura"]]
            fuerte = perfiles[P.ESCENARIOS["nino_fuerte"]["columna_temperatura"]]
            self.perfil_temperatura = (1.0 - intensidad) * normal + intensidad * fuerte

        self.tiempo = 0.0
        # Segundos que el reloj del día se adelantó con saltar() sin simularlos
        self.desfase = 0.0
        self._crear_plancton()

    def cambiar_intensidad(self, intensidad):
        """
        Cambia la intensidad de El Niño (0 = normal, 1 = fuerte) sin reiniciar:
        mueve la oxiclina, interpola la temperatura y recorta el plancton al
        nuevo hábitat (las celdas que quedan sobre la oxiclina vuelven a crecer
        con la recuperación normal). Lo usa el visor para mostrar la respuesta en
        vivo; los experimentos usan escenarios fijos y no llaman a este método.
        """
        intensidad = float(intensidad)
        normal, fuerte = P.ESCENARIOS["normal"], P.ESCENARIOS["nino_fuerte"]
        self.intensidad = intensidad
        self.profundidad_oxiclina = float(normal["profundidad_oxiclina"] + intensidad *
                                          (fuerte["profundidad_oxiclina"] - normal["profundidad_oxiclina"]))
        perfiles = self._perfiles
        self.perfil_temperatura = ((1.0 - intensidad) * perfiles[normal["columna_temperatura"]]
                                   + intensidad * perfiles[fuerte["columna_temperatura"]])
        habitable = self._z_celdas > -self.profundidad_oxiclina
        self.capacidad_plancton = self._capacidad_sin_oxiclina * habitable[None, None, :]
        self.plancton = np.minimum(self.plancton, self.capacidad_plancton)

    # ------------------------------------------------------------------
    # Consultas sobre el espacio
    # ------------------------------------------------------------------
    def es_agua(self, posiciones):
        """True donde la posición está en el agua (debajo de la superficie, sobre el fondo)."""
        z = np.atleast_2d(posiciones)[:, 2]
        return (z < 0.0) & (z > -self.profundidad_fondo)

    def es_aire(self, posiciones):
        """True donde la posición está en el aire, dentro del volumen."""
        z = np.atleast_2d(posiciones)[:, 2]
        return (z >= 0.0) & (z <= self.altura_aire)

    def temperatura(self, z):
        """Temperatura [°C] a la altura z (negativa en el agua); en el aire devuelve NaN."""
        z = np.asarray(z, dtype=float)
        profundidad = -z
        resultado = np.interp(profundidad, self.perfil_profundidad, self.perfil_temperatura)
        return np.where(z <= 0.0, resultado, np.nan)

    def profundidad_isoterma(self, temperatura):
        """
        Primera profundidad [m] a la que el agua baja de la temperatura dada, o
        None si toda la columna está más fría (no hay agua demasiado caliente).
        """
        perfil_z = self.perfil_profundidad
        perfil_t = self.perfil_temperatura
        if perfil_t[0] <= temperatura:
            return None
        for i in range(1, len(perfil_z)):
            if perfil_t[i] <= temperatura:
                fraccion = (perfil_t[i - 1] - temperatura) / (perfil_t[i - 1] - perfil_t[i])
                return float(perfil_z[i - 1] + fraccion * (perfil_z[i] - perfil_z[i - 1]))
        return None

    def piso(self):
        """
        Profundidad [m] bajo la cual la anchoveta no puede bajar: la oxiclina o,
        si está más honda que el fondo (El Niño), el fondo.
        """
        return min(self.profundidad_oxiclina, self.profundidad_fondo)

    def hay_zona_sin_oxigeno(self):
        """True si la oxiclina queda sobre el fondo, es decir, si en la caja hay agua sin oxígeno."""
        return self.profundidad_oxiclina < self.profundidad_fondo

    def hay_refugio(self, temperatura_maxima, espesor=None):
        """
        True si en la columna queda una capa de agua no más cálida que
        temperatura_maxima de al menos `espesor` metros (por defecto la franja
        del borde) sobre el piso. Lo usan los cardúmenes que salieron para
        decidir si vuelven.
        """
        espesor = P.ESPESOR_BORDE_OXICLINA if espesor is None else espesor
        isoterma = self.profundidad_isoterma(temperatura_maxima)
        return isoterma is None or isoterma < self.piso() - espesor

    def segundos_de_luz(self, segundos):
        """
        Segundos de día dentro de los próximos `segundos` del reloj (para los
        saltos en el tiempo). Exacto: suma lo que el intervalo se cruza con cada
        tramo de luz (amanecer a atardecer) de los días que abarca.
        """
        c = P.CICLO_DIA
        inicio = self.hora_del_dia()
        fin = inicio + segundos * c["factor_tiempo"] / 3600.0
        horas_de_luz = 0.0
        for dia in range(-1, int(fin // 24.0) + 2):
            amanecer = c["hora_amanecer"] + 24.0 * dia
            atardecer = amanecer + c["horas_de_luz"]
            horas_de_luz += max(0.0, min(fin, atardecer) - max(inicio, amanecer))
        return horas_de_luz * 3600.0 / c["factor_tiempo"]

    def distancia_sobre_oxiclina(self, z):
        """Metros entre el punto y la oxiclina (positivo si está por encima, en agua habitable)."""
        return np.asarray(z, dtype=float) + self.profundidad_oxiclina

    def esta_sobre_oxiclina(self, z):
        """True si la profundidad está en el agua oxigenada (entre la superficie y la oxiclina)."""
        z = np.asarray(z, dtype=float)
        return (z < 0.0) & (z > -self.profundidad_oxiclina)

    def empuje_oxiclina(self, z):
        """
        Intensidad (0 a 1) con la que un pez cerca de la oxiclina debe subir.
        Es 0 lejos de la oxiclina y crece linealmente dentro de la franja de
        ESPESOR_BORDE_OXICLINA metros; vale 1 en la oxiclina o debajo.
        """
        distancia = self.distancia_sobre_oxiclina(z)
        empuje = 1.0 - distancia / P.ESPESOR_BORDE_OXICLINA
        return np.minimum(np.maximum(empuje, 0.0), 1.0)   # = np.clip(empuje, 0, 1)

    def limitar_peces(self, posiciones, direcciones):
        """
        Mantiene a los peces dentro del agua: rebota en los bordes laterales,
        en la superficie y en el fondo invirtiendo la componente de la dirección.
        Devuelve (posiciones, direcciones) corregidas.
        """
        posiciones = posiciones.copy()
        direcciones = direcciones.copy()
        limites = [(0, 0.0, self.largo_x), (1, 0.0, self.ancho_y),
                   (2, -self.profundidad_fondo, -0.5)]
        for eje, minimo, maximo in limites:
            debajo = posiciones[:, eje] < minimo
            posiciones[debajo, eje] = 2 * minimo - posiciones[debajo, eje]
            direcciones[debajo, eje] = np.abs(direcciones[debajo, eje])
            encima = posiciones[:, eje] > maximo
            posiciones[encima, eje] = 2 * maximo - posiciones[encima, eje]
            direcciones[encima, eje] = -np.abs(direcciones[encima, eje])
        return posiciones, direcciones

    def limitar_aves(self, posiciones, direcciones):
        """
        Mantiene a las aves dentro del volumen de aire y rebota en los bordes.
        Las aves que bucean se gestionan en su propio autómata (fase 4).
        """
        posiciones = posiciones.copy()
        direcciones = direcciones.copy()
        limites = [(0, 0.0, self.largo_x), (1, 0.0, self.ancho_y), (2, 0.0, self.altura_aire)]
        for eje, minimo, maximo in limites:
            debajo = posiciones[:, eje] < minimo
            posiciones[debajo, eje] = 2 * minimo - posiciones[debajo, eje]
            direcciones[debajo, eje] = np.abs(direcciones[debajo, eje])
            encima = posiciones[:, eje] > maximo
            posiciones[encima, eje] = 2 * maximo - posiciones[encima, eje]
            direcciones[encima, eje] = -np.abs(direcciones[encima, eje])
        return posiciones, direcciones

    def distancia_a_isla(self, posiciones):
        """Distancia horizontal de cada posición a la isla [m]."""
        diferencia = np.atleast_2d(posiciones)[:, :2] - self.isla[:2]
        return np.linalg.norm(diferencia, axis=1)

    # ------------------------------------------------------------------
    # Ciclo día-noche
    # ------------------------------------------------------------------
    def hora_del_dia(self):
        """Hora local [0, 24) según el tiempo simulado y el factor de tiempo."""
        c = P.CICLO_DIA
        horas = c["hora_inicial"] + (self.tiempo + self.desfase) * c["factor_tiempo"] / 3600.0
        return horas % 24.0

    def es_de_dia(self):
        """True entre el amanecer y el atardecer."""
        c = P.CICLO_DIA
        hora = self.hora_del_dia()
        return c["hora_amanecer"] <= hora < c["hora_amanecer"] + c["horas_de_luz"]

    # ------------------------------------------------------------------
    # Plancton
    # ------------------------------------------------------------------
    def _crear_plancton(self):
        """Crea la rejilla 3D de plancton con parches al azar sobre la oxiclina."""
        q = P.PLANCTON
        self.celda_h = q["celda_horizontal"]
        self.celda_v = q["celda_vertical"]
        self.nx = int(np.ceil(self.largo_x / self.celda_h))
        self.ny = int(np.ceil(self.ancho_y / self.celda_h))
        self.nz = int(np.ceil(self.profundidad_fondo / self.celda_v))
        # Centros de las celdas
        xs = (np.arange(self.nx) + 0.5) * self.celda_h
        ys = (np.arange(self.ny) + 0.5) * self.celda_h
        zs = -(np.arange(self.nz) + 0.5) * self.celda_v
        X, Y, Z = np.meshgrid(xs, ys, zs, indexing="ij")

        horizontal = np.zeros((self.nx, self.ny, self.nz))
        self.centros_parches = []
        for _ in range(q["numero_parches"]):
            # Los parches no se colocan pegados a la isla
            cx = self.generador.uniform(0.25 * self.largo_x, self.largo_x)
            cy = self.generador.uniform(0.0, self.ancho_y)
            self.centros_parches.append((cx, cy))
            distancia2 = (X - cx) ** 2 + (Y - cy) ** 2
            horizontal = np.maximum(horizontal, np.exp(-distancia2 / (2 * q["radio_parche"] ** 2)))
        vertical = np.exp(Z / q["profundidad_caracteristica"])  # Z < 0: decae hacia abajo
        habitable = Z > -self.profundidad_oxiclina               # no hay plancton bajo la oxiclina
        # Capacidad sin el corte de la oxiclina (se guarda para cambiar_intensidad)
        self._capacidad_sin_oxiclina = (q["fondo"] + (q["capacidad"] - q["fondo"]) * horizontal) * vertical
        self._z_celdas = zs
        self.capacidad_plancton = self._capacidad_sin_oxiclina * habitable
        self.plancton = self.capacidad_plancton.copy()

    def _indices_celda(self, posiciones):
        """Índices (i, j, k) de la celda de plancton de cada posición (recortados a la rejilla)."""
        posiciones = np.atleast_2d(posiciones)
        i = np.minimum(np.maximum((posiciones[:, 0] / self.celda_h).astype(int), 0), self.nx - 1)
        j = np.minimum(np.maximum((posiciones[:, 1] / self.celda_h).astype(int), 0), self.ny - 1)
        k = np.minimum(np.maximum((-posiciones[:, 2] / self.celda_v).astype(int), 0), self.nz - 1)
        return i, j, k

    def concentracion_plancton(self, posiciones):
        """Concentración de plancton en la celda de cada posición."""
        i, j, k = self._indices_celda(posiciones)
        return self.plancton[i, j, k]

    def gradiente_plancton(self, posiciones):
        """
        Gradiente de plancton (diferencias centradas entre celdas vecinas) en la
        celda de cada posición. Devuelve un arreglo (n, 3) en unidades por metro.
        """
        i, j, k = self._indices_celda(posiciones)
        gradiente = np.zeros((len(i), 3))
        ip = np.minimum(i + 1, self.nx - 1)
        im = np.maximum(i - 1, 0)
        jp = np.minimum(j + 1, self.ny - 1)
        jm = np.maximum(j - 1, 0)
        kp = np.minimum(k + 1, self.nz - 1)   # k crece hacia abajo
        km = np.maximum(k - 1, 0)
        gradiente[:, 0] = (self.plancton[ip, j, k] - self.plancton[im, j, k]) / (2 * self.celda_h)
        gradiente[:, 1] = (self.plancton[i, jp, k] - self.plancton[i, jm, k]) / (2 * self.celda_h)
        # z apunta hacia arriba: subir es ir a k - 1
        gradiente[:, 2] = (self.plancton[i, j, km] - self.plancton[i, j, kp]) / (2 * self.celda_v)
        return gradiente

    def consumir_plancton(self, posiciones, cantidad_por_pez):
        """Cada pez consume plancton de su celda; devuelve lo que realmente comió cada uno."""
        i, j, k = self._indices_celda(posiciones)
        comido = np.zeros(len(i))
        for pez in range(len(i)):
            disponible = self.plancton[i[pez], j[pez], k[pez]]
            bocado = min(cantidad_por_pez, disponible)
            self.plancton[i[pez], j[pez], k[pez]] -= bocado
            comido[pez] = bocado
        return comido

    # ------------------------------------------------------------------
    # Avance en el tiempo
    # ------------------------------------------------------------------
    def saltar(self, segundos):
        """
        Adelanta el reloj del día sin simular ese tiempo (lo usa el visor para
        ver otra hora del día). El plancton se recupera lo que se recuperaría en
        ese tiempo: la solución exacta de dP/dt = r (K - P),
        P = K - (K - P) exp(-r t).
        """
        self.desfase += segundos
        r = P.PLANCTON["tasa_recuperacion"]
        self.plancton = self.capacidad_plancton - (self.capacidad_plancton - self.plancton) * np.exp(-r * segundos)

    def actualizar(self, dt):
        """
        Avanza el reloj y recupera el plancton hacia su capacidad con una
        relajación lineal dP/dt = r (K - P). A diferencia del crecimiento
        logístico, una celda vaciada por completo también se recupera.
        """
        self.tiempo += dt
        r = P.PLANCTON["tasa_recuperacion"]
        self.plancton = self.plancton + dt * r * (self.capacidad_plancton - self.plancton)
