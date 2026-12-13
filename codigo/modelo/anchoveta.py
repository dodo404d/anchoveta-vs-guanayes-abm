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

Cada pez percibe solo dentro de un radio y de un campo de visión, y su única
memoria es su propio rumbo. Ninguna regla menciona el cardumen ni el remolino.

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

import parametros as P

ARRIBA = np.array([0.0, 0.0, 1.0])


def normalizar(vectores):
    """Lleva cada vector (último eje) a longitud 1; los vectores nulos quedan en cero."""
    normas = np.linalg.norm(vectores, axis=-1, keepdims=True)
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
    coseno = np.clip(np.sum(actual * deseada, axis=-1, keepdims=True), -1.0, 1.0)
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


class Cardumen:
    """Grupo de anchovetas-agente dentro del ambiente. Las posiciones van en metros."""

    def __init__(self, ambiente, generador, numero=None, delta_ro=5.0, delta_ra=10.0,
                 centro=None, p=P.CARDUMEN):
        """
        ambiente: objeto Ambiente. numero: anchovetas-agente (por defecto, el de
        parametros). delta_ro, delta_ra: anchos de las zonas en unidades.
        centro: punto (x, y, z) en metros donde aparece el cardumen.
        """
        self.ambiente = ambiente
        self.generador = generador
        self.p = p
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

    def paso(self):
        """Avanza un paso de tiempo: reglas sociales, oxiclina, ruido, giro y movimiento."""
        rr, ro, ra = self.radios()
        coseno_ciego = np.cos(np.radians(self.p["campo_percepcion"]) / 2.0)
        deseada = direccion_deseada(self.posiciones / self.unidad, self.direcciones,
                                    rr, ro, ra, coseno_ciego)
        # Cerca de la oxiclina, subir pesa más cuanto más cerca (1 = solo subir)
        empuje = self.ambiente.empuje_oxiclina(self.posiciones[:, 2])[:, None]
        deseada = normalizar((1.0 - empuje) * deseada + empuje * ARRIBA)
        angulo_maximo = np.radians(self.p["giro_maximo"]) * self.p["paso_tiempo"]
        self.direcciones = nuevo_rumbo(self.direcciones, deseada, self.generador,
                                       self.p["ruido"], angulo_maximo)
        avance = self.p["velocidad"] * self.unidad * self.p["paso_tiempo"]
        self.posiciones = self.posiciones + avance * self.direcciones
        self._respetar_limites()
