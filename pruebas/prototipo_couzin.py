"""
Prototipo del modelo de zonas de Couzin et al. (2002) en 3D.

Solo sirve para las pruebas internas del estudio previo (rendimiento, estados
colectivos y respuesta ante un depredador). No es el modelo final: el código
definitivo irá en codigo/modelo/.

Reglas (Couzin et al. 2002, p. 2-3):
1. Repulsión: si hay vecinos a menos de rr, el pez se aleja de ellos y no hace nada más.
2. Si no, se orienta con los vecinos de la zona de orientación y se acerca a los
   de la zona de atracción. Los vecinos dentro del volumen ciego no se ven.
3. Se agrega ruido y se gira como máximo theta*tau grados por paso.
"""

import numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components


def parametros_base():
    """Devuelve los parámetros de la Fig. 3 de Couzin et al. (2002)."""
    return {
        "rr": 1.0,              # radio de repulsión [unidades]
        "delta_ro": 2.0,        # ancho de la zona de orientación [unidades]
        "delta_ra": 14.0,       # ancho de la zona de atracción [unidades]
        "alfa_grados": 270.0,   # campo de percepción
        "theta_grados": 40.0,   # giro máximo por segundo
        "s": 3.0,               # velocidad [unidades/s]
        "sigma": 0.05,          # ruido de dirección [rad]
        "tau": 0.1,             # paso de tiempo [s]
    }


def normalizar(vectores):
    """Normaliza cada fila; las filas nulas quedan en cero."""
    normas = np.linalg.norm(vectores, axis=1, keepdims=True)
    resultado = np.zeros_like(vectores)
    no_nulas = normas[:, 0] > 1e-12
    resultado[no_nulas] = vectores[no_nulas] / normas[no_nulas]
    return resultado


def condicion_inicial(numero, radio, generador):
    """Posiciones al azar dentro de una esfera y direcciones al azar."""
    posiciones = []
    while len(posiciones) < numero:
        punto = generador.uniform(-radio, radio, 3)
        if np.linalg.norm(punto) <= radio:
            posiciones.append(punto)
    posiciones = np.array(posiciones)
    direcciones = normalizar(generador.normal(size=(numero, 3)))
    return posiciones, direcciones


def girar_hacia(actual, deseada, angulo_maximo):
    """Gira cada dirección actual hacia la deseada sin pasar del ángulo máximo."""
    coseno = np.clip(np.sum(actual * deseada, axis=1), -1.0, 1.0)
    angulo = np.arccos(coseno)
    nueva = deseada.copy()
    limitar = angulo > angulo_maximo
    if np.any(limitar):
        a = actual[limitar]
        d = deseada[limitar]
        ang = angulo[limitar]
        # Componente de d perpendicular a a; si son opuestas se elige un eje al azar
        perpendicular = d - a * coseno[limitar][:, None]
        perpendicular = normalizar(perpendicular)
        sin_eje = np.linalg.norm(perpendicular, axis=1) < 1e-9
        if np.any(sin_eje):
            auxiliar = np.cross(a[sin_eje], np.array([0.0, 0.0, 1.0]))
            perpendicular[sin_eje] = normalizar(auxiliar + 1e-6)
        nueva[limitar] = (a * np.cos(angulo_maximo)
                          + perpendicular * np.sin(angulo_maximo))
    return normalizar(nueva)


