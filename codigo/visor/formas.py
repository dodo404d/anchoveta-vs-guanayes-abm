"""
Formas de los agentes para el visor (solo dibujo; no cambia la simulación).

Cada forma es una malla de triángulos en metros, en el sistema del modelo:
x hacia adelante (el rumbo del agente), y hacia la izquierda, z hacia arriba.
- guanay: esfera; piquero: octaedro; anchoveta: pez simple (solo para el panel).
- Si existe modelos/guanay.obj o modelos/piquero.obj (hechos en Blender, ver
  docs/proceso/GUIA_BLENDER.md), se usa ese modelo en lugar de la forma simple. Poses
  opcionales: <especie>_buceo.obj (al zambullirse) y <especie>_posado.obj (en
  la isla); si faltan, se usa la pose de vuelo.

La misma malla se dibuja en la escena 3D (con OpenGL) y en el panel de los
agentes (proyectada a 2D con la lista de dibujo de ImGui).
"""

import math
import os

import numpy as np

CARPETA_MODELOS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "modelos")
# Dirección de la luz para sombrear las caras (de arriba, adelante y a la izquierda)
LUZ = np.array([0.4, 0.3, 0.87]) / np.linalg.norm([0.4, 0.3, 0.87])


class Malla:
    """Triángulos (n, 3, 3) en metros y color base de cada triángulo (n, 3), o None."""

    def __init__(self, triangulos, colores=None, nombre=""):
        self.triangulos = np.asarray(triangulos, dtype=np.float64)
        self.colores = None if colores is None else np.asarray(colores, dtype=np.float64)
        self.nombre = nombre
        normales = np.cross(self.triangulos[:, 1] - self.triangulos[:, 0],
                            self.triangulos[:, 2] - self.triangulos[:, 0])
        largo = np.linalg.norm(normales, axis=1, keepdims=True)
        self.normales = normales / np.maximum(largo, 1e-12)

    def luz(self, normales=None):
        """Brillo de cada cara (0.45 a 1): sombreado simple, sin luces de OpenGL."""
        normales = self.normales if normales is None else normales
        return 0.45 + 0.55 * np.clip(normales @ LUZ, 0.0, 1.0)


# ----------------------------------------------------------------------
# Formas simples
# ----------------------------------------------------------------------
def octaedro(radio=0.5):
    """Octaedro de 8 caras, alargado hacia adelante para que se note el rumbo."""
    adelante, atras = np.array([1.3 * radio, 0, 0]), np.array([-radio, 0, 0])
    izq, der = np.array([0, radio, 0]), np.array([0, -radio, 0])
    arriba, abajo = np.array([0, 0, radio]), np.array([0, 0, -radio])
    caras = []
    for punta in (adelante, atras):
        for a, b in ((izq, arriba), (arriba, der), (der, abajo), (abajo, izq)):
            cara = [punta, a, b] if punta is adelante else [punta, b, a]
            caras.append(cara)
    return Malla(caras, nombre="octaedro")


