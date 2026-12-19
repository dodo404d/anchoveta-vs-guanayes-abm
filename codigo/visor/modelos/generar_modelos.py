"""
Modelos del guanay y el piquero para el visor (estilo facetado, low-poly).

Arma cada ave con piezas simples (cuerpo, cuello y cabeza como tubos de
sección hexagonal, pico, alas, cola y patas) en tres poses y guarda en esta
carpeta guanay.obj, guanay_buceo.obj, guanay_posado.obj y lo mismo para el
piquero, cada uno con su .mtl (pico a +X, dorso a +Z, en metros). Los
archivos se pueden abrir y retocar en Blender (ver docs/proceso/GUIA_BLENDER.md).

Las proporciones y los colores son aproximados: representan la silueta y el
plumaje de cada especie, no son medidas.

Uso:  python generar_modelos.py
"""

import math
import os

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
FONDO = (0.80, 0.85, 0.90)          # gris azulado claro, para que se vea el plumaje oscuro
LUZ = np.array([0.35, 0.45, 0.82]) / np.linalg.norm([0.35, 0.45, 0.82])

# Estilos: lados de cada sección del tubo y cuántas secciones intermedias se agregan
ESTILOS = {
    "facetado": {"lados": 6, "suavizado": 1, "titulo": "A. Facetado (low-poly)"},
    "suave": {"lados": 12, "suavizado": 3, "titulo": "B. Suave"},
    "origami": {"lados": 4, "suavizado": 0, "titulo": "C. Origami (mínimo)"},
}
POSES = ["vuelo", "buceo", "posado"]

COLORES = {
    "guanay": {"dorso": (0.07, 0.08, 0.13), "vientre": (0.93, 0.93, 0.90), "cara": (0.80, 0.15, 0.12),
               "pico": (0.30, 0.28, 0.28), "patas": (0.90, 0.55, 0.60), "ala": (0.10, 0.11, 0.17),
               "cabeza": (0.07, 0.08, 0.13)},
    "piquero": {"dorso": (0.45, 0.36, 0.27), "vientre": (0.95, 0.95, 0.93), "cara": (0.95, 0.95, 0.93),
                "pico": (0.45, 0.55, 0.65), "patas": (0.45, 0.55, 0.70), "ala": (0.42, 0.33, 0.25),
                "cabeza": (0.96, 0.96, 0.94)},
}


# ----------------------------------------------------------------------
# Piezas
# ----------------------------------------------------------------------
class Modelo:
    """Lista de caras (polígonos de 3 o 4 vértices) con el nombre de su material."""

    def __init__(self):
        self.caras = []
        self.materiales = []

    def agregar(self, cara, material):
        self.caras.append(np.array(cara, dtype=float))
        self.materiales.append(material)


def interpolar(puntos, radios, veces):
    """Agrega 'veces' secciones entre cada par de secciones (curva suave por tramos)."""
    if veces == 0:
        return np.array(puntos, float), np.array(radios, float)
    nuevos_p, nuevos_r = [], []
    for k in range(len(puntos) - 1):
        for t in np.linspace(0, 1, veces + 1, endpoint=False):
            s = 0.5 - 0.5 * math.cos(math.pi * t)           # transición suave
            nuevos_p.append((1 - s) * np.array(puntos[k]) + s * np.array(puntos[k + 1]))
            nuevos_r.append((1 - s) * np.array(radios[k]) + s * np.array(radios[k + 1]))
    nuevos_p.append(puntos[-1])
    nuevos_r.append(radios[-1])
    return np.array(nuevos_p, float), np.array(nuevos_r, float)