def direccion_deseada_vectorizada(posiciones, direcciones, p, arbol=None):
    """
    Calcula la dirección deseada de todos los peces con pares de vecinos
    (cKDTree.query_pairs) y operaciones de numpy.
    """
    rr = p["rr"]
    ro = rr + p["delta_ro"]
    ra = ro + p["delta_ra"]
    coseno_ciego = np.cos(np.radians(p["alfa_grados"]) / 2.0)
    if arbol is None:
        arbol = cKDTree(posiciones)
    n = len(posiciones)
    k = p.get("k_vecinos")
    if k is None:
        # Métrica (Couzin 2002): todos los vecinos dentro de ra
        pares = arbol.query_pairs(ra, output_type="ndarray")
        # Cada par se usa en los dos sentidos: i ve a j y j ve a i
        i = np.concatenate([pares[:, 0], pares[:, 1]])
        j = np.concatenate([pares[:, 1], pares[:, 0]])
    else:
        # Topológica: solo los k vecinos más cercanos dentro de ra
        _, indices = arbol.query(posiciones, k=k + 1, distance_upper_bound=ra)
        i = np.repeat(np.arange(n), k)
        j = indices[:, 1:].ravel()
        validos = j < n
        i = i[validos]
        j = j[validos]
    diferencia = posiciones[j] - posiciones[i]
    distancia = np.linalg.norm(diferencia, axis=1)
    unitario = diferencia / distancia[:, None]

    suma_repulsion = np.zeros((n, 3))
    cuenta_repulsion = np.zeros(n)
    en_repulsion = distancia < rr
    np.add.at(suma_repulsion, i[en_repulsion], -unitario[en_repulsion])
    np.add.at(cuenta_repulsion, i[en_repulsion], 1)

    # Volumen ciego: no se ve a quien está detrás (ángulo mayor que alfa/2)
    visible = np.sum(direcciones[i] * unitario, axis=1) >= coseno_ciego
    en_orientacion = (~en_repulsion) & (distancia < ro) & visible
    en_atraccion = (~en_repulsion) & (distancia >= ro) & visible

    suma_orientacion = direcciones.copy()  # la ec. 2 incluye al propio pez
    cuenta_orientacion = np.zeros(n)
    np.add.at(suma_orientacion, i[en_orientacion], direcciones[j[en_orientacion]])
    np.add.at(cuenta_orientacion, i[en_orientacion], 1)

    suma_atraccion = np.zeros((n, 3))
    cuenta_atraccion = np.zeros(n)
    np.add.at(suma_atraccion, i[en_atraccion], unitario[en_atraccion])
    np.add.at(cuenta_atraccion, i[en_atraccion], 1)

    deseada = direcciones.copy()
    hay_o = cuenta_orientacion > 0
    hay_a = cuenta_atraccion > 0
    do = normalizar(suma_orientacion)
    da = normalizar(suma_atraccion)
    solo_o = hay_o & ~hay_a
    solo_a = hay_a & ~hay_o
    ambas = hay_o & hay_a
    deseada[solo_o] = do[solo_o]
    deseada[solo_a] = da[solo_a]
    deseada[ambas] = normalizar(0.5 * (do[ambas] + da[ambas]))
    hay_r = cuenta_repulsion > 0
    deseada[hay_r] = normalizar(suma_repulsion[hay_r])
    nulas = np.linalg.norm(deseada, axis=1) < 1e-12
    deseada[nulas] = direcciones[nulas]
    return deseada


def direccion_deseada_bucle(posiciones, direcciones, p):
    """Misma regla que la versión vectorizada, pero con un bucle por pez."""
    rr = p["rr"]
    ro = rr + p["delta_ro"]
    ra = ro + p["delta_ra"]
    coseno_ciego = np.cos(np.radians(p["alfa_grados"]) / 2.0)
    arbol = cKDTree(posiciones)
    deseada = direcciones.copy()
    for pez in range(len(posiciones)):
        vecinos = arbol.query_ball_point(posiciones[pez], ra)
        repulsion = np.zeros(3)
        orientacion = direcciones[pez].copy()
        atraccion = np.zeros(3)
        n_r = 0
        n_o = 0
        n_a = 0
        for vecino in vecinos:
            if vecino == pez:
                continue
            diferencia = posiciones[vecino] - posiciones[pez]
            distancia = np.linalg.norm(diferencia)
            unitario = diferencia / distancia
            if distancia < rr:
                repulsion -= unitario
                n_r += 1
                continue
            if np.dot(direcciones[pez], unitario) < coseno_ciego:
                continue
            if distancia < ro:
                orientacion += direcciones[vecino]
                n_o += 1
            else:
                atraccion += unitario
                n_a += 1
        if n_r > 0:
            deseada[pez] = repulsion / np.linalg.norm(repulsion)
        elif n_o > 0 and n_a > 0:
            suma = (orientacion / np.linalg.norm(orientacion)
                    + atraccion / np.linalg.norm(atraccion))
            deseada[pez] = suma / np.linalg.norm(suma)
        elif n_o > 0:
            deseada[pez] = orientacion / np.linalg.norm(orientacion)
        elif n_a > 0:
            deseada[pez] = atraccion / np.linalg.norm(atraccion)
    return deseada


