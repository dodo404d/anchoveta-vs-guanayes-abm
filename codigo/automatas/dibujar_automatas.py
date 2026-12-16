"""
Fase 8: diagramas de estados de los agentes, en blanco y negro: anchoveta,
guanay y piquero (uno por especie).

Siguen el estilo del diagrama de estados del macrófago de Segovia-Juárez et al.
(2004, Fig. 4): pocos estados, cada flecha con el nombre corto del proceso que
la dispara y recuadros pequeños para lo que viene de otro agente o del ambiente.
    - círculo = estado del agente;
    - flecha "inicio" = estado inicial;
    - doble círculo = estado final (el agente sale del modelo);
    - flecha rotulada = transición, con el proceso que la activa;
    - recuadro = otro agente o el ambiente, unido con línea punteada a la
      flecha donde interviene.
Las condiciones exactas, con su cálculo en el código, están en las tablas de
docs/AUTOMATAS.md; el diagrama se queda con lo esencial.

Los estados salen del código:
    anchoveta  Cardumen.decidir_estados, contar_sin_refugio, _respetar_limites,
               regresar y capturar_pez (codigo/modelo/anchoveta.py) y
               Simulacion.regreso (codigo/modelo/simulacion.py)
    aves       Aves.paso, _bucear, _salir y _llegar (codigo/modelo/aves.py);
               guanay y piquero usan la misma clase y se distinguen por sus
               parámetros y su regla de salida.

Ejecutar desde la raíz del proyecto:
    python codigo/automatas/dibujar_automatas.py
Guarda figuras/automatas/anchoveta.png, guanay.png y piquero.png.
"""

import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch

RAIZ = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
CARPETA = os.path.join(RAIZ, "figuras", "automatas")
RADIO = 0.85


# ----------------------------------------------------------------------
# Piezas del dibujo
# ----------------------------------------------------------------------
def estado(ax, x, y, texto, final=False):
    """Estado como círculo blanco; un estado final lleva doble círculo. Devuelve su centro."""
    ax.add_patch(Circle((x, y), RADIO, facecolor="white", edgecolor="black", linewidth=1.6, zorder=3))
    if final:
        ax.add_patch(Circle((x, y), RADIO + 0.12, facecolor="none", edgecolor="black",
                            linewidth=1.6, zorder=3))
    tamano = 8.0 if max(len(linea) for linea in texto.split("\n")) > 8 else 9.5
    ax.text(x, y, texto, ha="center", va="center", fontsize=tamano, fontweight="bold", zorder=4)
    return (x, y)


def borde(centro, angulo, extra=0.0):
    """Punto del borde de un estado en un ángulo en grados (0 = derecha, 90 = arriba)."""
    a = math.radians(angulo)
    return (centro[0] + (RADIO + extra) * math.cos(a), centro[1] + (RADIO + extra) * math.sin(a))


def angulo_entre(a, b):
    """Ángulo en grados de la recta que va del punto a al punto b."""
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))


def rotulo(ax, posicion, texto, tamano=9):
    """Texto de una transición, en cursiva y con fondo blanco para que se lea sobre las líneas."""
    ax.text(posicion[0], posicion[1], texto, ha="center", va="center", fontsize=tamano, style="italic",
            zorder=5, bbox=dict(facecolor="white", edgecolor="none", alpha=0.95, pad=1.0))


def flecha(ax, inicio, fin, texto="", curva=0.0, posicion_texto=None, estilo="-"):
    """Flecha entre dos puntos, con rótulo opcional en el medio o donde se indique."""
    ax.add_patch(FancyArrowPatch(inicio, fin, arrowstyle="-|>", mutation_scale=14, lw=1.3, color="black",
                                 linestyle=estilo, connectionstyle=f"arc3,rad={curva}", zorder=2))
    if texto:
        if posicion_texto is None:
            # Cima de la curva (arc3 la dobla hacia (dy, -dx)) y un poco más afuera
            mx, my = (inicio[0] + fin[0]) / 2.0, (inicio[1] + fin[1]) / 2.0
            dx, dy = fin[0] - inicio[0], fin[1] - inicio[1]
            largo = max(math.hypot(dx, dy), 1e-9)
            extra = 0.0 if curva == 0 else math.copysign(0.32, curva)
            posicion_texto = (mx + (0.5 * curva * largo + extra) * dy / largo,
                              my - (0.5 * curva * largo + extra) * dx / largo)
        rotulo(ax, posicion_texto, texto)


