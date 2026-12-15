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
pasos. Ninguna regla menciona el cardumen, el remolino ni la evasión colectiva.

Estados de la anchoveta (fase 3), elegidos en cada paso por prioridad:
  HUIR         recuerda una amenaza (la vio o se la contagió una vecina)
  PROFUNDIZAR  de día, el agua donde está se acerca a su temperatura máxima
               (desde anticipacion_temperatura grados antes)
  COMER        hay plancton suficiente en su celda
  NADAR        ninguna de las anteriores: cardumen y búsqueda de plancton

Hay dos niveles:
- Las funciones trabajan en unidades de Couzin (rr = 1) y admiten lotes: un
  arreglo (..., N, 3) calcula varias réplicas independientes a la vez.
- La clase Cardumen trabaja en metros dentro del ambiente (superficie, fondo,
  paredes y oxiclina).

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


NADAR, COMER, PROFUNDIZAR, HUIR = 0, 1, 2, 3
NOMBRES_ESTADOS = ["NADAR", "COMER", "PROFUNDIZAR", "HUIR"]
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
        self._respetar_limites()

    def radios(self):
        """Radios de repulsión, orientación y atracción en unidades."""
        rr = self.p["radio_repulsion"]
        return rr, rr + self.delta_ro, rr + self.delta_ro + self.delta_ra

    def _respetar_limites(self):
        """Rebote en paredes, superficie, fondo y oxiclina."""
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
                       evita_calor & (temperatura > self.umbral_calor()),
                       plancton >= self.a["umbral_comer"]]
        self.estados = np.select(condiciones, [HUIR, PROFUNDIZAR, COMER], default=NADAR).astype(self.estados.dtype)
        return temperatura

    # ------------------------------------------------------------------
    # Un paso de tiempo
    # ------------------------------------------------------------------
    def paso(self, amenazas=None):
        """
        Avanza un paso: percibe, decide su estado y se mueve.
        amenazas: posiciones (k, 3) en metros de los depredadores presentes.
        """
        self.percibir_amenazas(amenazas)
        self.contagiar()
        temperatura = self.decidir_estados()
        huye = self.estados == HUIR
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
        for nombre in ("posiciones", "direcciones", "alerta", "amenaza", "estados", "comido", "peces"):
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
        """Anchovetas que quedan en el cardumen."""
        return int(self.peces.sum())

    def fraccion_estados(self):
        """Fracción de anchovetas en cada estado (diccionario)."""
        cuentas = np.bincount(self.estados, minlength=len(NOMBRES_ESTADOS))
        return {nombre: cuentas[i] / max(self.numero, 1) for i, nombre in enumerate(NOMBRES_ESTADOS)}
