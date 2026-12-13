"""
Métricas colectivas del cardumen. Solo observan: ningún agente las usa para decidir.

- Polarización p (Couzin et al. 2002, ec. 4): 0 = rumbos al azar, 1 = todos paralelos.
- Momento angular m (ec. 5): 0 = sin giro, 1 = todos giran en torno al centro.
  La ecuación impresa usa el vector centro-pez sin normalizar; aquí se usa su
  versión unitaria para que m quede entre 0 y 1, como en los ejes de la Fig. 3.
- Distancia al vecino más cercano, número de grupos y profundidad media.
"""

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

from anchoveta import normalizar


def polarizacion(direcciones):
    """p = |suma de rumbos| / N. Admite lotes (..., N, 3)."""
    return np.linalg.norm(direcciones.sum(axis=-2), axis=-1) / direcciones.shape[-2]


def momento_angular(posiciones, direcciones):
    """m = |suma de r_ic x v_i| / N con r_ic unitario. Admite lotes (..., N, 3)."""
    radiales = normalizar(posiciones - posiciones.mean(axis=-2, keepdims=True))
    giro = np.cross(radiales, direcciones).sum(axis=-2)
    return np.linalg.norm(giro, axis=-1) / direcciones.shape[-2]


def distancia_vecino_cercano(posiciones):
    """Media de la distancia de cada pez a su vecino más cercano (N, 3)."""
    distancias, _ = cKDTree(posiciones).query(posiciones, k=2)
    return distancias[:, 1].mean()


def grupos(posiciones, direcciones, radio_atraccion, campo_percepcion):
    """
    Etiqueta de grupo de cada pez (N, 3). Como en Couzin et al. (2002), dos peces
    están unidos si cada uno está en el campo de percepción del otro; los grupos
    son las componentes conexas de esa red. Devuelve (número, etiquetas).
    """
    diferencia = posiciones[None, :, :] - posiciones[:, None, :]
    distancia = np.linalg.norm(diferencia, axis=-1)
    coseno = np.einsum("ik,ijk->ij", direcciones, diferencia) / np.maximum(distancia, 1e-12)
    percibe = (distancia < radio_atraccion) & (coseno >= np.cos(np.radians(campo_percepcion) / 2.0))
    return connected_components(csr_matrix(percibe & percibe.T), directed=False)


def profundidad_media(posiciones):
    """Profundidad media del cardumen [positiva hacia abajo]."""
    return -posiciones[:, 2].mean()


def resumen(posiciones, direcciones, radio_atraccion, campo_percepcion):
    """
    Todas las métricas de un cardumen (N, 3). p y m se miden sobre el grupo más
    grande; fraccion_mayor dice qué parte de los peces está en él.
    Las posiciones y radio_atraccion deben estar en la misma unidad.
    """
    numero, etiquetas = grupos(posiciones, direcciones, radio_atraccion, campo_percepcion)
    mayor = etiquetas == np.argmax(np.bincount(etiquetas))
    return {
        "polarizacion": float(polarizacion(direcciones[mayor])),
        "momento_angular": float(momento_angular(posiciones[mayor], direcciones[mayor])),
        "vecino_cercano": float(distancia_vecino_cercano(posiciones)),
        "numero_grupos": int(numero),
        "fraccion_mayor": float(mayor.mean()),
        "profundidad_media": float(profundidad_media(posiciones)),
    }