def tubo(modelo, puntos, radios, lados, suavizado, color_de, tapar=True):
    """
    Tubo a lo largo de una línea de puntos, con sección elíptica de 'lados' lados.
    radios: (ancho, alto) de cada sección. color_de(punto, normal, k) da el material.
    """
    puntos, radios = interpolar(puntos, radios, suavizado)
    anillos = []
    for k, (p, (ry, rz)) in enumerate(zip(puntos, radios)):
        tangente = puntos[min(k + 1, len(puntos) - 1)] - puntos[max(k - 1, 0)]
        tangente /= np.linalg.norm(tangente)
        if k == 0:
            lado = np.cross([0, 0, 1], tangente)
            if np.linalg.norm(lado) < 1e-6:
                lado = np.array([0.0, 1.0, 0.0])
        else:
            # Transporte paralelo: el lado del anillo anterior, sin la parte que va
            # a lo largo del tubo (así el tubo no se tuerce en las curvas)
            lado = lado - np.dot(lado, tangente) * tangente
        lado = lado / np.linalg.norm(lado)
        arriba = np.cross(tangente, lado)
        anillo = [p + ry * math.cos(a) * lado + rz * math.sin(a) * arriba
                  for a in np.linspace(0, 2 * math.pi, lados, endpoint=False) + math.pi / lados]
        anillos.append(anillo)
    for k in range(len(anillos) - 1):
        for j in range(lados):
            a, b = anillos[k][j], anillos[k][(j + 1) % lados]
            c, d = anillos[k + 1][(j + 1) % lados], anillos[k + 1][j]
            cara = [a, b, c, d]
            centro = np.mean(cara, axis=0)
            normal = np.cross(b - a, d - a)
            modelo.agregar(cara, color_de(centro, normal / max(np.linalg.norm(normal), 1e-9), k / (len(anillos) - 1)))
    if tapar:
        for anillo, invertir in ((anillos[0], True), (anillos[-1], False)):
            centro = np.mean(anillo, axis=0)
            for j in range(lados):
                tri = [centro, anillo[j], anillo[(j + 1) % lados]]
                modelo.agregar(tri[::-1] if invertir else tri, color_de(centro, np.zeros(3), 0.0 if invertir else 1.0))


def lamina(modelo, contorno, grosor, material):
    """Ala o cola: un contorno plano (en orden) con grosor, como dos caras y un borde."""
    contorno = np.array(contorno, float)
    centro = contorno.mean(axis=0)
    normal = np.cross(contorno[1] - contorno[0], contorno[2] - contorno[0])
    normal = normal / max(np.linalg.norm(normal), 1e-9) * grosor / 2
    arriba, abajo = contorno + normal, contorno - normal
    n = len(contorno)
    for j in range(n):
        modelo.agregar([centro + normal, arriba[j], arriba[(j + 1) % n]], material)
        modelo.agregar([centro - normal, abajo[(j + 1) % n], abajo[j]], material)
        modelo.agregar([arriba[j], abajo[j], abajo[(j + 1) % n], arriba[(j + 1) % n]], material)


def cono(modelo, base, punta, radio, lados, material):
    """Pico: cono de base en 'base' que termina en 'punta'."""
    eje = np.array(punta, float) - np.array(base, float)
    eje /= np.linalg.norm(eje)
    lado = np.cross([0, 0, 1], eje)
    lado = lado / np.linalg.norm(lado) if np.linalg.norm(lado) > 1e-6 else np.array([0, 1, 0])
    arriba = np.cross(eje, lado)
    anillo = [np.array(base) + radio * (math.cos(a) * lado + math.sin(a) * arriba)
              for a in np.linspace(0, 2 * math.pi, max(lados, 3), endpoint=False)]
    for j in range(len(anillo)):
        modelo.agregar([anillo[j], anillo[(j + 1) % len(anillo)], punta], material)


def espejo(contorno):
    """El mismo contorno del otro lado del cuerpo (y → -y), con el orden invertido."""
    return [(x, -y, z) for x, y, z in contorno][::-1]


# ----------------------------------------------------------------------
# Aves
# ----------------------------------------------------------------------
def color_cuerpo(c, especie):
    """Material de una cara del cuerpo: dorso arriba y vientre abajo."""
    def elegir(centro, normal, t):
        return "vientre" if normal[2] < -0.25 else "dorso"
    return elegir


def color_cuello(c, especie):
    """Cuello y cabeza: el guanay tiene garganta blanca y cara roja; el piquero, cabeza blanca."""
    def elegir(centro, normal, t):
        if especie == "piquero":
            return "cabeza"
        if t > 0.75 and abs(normal[1]) > 0.6 and normal[2] > -0.2:
            return "cara"
        if normal[2] < -0.3 and t > 0.25:
            return "vientre"
        return "cabeza"
    return elegir