def transicion(ax, a, b, texto="", curva=0.0, posicion_texto=None, separacion=None):
    """
    Flecha de un estado a otro. Si hay flechas en los dos sentidos se curvan y
    salen un poco corridas para no encimarse.
    """
    base = angulo_entre(a, b)
    if separacion is None:
        separacion = 18.0
    # La flecha sale y llega por el mismo lado hacia el que se dobla (arc3 la
    # dobla a la derecha del sentido de avance si curva > 0)
    lado = 0.0 if curva == 0 else -math.copysign(separacion, curva)
    inicio = borde(a, base + lado)
    fin = borde(b, base + 180.0 - lado, extra=0.05)
    flecha(ax, inicio, fin, texto, curva, posicion_texto)


def bucle(ax, centro, texto, angulo=90.0, distancia_texto=1.45):
    """El agente se queda en el mismo estado."""
    inicio = borde(centro, angulo + 28.0)
    fin = borde(centro, angulo - 28.0, extra=0.05)
    ax.add_patch(FancyArrowPatch(inicio, fin, arrowstyle="-|>", mutation_scale=13, lw=1.2, color="black",
                                 connectionstyle="arc3,rad=-1.6", zorder=2))
    a = math.radians(angulo)
    rotulo(ax, (centro[0] + (RADIO + distancia_texto) * math.cos(a),
                centro[1] + (RADIO + distancia_texto) * math.sin(a)), texto)


def inicial(ax, centro, texto="inicio", angulo=180.0):
    """Flecha de entrada al estado inicial."""
    fin = borde(centro, angulo, extra=0.05)
    a = math.radians(angulo)
    inicio = (fin[0] + 1.1 * math.cos(a), fin[1] + 1.1 * math.sin(a))
    flecha(ax, inicio, fin)
    ax.text(inicio[0] + 0.25 * math.cos(a), inicio[1] + 0.25 * math.sin(a), texto, ha="center",
            va="center", fontsize=9)


def entidad(ax, x, y, texto, hacia):
    """Entidad del ambiente: recuadro punteado unido con una línea de puntos a lo que afecta."""
    ax.add_patch(FancyBboxPatch((x - 0.1, y - 0.25), 0.2, 0.5, boxstyle="round,pad=0.05",
                                facecolor="none", edgecolor="none"))
    ax.text(x, y, texto, ha="center", va="center", fontsize=8.5, zorder=5,
            bbox=dict(boxstyle="round,pad=0.35", facecolor="white", edgecolor="black",
                      linestyle=(0, (1, 1.5)), linewidth=1.0))
    ax.plot([x, hacia[0]], [y, hacia[1]], linestyle=(0, (1, 2)), color="black", linewidth=0.9, zorder=1)


def preparar(titulo, limites, ancho):
    """Figura en blanco con los límites dados (x0, x1, y0, y1)."""
    x0, x1, y0, y1 = limites
    alto = ancho * (y1 - y0) / (x1 - x0)
    figura, ax = plt.subplots(figsize=(ancho, alto))
    ax.set_xlim(x0, x1)
    ax.set_ylim(y0, y1)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(titulo, fontsize=14, fontweight="bold")
    return figura, ax


