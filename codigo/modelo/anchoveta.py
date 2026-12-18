"""
Anchoveta social: modelo de zonas de Couzin et al. (2002) en 3D.

Reglas de cada anchoveta (Couzin et al. 2002, p. 2-3):
1. Repulsión (prioridad): si hay vecinas a menos de rr, se aleja de ellas y no
   atiende a nada más (ec. 1).
2. Si no, se orienta con las vecinas de la zona de orientación (rr a ro, ec. 2) y
   se acerca a las de la zona de atracción (ro a ra, ec. 3). Si hay vecinas en
   las dos zonas, promedia ambas direcciones. No ve lo que queda detrás (volumen
   ciego).
3. Se le suma ruido y gira como máximo theta*tau por paso, a velocidad constante.

Cada pez percibe solo dentro de un radio y de un campo de visión. Su memoria es
su rumbo y, desde la fase 3, la última posición de una amenaza durante unos pocos
pasos; desde el 15/12/2026, además, un contador del tiempo sin refugio. Ninguna regla menciona el cardumen, el remolino ni la evasión colectiva.

Estados de la anchoveta (fase 3), elegidos en cada paso por prioridad:
  HUIR         recuerda una amenaza (la vio o se la contagió una vecina)
  EMIGRAR      pasó un día de luz sin refugio: agua sobre su máximo y pegada
               al piso (revisión del 15/12/2026); nada hacia la costa y sale
  PROFUNDIZAR  de día, el agua donde está se acerca a su temperatura máxima
               (desde anticipacion_temperatura grados antes)
  COMER        hay plancton suficiente en su celda
  NADAR        ninguna de las anteriores: cardumen y búsqueda de plancton

Hay dos niveles:
- Las funciones trabajan en unidades de Couzin (rr = 1) y admiten lotes: un
  arreglo (..., N, 3) calcula varias réplicas independientes a la vez.
- La clase Cardumen trabaja en metros dentro del ambiente (superficie, fondo,
  paredes y oxiclina). Las anchovetas que emigran salen por el borde de la
  isla (x = 0, el lado de la costa) y quedan guardadas en el cardumen
  (afuera) hasta que vuelven a entrar.

El cálculo va vectorizado porque un bucle por pez es 30-80 veces más lento
(prueba 01). La misma regla escrita con bucles está en verificar_cardumen.py,
que comprueba que las dos versiones dan el mismo resultado.
"""

import numpy as np
from scipy.spatial import cKDTree

import parametros as P

ARRIBA = np.array([0.0, 0.0, 1.0])


def normalizar(vectores):
    """Lleva cada vector (último eje) a longitud 1; los vectores nulos quedan en cero."""
    # Igual a np.linalg.norm(vectores, axis=-1, keepdims=True), sin su costo fijo por llamada
    normas = np.sqrt(np.add.reduce(vectores * vectores, axis=-1, keepdims=True))
    return np.where(normas > 1e-12, vectores / np.maximum(normas, 1e-12), 0.0)


def condicion_inicial(numero, radio, generador, replicas=None):
    """
    Posiciones al azar dentro de una esfera y rumbos al azar (unidades de Couzin).
    Con replicas devuelve arreglos (replicas, numero, 3); sin él, (numero, 3).
    """
    forma = (numero, 3) if replicas is None else (replicas, numero, 3)
    # Punto uniforme en la esfera: dirección al azar y radio proporcional a u^(1/3)
    rumbo_radial = normalizar(generador.normal(size=forma))
    distancia = radio * generador.random(forma[:-1] + (1,)) ** (1.0 / 3.0)
    posiciones = rumbo_radial * distancia
    direcciones = normalizar(generador.normal(size=forma))
    return posiciones, direcciones