def ave(especie, estilo, pose):
    """Arma el ave en la pose pedida. Ejes: pico +X, dorso +Z, ala izquierda +Y; metros."""
    e = ESTILOS[estilo]
    lados, suav = e["lados"], e["suavizado"]
    m = Modelo()
    piquero = especie == "piquero"
    # Proporciones aproximadas: el piquero de alas más largas y cola en cuña
    envergadura = 0.80 if piquero else 0.55
    largo_cola = 0.16 if piquero else 0.10

    # Cuerpo (de la cola al pecho)
    if pose == "posado" and piquero:
        # De pie en la isla: cuerpo inclinado unos 45°
        incl = math.radians(45)
        eje = lambda x: (x * math.cos(incl), 0.0, 0.25 + x * math.sin(incl))   # noqa: E731
    else:
        eje = lambda x: (x, 0.0, 0.0)                                           # noqa: E731
    xs = [-0.30, -0.18, -0.02, 0.10, 0.16]
    radios = [(0.035, 0.03), (0.085, 0.075), (0.10, 0.09), (0.08, 0.075), (0.045, 0.045)]
    tubo(m, [eje(x) for x in xs], radios, lados, suav, color_cuerpo(None, especie))

    # Cuello y cabeza
    hombro = np.array(eje(0.14))
    if pose == "posado" and not piquero:
        # Flotando: cuello en S hacia arriba
        cuello = [hombro, hombro + (0.04, 0, 0.10), hombro + (0.03, 0, 0.20), hombro + (0.08, 0, 0.26),
                  hombro + (0.14, 0, 0.27)]
    elif pose == "posado":
        cuello = [hombro, hombro + (0.05, 0, 0.06), hombro + (0.10, 0, 0.10), hombro + (0.15, 0, 0.11)]
    else:
        largo = 0.24 if not piquero else 0.16
        cuello = [hombro, hombro + (largo * 0.4, 0, 0.01), hombro + (largo * 0.8, 0, 0.02),
                  hombro + (largo, 0, 0.02)]
    grosor_cuello = [(0.045, 0.045), (0.032, 0.034), (0.036, 0.038), (0.042, 0.042)]
    if len(cuello) == 5:
        grosor_cuello = [(0.045, 0.045), (0.032, 0.034), (0.030, 0.032), (0.038, 0.040), (0.042, 0.042)]
    tubo(m, cuello, grosor_cuello, lados, suav, color_cuello(None, especie))
    cabeza = np.array(cuello[-1])
    largo_pico = 0.11 if piquero else 0.08
    direccion = cabeza - np.array(cuello[-2])
    direccion = direccion / np.linalg.norm(direccion)
    direccion = direccion if pose != "posado" else np.array([1.0, 0, -0.1])
    direccion = direccion / np.linalg.norm(direccion)
    # El pico nace dentro de la cabeza (el tubo termina en cabeza), así no queda separado
    cono(m, cabeza - 0.01 * direccion, cabeza + largo_pico * direccion, 0.02, lados, "pico")

    # Alas (en coordenadas del cuerpo, para que sigan su inclinación)
    inclinado = pose == "posado" and piquero
    normal_cuerpo = np.array([-math.sin(math.radians(45)), 0, math.cos(math.radians(45))]) if inclinado \
        else np.array([0.0, 0.0, 1.0])

    def en_cuerpo(dx, dy, dz, x0=0.02):
        """Punto a dx a lo largo del cuerpo, dy al costado y dz sobre el dorso."""
        return np.array(eje(x0 + dx)) + np.array([0.0, dy, 0.0]) + dz * normal_cuerpo
    if pose == "vuelo":
        mitad, punta = envergadura * 0.45, envergadura
        ala = [en_cuerpo(0.08, 0.06, 0.02), en_cuerpo(0.04, mitad, 0.08),
               en_cuerpo(-0.04 if piquero else -0.02, punta, 0.04),
               en_cuerpo(-0.12, mitad * 0.9, 0.06), en_cuerpo(-0.14, 0.06, 0.02)]
    elif pose == "buceo" and piquero:
        # Picada: alas plegadas hacia atrás en flecha
        ala = [en_cuerpo(0.06, 0.07, 0.02), en_cuerpo(-0.20, 0.16, 0.0), en_cuerpo(-0.42, 0.10, -0.01),
               en_cuerpo(-0.16, 0.06, 0.0)]
    else:
        # Plegadas sobre el cuerpo (buceo del guanay y posado)
        ala = [en_cuerpo(0.07, 0.085, 0.03), en_cuerpo(-0.10, 0.10, 0.04), en_cuerpo(-0.30, 0.06, 0.04),
               en_cuerpo(-0.14, 0.07, 0.06)]
    lamina(m, ala, 0.012, "ala")
    lamina(m, espejo(ala), 0.012, "ala")

    # Cola: corta y redondeada en el guanay, en cuña en el piquero
    cola0 = np.array(eje(-0.28))
    atras = np.array(eje(-0.28 - largo_cola)) - cola0
    ancho = 0.06 if piquero else 0.07
    cola = [cola0 + (0, 0.03, 0.01), cola0 + atras + (0, ancho, 0.0),
            cola0 + atras * (1.25 if piquero else 1.05), cola0 + atras + (0, -ancho, 0.0),
            cola0 + (0, -0.03, 0.01)]
    lamina(m, cola, 0.008, "dorso" if not piquero else "ala")

    # Patas: atrás en vuelo y en buceo (el guanay bucea con ellas); abajo si está posado
    for lado in (1, -1):
        if pose == "posado" and piquero:
            cadera = np.array(eje(0.0)) + (0, 0.04 * lado, -0.06)
            pie = [cadera, cadera + (0.0, 0.0, -0.17), cadera + (0.08, 0.02 * lado, -0.18),
                   cadera + (0.06, -0.01 * lado, -0.17)]
        elif pose == "posado":
            cadera = np.array(eje(-0.10)) + (0, 0.04 * lado, -0.06)
            pie = [cadera, cadera + (-0.04, 0.02 * lado, -0.06), cadera + (-0.08, 0.06 * lado, -0.07)]
        else:
            abre = 0.05 if pose == "buceo" and not piquero else 0.02
            cadera = np.array(eje(-0.24)) + (0, 0.03 * lado, -0.04)
            pie = [cadera, cadera + (-0.10, abre * lado, -0.01), cadera + (-0.13, (abre + 0.03) * lado, 0.0)]
        lamina(m, pie, 0.01, "patas")
    return m