def esfera(radio=0.5, divisiones=1):
    """Icosaedro subdividido (80 caras con divisiones=1)."""
    t = (1.0 + math.sqrt(5.0)) / 2.0
    vertices = [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t),
                (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]
    caras = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4),
             (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8),
             (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    triangulos = [[np.array(vertices[i], dtype=float) for i in cara] for cara in caras]
    for _ in range(divisiones):
        nuevos = []
        for a, b, c in triangulos:
            ab, bc, ca = (a + b) / 2, (b + c) / 2, (c + a) / 2
            nuevos += [[a, ab, ca], [b, bc, ab], [c, ca, bc], [ab, bc, ca]]
        triangulos = nuevos
    triangulos = np.array(triangulos)
    triangulos = radio * triangulos / np.linalg.norm(triangulos, axis=2, keepdims=True)
    return Malla(triangulos, nombre="esfera")


def pez(largo=1.0):
    """Pez de pocas caras (cuerpo en rombo y cola), solo para el panel de los agentes."""
    l, a, h = largo, 0.12 * largo, 0.18 * largo
    nariz, cola = np.array([0.5 * l, 0, 0]), np.array([-0.3 * l, 0, 0])
    izq, der = np.array([0.05 * l, a, 0]), np.array([0.05 * l, -a, 0])
    arriba, abajo = np.array([0.05 * l, 0, h]), np.array([0.05 * l, 0, -h])
    caras = []
    for punta in (nariz, cola):
        for p, q in ((izq, arriba), (arriba, der), (der, abajo), (abajo, izq)):
            caras.append([punta, p, q] if punta is nariz else [punta, q, p])
    aleta_arriba, aleta_abajo = np.array([-0.5 * l, 0, 0.17 * l]), np.array([-0.5 * l, 0, -0.17 * l])
    caras += [[cola, aleta_arriba, aleta_abajo], [cola, aleta_abajo, aleta_arriba]]
    return Malla(caras, nombre="pez")


# ----------------------------------------------------------------------
# Modelos de Blender (.obj)
# ----------------------------------------------------------------------
def leer_mtl(ruta):
    """Color difuso (Kd) de cada material de un archivo .mtl."""
    colores = {}
    actual = None
    if not os.path.exists(ruta):
        return colores
    with open(ruta, encoding="utf-8", errors="ignore") as archivo:
        for linea in archivo:
            partes = linea.split()
            if not partes:
                continue
            if partes[0] == "newmtl":
                actual = " ".join(partes[1:])
            elif partes[0] == "Kd" and actual is not None:
                colores[actual] = tuple(float(v) for v in partes[1:4])
    return colores


def leer_obj(ruta):
    """
    Lee un .obj exportado de Blender (Forward X, Up Z, en metros) y devuelve una
    Malla con el color de su material. Las caras de más de 3 vértices se dividen
    en triángulos. Devuelve None si el archivo no existe.
    """
    if not os.path.exists(ruta):
        return None
    vertices, triangulos, colores = [], [], []
    materiales = {}
    color = (0.7, 0.7, 0.7)
    with open(ruta, encoding="utf-8", errors="ignore") as archivo:
        for linea in archivo:
            partes = linea.split()
            if not partes:
                continue
            if partes[0] == "v":
                vertices.append([float(v) for v in partes[1:4]])
            elif partes[0] == "mtllib":
                materiales = leer_mtl(os.path.join(os.path.dirname(ruta), " ".join(partes[1:])))
            elif partes[0] == "usemtl":
                color = materiales.get(" ".join(partes[1:]), (0.7, 0.7, 0.7))
            elif partes[0] == "f":
                indices = [int(p.split("/")[0]) for p in partes[1:]]
                indices = [i - 1 if i > 0 else len(vertices) + i for i in indices]
                for k in range(1, len(indices) - 1):         # abanico de triángulos
                    triangulos.append([vertices[indices[0]], vertices[indices[k]], vertices[indices[k + 1]]])
                    colores.append(color)
    if not triangulos:
        return None
    return Malla(triangulos, colores, nombre=os.path.basename(ruta))


POSES = {"vuelo": "", "buceo": "_buceo", "posado": "_posado"}


def formas_de_las_aves():
    """
    Mallas de cada especie por pose: {especie: {pose: Malla}}. La pose "vuelo"
    es el .obj de Blender si existe; si no, la forma simple. Las otras poses
    solo existen si hay su archivo.
    """
    formas = {}
    for especie, simple in (("guanay", esfera()), ("piquero", octaedro())):
        poses = {}
        for pose, sufijo in POSES.items():
            modelo = leer_obj(os.path.join(CARPETA_MODELOS, especie + sufijo + ".obj"))
            if modelo is not None:
                poses[pose] = modelo
        poses.setdefault("vuelo", simple)
        formas[especie] = poses
    return formas


# ----------------------------------------------------------------------
# Colocar una malla en la escena
# ----------------------------------------------------------------------
def rotacion(rumbo, cabeceo):
    """Matriz que gira primero el cabeceo (nariz abajo si es negativo) y luego el rumbo."""
    cr, sr = math.cos(rumbo), math.sin(rumbo)
    cc, sc = math.cos(cabeceo), math.sin(cabeceo)
    giro = np.array([[cr, -sr, 0], [sr, cr, 0], [0, 0, 1]])
    inclinacion = np.array([[cc, 0, -sc], [0, 1, 0], [sc, 0, cc]])
    return giro @ inclinacion


def instancias(malla, posiciones, rumbos, cabeceos, escala):
    """
    Vértices (n·m·3, 3) de n copias de la malla en el sistema del modelo y el
    brillo de cada triángulo (n·m,), para dibujarlas de una sola vez.
    """
    vertices, brillos = [], []
    for posicion, rumbo, cabeceo in zip(posiciones, rumbos, cabeceos):
        r = rotacion(rumbo, cabeceo)
        vertices.append(escala * malla.triangulos @ r.T + posicion)
        brillos.append(malla.luz(malla.normales @ r.T))
    return np.concatenate(vertices).reshape(-1, 3), np.concatenate(brillos)