def direccion_deseada(posiciones, direcciones, rr, ro, ra, coseno_ciego):
    """
    Dirección que quiere tomar cada pez según las reglas de zonas.

    posiciones, direcciones: (..., N, 3). rr, ro, ra: radios de las zonas.
    coseno_ciego: coseno de la mitad del campo de percepción.
    """
    numero = posiciones.shape[-2]
    # Se centra el grupo para no perder precisión al restar números grandes
    x = posiciones - posiciones.mean(axis=-2, keepdims=True)
    v = direcciones

    # d2[i, j]: distancia al cuadrado entre i y j, con |xi|² + |xj|² - 2 xi·xj
    cuadrados = np.sum(x * x, axis=-1)
    d2 = cuadrados[..., :, None] + cuadrados[..., None, :] - 2.0 * (x @ np.swapaxes(x, -1, -2))
    d2 = np.maximum(d2, 1e-12)
    yo = np.arange(numero)
    d2[..., yo, yo] = np.inf          # nadie es vecino de sí mismo
    inverso = 1.0 / np.sqrt(d2)       # 1/distancia (0 en la diagonal)

    # coseno[i, j]: ángulo entre el rumbo de i y la línea que va de i a j
    coseno = v @ np.swapaxes(x, -1, -2) - np.sum(v * x, axis=-1)[..., :, None]
    visible = coseno * inverso >= coseno_ciego

    # Una máscara por zona: fila i, columna j = "i atiende a j en esta zona"
    en_repulsion = d2 < rr ** 2
    cerca_o = d2 < ro ** 2
    en_orientacion = ~en_repulsion & cerca_o & visible
    en_atraccion = ~en_repulsion & ~cerca_o & (d2 < ra ** 2) & visible

    def suma_unitarios(mascara):
        """Para cada i, suma de los vectores unitarios hacia sus vecinas de la máscara."""
        pesos = mascara * inverso
        return pesos @ x - x * pesos.sum(axis=-1)[..., None]

    repulsion = -suma_unitarios(en_repulsion)                        # ec. 1
    # ec. 2: el propio rumbo entra en la suma, como en el prototipo de la prueba 02
    orientacion = normalizar(v + en_orientacion.astype(float) @ v)
    atraccion = normalizar(suma_unitarios(en_atraccion))             # ec. 3

    hay_r = en_repulsion.any(axis=-1)[..., None]
    hay_o = en_orientacion.any(axis=-1)[..., None]
    hay_a = en_atraccion.any(axis=-1)[..., None]

    deseada = v
    deseada = np.where(hay_o & ~hay_a, orientacion, deseada)
    deseada = np.where(hay_a & ~hay_o, atraccion, deseada)
    deseada = np.where(hay_o & hay_a, normalizar(orientacion + atraccion), deseada)
    deseada = np.where(hay_r, normalizar(repulsion), deseada)        # prioridad
    # Si las fuerzas se cancelan, sigue con su rumbo
    nula = np.sum(deseada * deseada, axis=-1, keepdims=True) < 1e-20
    return np.where(nula, v, deseada)


def girar_hacia(actual, deseada, angulo_maximo):
    """Gira cada rumbo actual hacia el deseado sin pasar del ángulo máximo [rad]."""
    # np.minimum/np.maximum dan lo mismo que np.clip, con menos costo por llamada
    coseno = np.minimum(np.maximum(np.sum(actual * deseada, axis=-1, keepdims=True), -1.0), 1.0)
    # Componente de la dirección deseada perpendicular al rumbo actual
    perpendicular = normalizar(deseada - actual * coseno)
    # Si son opuestos no hay componente perpendicular: se elige un eje cualquiera
    eje = np.where(np.abs(actual[..., 2:3]) < 0.9, ARRIBA, np.array([1.0, 0.0, 0.0]))
    sin_eje = np.sum(perpendicular * perpendicular, axis=-1, keepdims=True) < 0.5
    perpendicular = np.where(sin_eje, normalizar(np.cross(actual, eje)), perpendicular)
    limitado = actual * np.cos(angulo_maximo) + perpendicular * np.sin(angulo_maximo)
    return normalizar(np.where(np.arccos(coseno) > angulo_maximo, limitado, deseada))


def nuevo_rumbo(direcciones, deseada, generador, sigma, angulo_maximo):
    """Agrega el ruido a la dirección deseada y aplica el límite de giro."""
    con_ruido = normalizar(deseada + sigma * generador.normal(size=deseada.shape))
    return girar_hacia(direcciones, con_ruido, angulo_maximo)


def limitar_inclinacion(direcciones, grados):
    """
    Limita el ángulo de cada rumbo con la horizontal a los grados dados: la
    componente vertical se recorta y la horizontal se reescala para que el
    rumbo siga siendo unitario. Con 90° no cambia nada.
    """
    if grados >= 90.0:
        return direcciones
    limite = np.sin(np.radians(grados))
    vertical = np.minimum(np.maximum(direcciones[:, 2:3], -limite), limite)
    horizontal = direcciones[:, :2]
    largo = np.linalg.norm(horizontal, axis=1, keepdims=True)
    # Un rumbo vertical puro no tiene dirección horizontal: se toma el eje x
    unitario = np.where(largo > 1e-9, horizontal / np.maximum(largo, 1e-9), np.array([1.0, 0.0]))
    nuevo_largo = np.sqrt(1.0 - vertical ** 2)
    return np.hstack([unitario * nuevo_largo, vertical])