def paso(posiciones, direcciones, p, generador, huida=None, vectorizado=True):
    """
    Avanza un paso de tiempo tau.

    huida: arreglo (n, 3) opcional con la dirección de escape de cada pez
    (cero si no huye). Tiene prioridad sobre las reglas sociales.
    Devuelve (posiciones, direcciones, velocidad_individual).
    """
    if vectorizado:
        deseada = direccion_deseada_vectorizada(posiciones, direcciones, p)
    else:
        deseada = direccion_deseada_bucle(posiciones, direcciones, p)
    velocidad = np.full(len(posiciones), p["s"])
    if huida is not None:
        huye = np.linalg.norm(huida, axis=1) > 0
        deseada[huye] = normalizar(huida[huye])
        velocidad[huye] = p["s"] * p.get("factor_huida", 1.0)
    deseada = normalizar(deseada + p["sigma"] * generador.normal(size=deseada.shape))
    angulo_maximo = np.radians(p["theta_grados"]) * p["tau"]
    if huida is not None:
        angulo_maximo = angulo_maximo * p.get("factor_giro_huida", 1.0)
    direcciones = girar_hacia(direcciones, deseada, angulo_maximo)
    posiciones = posiciones + (velocidad * p["tau"])[:, None] * direcciones
    return posiciones, direcciones


def grupos(posiciones, radio_enlace):
    """Etiqueta de grupo de cada pez: componentes conexas a distancia radio_enlace."""
    arbol = cKDTree(posiciones)
    pares = arbol.query_pairs(radio_enlace, output_type="ndarray")
    n = len(posiciones)
    matriz = coo_matrix((np.ones(len(pares)), (pares[:, 0], pares[:, 1])), shape=(n, n))
    numero, etiquetas = connected_components(matriz, directed=False)
    return numero, etiquetas


def metricas(posiciones, direcciones, radio_enlace):
    """
    Polarización y momento angular (Couzin 2002, ec. 4-5) del grupo más grande,
    distancia media al vecino más cercano y número de grupos.
    """
    numero, etiquetas = grupos(posiciones, radio_enlace)
    tamanos = np.bincount(etiquetas)
    mayor = etiquetas == np.argmax(tamanos)
    pos = posiciones[mayor]
    dirs = direcciones[mayor]
    polarizacion = np.linalg.norm(dirs.sum(axis=0)) / len(dirs)
    centro = pos.mean(axis=0)
    r_ic = pos - centro
    r_ic_unitario = normalizar(r_ic)  # se normaliza para que m quede en [0, 1]
    momento = np.linalg.norm(np.cross(r_ic_unitario, dirs).sum(axis=0)) / len(dirs)
    distancias, _ = cKDTree(posiciones).query(posiciones, k=2)
    vecino_cercano = distancias[:, 1].mean()
    return {
        "polarizacion": polarizacion,
        "momento_angular": momento,
        "vecino_cercano": vecino_cercano,
        "numero_grupos": numero,
        "fraccion_grupo_mayor": mayor.mean(),
    }