# ----------------------------------------------------------------------
# Salidas
# ----------------------------------------------------------------------
def guardar_obj(modelo, especie, ruta):
    """Escribe el .obj (triángulos) y su .mtl con el color de cada material."""
    base = os.path.splitext(ruta)[0]
    colores = COLORES[especie]
    usados = sorted(set(modelo.materiales))
    with open(base + ".mtl", "w", encoding="utf-8") as mtl:
        for nombre in usados:
            mtl.write(f"newmtl {nombre}\nKd {colores[nombre][0]:.3f} {colores[nombre][1]:.3f} {colores[nombre][2]:.3f}\n\n")
    with open(ruta, "w", encoding="utf-8") as obj:
        obj.write(f"mtllib {os.path.basename(base)}.mtl\no {especie}\n")
        indice = 1
        triangulos = 0
        for nombre in usados:
            obj.write(f"usemtl {nombre}\n")
            for cara, material in zip(modelo.caras, modelo.materiales):
                if material != nombre:
                    continue
                for v in cara:
                    obj.write(f"v {v[0]:.4f} {v[1]:.4f} {v[2]:.4f}\n")
                for k in range(1, len(cara) - 1):
                    obj.write(f"f {indice} {indice + k} {indice + k + 1}\n")
                    triangulos += 1
                indice += len(cara)
    return triangulos


def main():
    """Genera las tres poses de cada especie en el estilo facetado."""
    for especie in ("guanay", "piquero"):
        for pose in POSES:
            sufijo = "" if pose == "vuelo" else "_" + pose
            ruta = os.path.join(AQUI, f"{especie}{sufijo}.obj")
            n = guardar_obj(ave(especie, "facetado", pose), especie, ruta)
            print(f"{os.path.basename(ruta)}: {n} triángulos")


if __name__ == "__main__":
    main()