def paso_libre(posiciones, direcciones, delta_ro, delta_ra, generador, p=P.CARDUMEN):
    """
    Un paso de tiempo en espacio abierto, sin ambiente (unidades de Couzin).
    Todos los peces deciden con el estado del paso anterior (actualización síncrona).
    """
    rr = p["radio_repulsion"]
    ro = rr + delta_ro
    ra = ro + delta_ra
    coseno_ciego = np.cos(np.radians(p["campo_percepcion"]) / 2.0)
    deseada = direccion_deseada(posiciones, direcciones, rr, ro, ra, coseno_ciego)
    angulo_maximo = np.radians(p["giro_maximo"]) * p["paso_tiempo"]
    direcciones = nuevo_rumbo(direcciones, deseada, generador, p["ruido"], angulo_maximo)
    posiciones = posiciones + p["velocidad"] * p["paso_tiempo"] * direcciones
    return posiciones, direcciones


NADAR, COMER, PROFUNDIZAR, HUIR, EMIGRAR = 0, 1, 2, 3, 4
NOMBRES_ESTADOS = ["NADAR", "COMER", "PROFUNDIZAR", "HUIR", "EMIGRAR"]
HACIA_LA_COSTA = np.array([-1.0, 0.0, 0.0])     # la costa queda detrás de la isla (x < 0)
# Arreglos con un valor por anchoveta-agente (se recortan y se amplían juntos)
ATRIBUTOS_AGENTE = ("posiciones", "direcciones", "alerta", "amenaza", "estados", "comido", "peces",
                    "sin_refugio", "emigrando")
ABAJO = -ARRIBA