def guardar(figura, nombre):
    """Guarda la figura en figuras/automatas/."""
    os.makedirs(CARPETA, exist_ok=True)
    ruta = os.path.join(CARPETA, nombre)
    figura.savefig(ruta, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(figura)
    print("guardado:", os.path.relpath(ruta, RAIZ))


# ----------------------------------------------------------------------
# Anchoveta (cada anchoveta-agente, superindividuo de 1000 peces)
# ----------------------------------------------------------------------
def diagrama_anchoveta():
    """
    Autómata de la anchoveta. El estado se elige en cada paso por prioridad
    (Huir, Emigrar, Profundizar, Comer, Nadar); al terminar la alarma vuelve a
    Nadar y en el mismo paso puede pasar a Comer o Profundizar.
    """
    figura, ax = preparar("Anchoveta", (-1.6, 17.0, -3.0, 10.4), 11.0)

    nadar = estado(ax, 4.0, 5.0, "Nadar")
    comer = estado(ax, 8.0, 8.2, "Comer")
    profundizar = estado(ax, 8.0, 1.8, "Profun-\ndizar")
    huir = estado(ax, 12.2, 5.0, "Huir")
    capturada = estado(ax, 15.6, 8.2, "Capturada", final=True)
    emigrar = estado(ax, 4.0, -1.4, "Emigrar")
    fuera = estado(ax, 0.2, -1.4, "Fuera\nde la caja")

    inicial(ax, nadar, angulo=150.0)

    transicion(ax, nadar, comer, "Plancton", curva=0.2)
    transicion(ax, comer, nadar, "Sin plancton", curva=0.2)
    transicion(ax, nadar, profundizar, "Agua cálida", curva=-0.2)
    transicion(ax, profundizar, nadar, "Agua fría", curva=-0.2)
    transicion(ax, comer, profundizar, "Agua cálida", posicion_texto=(8.0, 5.0))

    transicion(ax, nadar, huir, "Ataque", curva=0.12, posicion_texto=(10.2, 4.25))
    transicion(ax, huir, nadar, "Olvida (1 s)", curva=0.12, posicion_texto=(10.0, 5.75))
    transicion(ax, comer, huir, "Ataque")
    transicion(ax, profundizar, huir, "Ataque")
    transicion(ax, huir, capturada, "1000 capturas")

    transicion(ax, profundizar, emigrar, "12 h sin\nagua fría", posicion_texto=(6.7, -0.3))
    transicion(ax, emigrar, fuera, "Cruza la costa", posicion_texto=(2.1, -2.45))
    transicion(ax, fuera, nadar, "Vuelve el\nagua fría", curva=-0.25, posicion_texto=(1.1, 2.6))

    entidad(ax, 15.6, 4.2, "Aves", (13.05, 4.85))
    entidad(ax, 14.4, 2.4, "Vecinas en alarma", (12.6, 4.25))

    guardar(figura, "anchoveta.png")


# ----------------------------------------------------------------------
# Aves: un diagrama por especie (mismo autómata, distinto alcance y salida)
# ----------------------------------------------------------------------
def diagrama_ave(nombre, archivo, buceo_maximo, tiempo_buceo, salida, memoria):
    """
    Autómata de una especie de ave. Guanay y piquero tienen los mismos estados
    (Aves.paso); cambian el alcance de buceo y la regla con que salen de la isla.
    """
    figura, ax = preparar(nombre, (-1.6, 16.4, -1.0, 12.4), 11.0)

    buscar = estado(ax, 3.0, 5.0, "Buscar")
    reclutar = estado(ax, 3.0, 0.6, "Reclutar")
    zambullirse = estado(ax, 8.0, 1.6, "Zambu-\nllirse")
    volver = estado(ax, 13.0, 5.0, "Volver")
    descansar = estado(ax, 8.0, 9.0, "Descansar")
    muerta = estado(ax, 3.0, 9.6, "Muerta", final=True)

    inicial(ax, buscar, "inicio\n7:00", angulo=215.0)

    transicion(ax, buscar, zambullirse, f"Ve peces\na ≤ {buceo_maximo} m", curva=0.2,
               posicion_texto=(4.9, 2.4))
    transicion(ax, zambullirse, buscar, f"Sale\n(≤ {tiempo_buceo} s)", curva=0.2, posicion_texto=(6.6, 3.7))
    transicion(ax, buscar, reclutar, "Ve a otra\nzambullirse", curva=0.2)
    transicion(ax, reclutar, buscar, "La pierde", curva=0.2)
    transicion(ax, reclutar, zambullirse, "Ve peces", posicion_texto=(5.5, 0.55))

    transicion(ax, buscar, volver, "Anochece", posicion_texto=(10.3, 5.0))
    transicion(ax, zambullirse, volver, "Buche lleno")
    transicion(ax, volver, descansar, "Llega a la isla", posicion_texto=(11.6, 7.6))
    transicion(ax, descansar, buscar, salida, posicion_texto=(6.4, 6.6))
    transicion(ax, buscar, muerta, "Sin energía")

    entidad(ax, 5.8, 11.7, memoria, (5.6, 7.2))
    entidad(ax, 12.4, 0.4, "Anchovetas", (9.0, 1.6))

    guardar(figura, archivo)


if __name__ == "__main__":
    diagrama_anchoveta()
    diagrama_ave("Guanay", "guanay.png", 32, 40, "Sigue la balsa", "Balsa de la colonia")
    diagrama_ave("Piquero", "piquero.png", 10, 10, "Vuelve a su sitio", "Su último sitio\ncon peces")