class Cardumen:
    """Grupo de anchovetas-agente dentro del ambiente. Las posiciones van en metros."""

    def __init__(self, ambiente, generador, numero=None, delta_ro=5.0, delta_ra=10.0,
                 centro=None, contagio=True, p=P.CARDUMEN, a=P.ANCHOVETA, h=P.HUIDA):
        """
        ambiente: objeto Ambiente. numero: anchovetas-agente (por defecto, el de
        parametros). delta_ro, delta_ra: anchos de las zonas en unidades.
        centro: punto (x, y, z) en metros donde aparece el cardumen.
        contagio: si False, solo huye la anchoveta que ve la amenaza.
        """
        self.ambiente = ambiente
        self.generador = generador
        self.p = p
        self.a = a
        self.h = h
        self.contagio = contagio
        self.numero = p["numero"] if numero is None else numero
        self.delta_ro = delta_ro
        self.delta_ra = delta_ra
        self.unidad = p["metros_por_unidad"]
        if centro is None:
            centro = (ambiente.largo_x / 2.0, ambiente.ancho_y / 2.0, -p["profundidad_inicial"])
        # La esfera inicial crece con la raíz cúbica del número de peces
        radio = min(p["radio_inicial_100"] * (self.numero / 100.0) ** (1.0 / 3.0),
                    p["radio_repulsion"] + delta_ro + delta_ra)
        relativas, self.direcciones = condicion_inicial(self.numero, radio, generador)
        self.posiciones = np.asarray(centro, dtype=float) + relativas * self.unidad
        # Memoria de cada anchoveta: pasos de alarma restantes y amenaza recordada
        self.alerta = np.zeros(self.numero, dtype=int)
        self.amenaza = np.zeros((self.numero, 3))
        self.estados = np.full(self.numero, NADAR)
        self.comido = np.zeros(self.numero)
        # Superindividuos (decisión C3): anchovetas que quedan en cada agente
        self.peces = np.full(self.numero, p["peces_por_agente"], dtype=int)
        # Memoria de la salida: segundos de luz sin refugio y si ya decidió emigrar
        self.sin_refugio = np.zeros(self.numero)
        self.emigrando = np.zeros(self.numero, dtype=bool)
        # Superindividuos que salieron de la caja (anchovetas que lleva cada uno)
        self.afuera = []
        self._respetar_limites()

    def radios(self):
        """Radios de repulsión, orientación y atracción en unidades."""
        rr = self.p["radio_repulsion"]
        return rr, rr + self.delta_ro, rr + self.delta_ro + self.delta_ra

    def _respetar_limites(self):
        """
        Las que emigran y cruzan el borde de la costa salen de la caja; las demás
        rebotan en paredes, superficie, fondo y oxiclina.
        """
        salen = np.flatnonzero(self.emigrando & (self.posiciones[:, 0] < 0.0))
        if len(salen):
            self.afuera.extend(int(n) for n in self.peces[salen])
            self.eliminar(salen)
        self.posiciones, self.direcciones = self.ambiente.limitar_peces(
            self.posiciones, self.direcciones)
        techo_zmo = -self.ambiente.profundidad_oxiclina
        debajo = self.posiciones[:, 2] < techo_zmo
        self.posiciones[debajo, 2] = 2 * techo_zmo - self.posiciones[debajo, 2]
        self.direcciones[debajo, 2] = np.abs(self.direcciones[debajo, 2])

    # ------------------------------------------------------------------
    # Percepción y memoria de la amenaza
    # ------------------------------------------------------------------
    def percibir_amenazas(self, amenazas):
        """
        Cada anchoveta que tiene una amenaza a menos del radio de detección la
        recuerda durante memoria_pasos. amenazas: arreglo (k, 3) en metros.
        """
        if amenazas is None or len(amenazas) == 0:
            return
        radio = self.h["radio_deteccion"] * self.unidad
        amenazas = np.atleast_2d(amenazas)
        # distancia[j, i]: de la amenaza j a la anchoveta i
        diferencia = self.posiciones[None, :, :] - amenazas[:, None, :]
        distancia = np.sqrt(np.add.reduce(diferencia * diferencia, axis=2))
        la_ve = distancia < radio
        alguna = la_ve.any(axis=0)
        if not np.any(alguna):
            return
        # Si varias amenazas la ven, recuerda la última de la lista (como el bucle original)
        ultima = len(amenazas) - 1 - np.argmax(la_ve[::-1], axis=0)
        self.alerta[alguna] = self.h["memoria_pasos"]
        self.amenaza[alguna] = amenazas[ultima[alguna]]

    def contagiar(self):
        """
        Regla de la prueba 03 (decisión C4): una anchoveta tranquila que tiene entre
        sus vecinas más cercanas a una alarmada copia su recuerdo con un paso menos
        de memoria. Como en la prueba 03, la copia vale en el mismo paso, así que
        el aviso puede recorrer varias vecinas seguidas. Los peces se revisan en
        orden aleatorio (Segovia-Juárez et al. 2004) para que el resultado no
        dependa del número de cada pez.
        """
        if not self.contagio or not np.any(self.alerta > 1):
            return
        k = min(self.h["vecinas_contagio"], self.numero - 1)
        alcance = self.radios()[2] * self.unidad
        _, vecinas = cKDTree(self.posiciones).query(self.posiciones, k=k + 1,
                                                    distance_upper_bound=alcance)
        # Mismo bucle que la regla, sobre listas de Python (mucho más rápido que
        # leer elemento por elemento de un arreglo de numpy)
        alerta = self.alerta.tolist()
        origen = list(range(self.numero))     # de quién copió cada una su amenaza
        lista_vecinas = vecinas[:, 1:].tolist()
        for pez in self.generador.permutation(self.numero).tolist():
            if alerta[pez] > 0:
                continue
            for vecina in lista_vecinas[pez]:
                if vecina < self.numero and alerta[vecina] > 1:
                    alerta[pez] = alerta[vecina] - 1
                    origen[pez] = origen[vecina]
                    break
        self.alerta = np.array(alerta, dtype=self.alerta.dtype)
        self.amenaza = self.amenaza[origen]

    # ------------------------------------------------------------------
    # Autómata: elegir el estado de cada anchoveta
    # ------------------------------------------------------------------
    def umbral_calor(self):
        """Temperatura desde la que la anchoveta ya evita el agua: el máximo menos la anticipación."""
        return self.a["temperatura_maxima"] - self.a.get("anticipacion_temperatura", 0.0)

    def decidir_estados(self):
        """Estado de cada anchoveta según su memoria y lo que hay en su lugar."""
        de_dia = self.ambiente.es_de_dia()
        evita_calor = de_dia or self.a["evita_calor_de_noche"]
        temperatura = self.ambiente.temperatura(self.posiciones[:, 2])
        plancton = self.ambiente.concentracion_plancton(self.posiciones)
        # Las condiciones se revisan por prioridad: la primera que se cumple decide
        condiciones = [self.alerta > 0,
                       self.emigrando,
                       evita_calor & (temperatura > self.umbral_calor()),
                       plancton >= self.a["umbral_comer"]]
        self.estados = np.select(condiciones, [HUIR, EMIGRAR, PROFUNDIZAR, COMER],
                                 default=NADAR).astype(self.estados.dtype)
        return temperatura

    def contar_sin_refugio(self, temperatura, dt):
        """
        Memoria de la salida. De día, la anchoveta que está en agua más cálida que
        su máximo y pegada al piso (dentro de la franja del borde, sin poder
        bajar más) suma dt a su contador; la que está en agua apta lo vuelve a 0.
        De noche no evita el calor (decisión D3) y el contador se queda quieto.
        Al llegar a la tolerancia decide emigrar y ya no se arrepiente.
        """
        if not (self.ambiente.es_de_dia() or self.a["evita_calor_de_noche"]):
            return
        caliente = temperatura > self.a["temperatura_maxima"]
        en_el_piso = -self.posiciones[:, 2] >= self.ambiente.piso() - P.ESPESOR_BORDE_OXICLINA
        sin_refugio = caliente & en_el_piso
        self.sin_refugio[sin_refugio] += dt
        self.sin_refugio[~caliente] = 0.0
        self.emigrando |= self.sin_refugio >= self.a["tolerancia_sin_refugio"]

    def sumar_sin_refugio(self, segundos_de_luz):
        """
        Para los saltos en el tiempo (sin simular): si en la columna no queda agua
        apta, todas suman las horas de luz del salto (las reglas las habrían
        llevado al piso); si queda, vuelven a 0. Las que llegan a la tolerancia
        salen de inmediato. Devuelve cuántas anchovetas salieron.
        """
        if self.numero == 0 or segundos_de_luz <= 0.0:
            return 0
        if self.ambiente.hay_refugio(self.a["temperatura_maxima"], espesor=0.0):
            self.sin_refugio[:] = 0.0
            return 0
        self.sin_refugio += segundos_de_luz
        salen = np.flatnonzero(self.emigrando | (self.sin_refugio >= self.a["tolerancia_sin_refugio"]))
        if len(salen) == 0:
            return 0
        peces = int(self.peces[salen].sum())
        self.afuera.extend(int(n) for n in self.peces[salen])
        self.eliminar(salen)
        return peces

    def regresar(self, centro):
        """
        Los superindividuos que salieron vuelven a entrar juntos, como cardumen,
        alrededor de `centro` y con rumbo hacia mar adentro (+x). Devuelve cuántas
        anchovetas entraron.
        """
        n = len(self.afuera)
        if n == 0:
            return 0
        radio = min(self.p["radio_inicial_100"] * (n / 100.0) ** (1.0 / 3.0), self.radios()[2])
        relativas, _ = condicion_inicial(n, radio, self.generador)
        nuevos = {
            "posiciones": np.asarray(centro, dtype=float) + relativas * self.unidad,
            "direcciones": np.tile([1.0, 0.0, 0.0], (n, 1)),
            "alerta": np.zeros(n, dtype=self.alerta.dtype),
            "amenaza": np.zeros((n, 3)),
            "estados": np.full(n, NADAR, dtype=self.estados.dtype),
            "comido": np.zeros(n),
            "peces": np.array(self.afuera, dtype=self.peces.dtype),
            "sin_refugio": np.zeros(n),
            "emigrando": np.zeros(n, dtype=bool),
        }
        for nombre in ATRIBUTOS_AGENTE:
            setattr(self, nombre, np.concatenate([getattr(self, nombre), nuevos[nombre]]))
        self.numero += n
        peces = int(nuevos["peces"].sum())
        self.afuera = []
        self._respetar_limites()
        return peces

    # ------------------------------------------------------------------
    # Un paso de tiempo
    # ------------------------------------------------------------------
    def paso(self, amenazas=None):
        """
        Avanza un paso: percibe, decide su estado y se mueve.
        amenazas: posiciones (k, 3) en metros de los depredadores presentes.
        """
        if self.numero == 0:
            return
        self.percibir_amenazas(amenazas)
        self.contagiar()
        temperatura = self.decidir_estados()
        self.contar_sin_refugio(temperatura, self.p["paso_tiempo"])
        huye = self.estados == HUIR
        emigra = self.estados == EMIGRAR
        profundiza = self.estados == PROFUNDIZAR
        nada = self.estados == NADAR

        # Reglas sociales de Couzin (fase 2), para todas
        rr, ro, ra = self.radios()
        coseno_ciego = np.cos(np.radians(self.p["campo_percepcion"]) / 2.0)
        deseada = direccion_deseada(self.posiciones / self.unidad, self.direcciones,
                                    rr, ro, ra, coseno_ciego)

        # NADAR: además busca plancton siguiendo su gradiente
        if np.any(nada):
            gradiente = normalizar(self.ambiente.gradiente_plancton(self.posiciones[nada]))
            deseada[nada] = normalizar(deseada[nada] + self.a["peso_plancton"] * gradiente)

        # PROFUNDIZAR: baja con más fuerza cuanto más cálida está el agua
        if np.any(profundiza):
            # El peso crece de 0 (en el umbral) a 1 (margen_temperatura sobre el máximo)
            exceso = (temperatura[profundiza] - self.umbral_calor()) / (
                self.a.get("anticipacion_temperatura", 0.0) + self.a["margen_temperatura"])
            peso = np.clip(exceso, 0.0, 1.0)[:, None]
            deseada[profundiza] = normalizar((1.0 - peso) * deseada[profundiza] + peso * ABAJO)

        # EMIGRAR: nada hacia la costa sin dejar de seguir a su cardumen
        if np.any(emigra):
            w = self.a["peso_emigrar"]
            deseada[emigra] = normalizar((1.0 - w) * deseada[emigra] + w * HACIA_LA_COSTA)

        # HUIR: se aleja de la amenaza recordada, ignora al cardumen
        if np.any(huye):
            escape = normalizar(self.posiciones[huye] - self.amenaza[huye])
            deseada[huye] = np.where(np.linalg.norm(escape, axis=1, keepdims=True) > 0,
                                     escape, deseada[huye])

        # Oxiclina: cerca de ella, subir pesa más cuanto más cerca (1 = solo subir)
        empuje = self.ambiente.empuje_oxiclina(self.posiciones[:, 2])[:, None]
        deseada = normalizar((1.0 - empuje) * deseada + empuje * ARRIBA)

        giro = np.full((self.numero, 1), np.radians(self.p["giro_maximo"]) * self.p["paso_tiempo"])
        giro[huye] *= self.h["factor_giro"]
        self.direcciones = nuevo_rumbo(self.direcciones, deseada, self.generador,
                                       self.p["ruido"], giro)
        # Los peces nadan casi en horizontal: el rumbo no se inclina más de
        # inclinacion_maxima (también al bajar o al huir, que lo hacen más despacio)
        self.direcciones = limitar_inclinacion(self.direcciones, self.p.get("inclinacion_maxima", 90.0))
        velocidad = np.full((self.numero, 1), self.p["velocidad"] * self.unidad)
        velocidad[huye] *= self.h["factor_velocidad"]
        self.posiciones = self.posiciones + velocidad * self.p["paso_tiempo"] * self.direcciones
        self._respetar_limites()

        # COMER: las que están sobre plancton suficiente se lo comen
        self.comido = np.zeros(self.numero)
        come = self.estados == COMER
        if np.any(come):
            self.comido[come] = self.ambiente.consumir_plancton(
                self.posiciones[come], self.a["consumo_por_paso"])

        # La memoria de la amenaza se borra con el tiempo
        self.alerta[self.alerta > 0] -= 1

    def eliminar(self, indices):
        """Quita del cardumen a las anchovetas capturadas."""
        quedan = np.ones(self.numero, dtype=bool)
        quedan[np.atleast_1d(indices)] = False
        for nombre in ATRIBUTOS_AGENTE:
            setattr(self, nombre, getattr(self, nombre)[quedan])
        self.numero = int(quedan.sum())

    def capturar_pez(self, indice):
        """
        Un ave atrapa una anchoveta del superindividuo indicado. Si el agente se
        queda sin peces, sale del modelo.
        """
        self.peces[indice] -= 1
        if self.peces[indice] <= 0:
            self.eliminar(indice)

    def total_peces(self):
        """Anchovetas que quedan en el cardumen (dentro de la caja)."""
        return int(self.peces.sum())

    def peces_afuera(self):
        """Anchovetas del cardumen que salieron de la caja y no han vuelto."""
        return int(sum(self.afuera))

    def fraccion_estados(self):
        """Fracción de anchovetas en cada estado (diccionario)."""
        cuentas = np.bincount(self.estados, minlength=len(NOMBRES_ESTADOS))
        return {nombre: cuentas[i] / max(self.numero, 1) for i, nombre in enumerate(NOMBRES_ESTADOS)}
