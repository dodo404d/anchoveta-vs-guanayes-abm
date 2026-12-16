"""
Fase 8: diagramas de estados de los agentes (anchoveta y aves), en blanco y negro.

Siguen la notación del diagrama de estados del macrófago de Segovia-Juárez et al.
(2004, Fig. 4):
    - círculo = estado del agente;
    - flecha que entra desde fuera = estado inicial;
    - doble círculo = estado final (absorbente: el agente ya no sale de él);
    - flecha rotulada = transición, con la condición que la activa;
    - bucle = el agente sigue en el mismo estado;
    - recuadro redondeado con línea punteada = entidad del ambiente que interviene;
    - recuadro de línea discontinua = grupo de estados que comparten una transición.

Los estados y las condiciones salen del código:
    anchoveta  Cardumen.decidir_estados, contar_sin_refugio, _respetar_limites,
               regresar y capturar_pez (codigo/modelo/anchoveta.py) y
               Simulacion.regreso (codigo/modelo/simulacion.py)
    aves       Aves.paso, _bucear, _salir y _llegar (codigo/modelo/aves.py)
La explicación de cada símbolo está en docs/AUTOMATAS.md.

Ejecutar desde la raíz del proyecto:
    python codigo/automatas/dibujar_automatas.py
Guarda figuras/automatas/anchoveta.png y figuras/automatas/aves.png.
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
    tamano = 8.0 if max(len(linea) for linea in texto.split("\n")) > 9 else 9.5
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


def recuadro(ax, x0, y0, x1, y1, texto, posicion="arriba"):
    """Grupo de estados (línea discontinua) con su nombre."""
    ax.add_patch(FancyBboxPatch((x0, y0), x1 - x0, y1 - y0, boxstyle="round,pad=0.1,rounding_size=0.3",
                                facecolor="none", edgecolor="black", linestyle=(0, (5, 3)), linewidth=1.0,
                                zorder=1))
    y = y1 - 0.3 if posicion == "arriba" else y0 + 0.3
    ax.text(x0 + 0.2, y, texto, ha="left", va="center", fontsize=8.5)


def leyenda(ax, x, y, lineas):
    """Recuadro con el significado de cada entrada."""
    ax.text(x, y, "\n".join(lineas), ha="left", va="top", fontsize=8.3, family="monospace",
            bbox=dict(facecolor="white", edgecolor="black", linewidth=0.8, pad=5))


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
    Autómata de la anchoveta. En cada paso se elige el estado por prioridad:
    HUIR (a), EMIGRAR (e), PROFUNDIZAR (c), COMER (p) y NADAR. Dentro del
    recuadro "sin alarma" todas las flechas llevan además ¬a·¬e.
    """
    figura, ax = preparar("Autómata de la anchoveta (cada anchoveta-agente)", (-1.2, 17.2, -2.2, 12.2), 13.5)

    recuadro(ax, -0.4, 0.6, 12.6, 10.6, "dentro de la caja")
    recuadro(ax, 0.2, 1.3, 7.6, 9.6, "sin alarma (todas llevan además ¬a · ¬e)")

    nadar = estado(ax, 1.8, 3.6, "Nadar")
    comer = estado(ax, 6.0, 3.6, "Comer")
    profundizar = estado(ax, 3.9, 6.9, "Profun-\ndizar")
    huir = estado(ax, 10.4, 8.1, "Huir")
    emigrar = estado(ax, 10.4, 3.2, "Emigrar")
    afuera = estado(ax, 15.3, 3.2, "Afuera\n(costa)")
    agotada = estado(ax, 15.3, 9.1, "Agotada", final=True)

    inicial(ax, nadar, angulo=165.0)

    # Entre los tres estados sin alarma
    transicion(ax, nadar, comer, "¬c · p", curva=0.25)
    transicion(ax, comer, nadar, "¬c · ¬p", curva=0.25, posicion_texto=(3.9, 4.25))
    transicion(ax, nadar, profundizar, "c", curva=0.3, posicion_texto=(3.25, 5.25))
    transicion(ax, profundizar, nadar, "¬c · ¬p", curva=0.3)
    transicion(ax, comer, profundizar, "c", curva=0.3)
    transicion(ax, profundizar, comer, "¬c · p", curva=0.3, posicion_texto=(4.7, 5.3))
    bucle(ax, nadar, "¬c · ¬p", angulo=240.0, distancia_texto=0.9)
    bucle(ax, comer, "¬c · p", angulo=290.0, distancia_texto=1.0)
    bucle(ax, profundizar, "c", angulo=90.0, distancia_texto=0.95)

    # Alarma: desde cualquier estado sin alarma, y de vuelta según c y p
    flecha(ax, (7.6, 7.9), borde(huir, 190.0, extra=0.05), "a", curva=-0.1, posicion_texto=(8.6, 8.15))
    flecha(ax, borde(huir, 215.0), (7.6, 6.9), "¬a · ¬e\n(según c y p)", curva=-0.15,
           posicion_texto=(8.9, 6.55))
    bucle(ax, huir, "a", angulo=90.0, distancia_texto=0.9)

    # Emigrar: la memoria e (un día de luz sin refugio) pasa de 0 a 1
    flecha(ax, (7.6, 4.6), borde(emigrar, 165.0, extra=0.05), "¬a · e", curva=0.0, posicion_texto=(8.6, 4.45))
    transicion(ax, emigrar, huir, "a", curva=0.25)
    transicion(ax, huir, emigrar, "¬a · e", curva=0.25)
    bucle(ax, emigrar, "¬a · e · ¬b", angulo=300.0, distancia_texto=0.75)
    transicion(ax, emigrar, afuera, "b")

    # Fuera de la caja hasta que vuelve a haber agua apta y le toca el turno
    bucle(ax, afuera, "¬r", angulo=0.0, distancia_texto=0.75)
    flecha(ax, borde(afuera, 250.0), borde(nadar, 270.0, extra=0.05), "r (entra por la costa)",
           curva=-0.3, posicion_texto=(8.0, 1.1))

    # Capturas: la última anchoveta del superindividuo saca al agente del modelo
    flecha(ax, (12.6, 9.3), borde(agotada, 185.0, extra=0.05), "n = 0", posicion_texto=(13.4, 9.55))
    bucle(ax, agotada, "cualquiera", angulo=0.0, distancia_texto=1.25)

    # Entidades del ambiente
    entidad(ax, 12.2, 11.45, "ave zambulléndose\na < 4 m, o 1 de 7 vecinas en alarma", (10.75, 8.95))
    entidad(ax, 5.2, 11.45, "agua ≥ 19 °C (de día)", (4.35, 7.65))
    entidad(ax, 9.0, 1.9, "plancton de la celda", (6.65, 3.05))
    entidad(ax, 14.0, 5.0, "costa (x = 0)", (13.1, 3.25))
    entidad(ax, 15.3, 11.45, "aves (capturas)", (15.3, 10.1))

    leyenda(ax, -1.0, 0.25, [
        "a = recuerda una amenaza (la vio o se la contagió una vecina; dura 10 pasos)",
        "e = ya decidió emigrar (contador de luz sin refugio ≥ 12 h; no se borra)",
        "c = de día y el agua donde está tiene 19 °C o más (20 °C − 1 °C de anticipación)",
        "p = plancton de su celda ≥ 0.2      b = cruzó el borde de la costa (x < 0)",
        "r = hay una capa apta de 10 m y es el turno de su cardumen (uno cada 5 min)",
        "n = anchovetas que quedan en el superindividuo (empieza en 1000)     ¬x = no se cumple x",
    ])
    guardar(figura, "anchoveta.png")


# ----------------------------------------------------------------------
# Aves guaneras (guanay y piquero comparten el autómata)
# ----------------------------------------------------------------------
def diagrama_aves():
    """
    Autómata de cada ave. Guanay y piquero tienen los mismos estados; cambian
    los números del buceo y la regla de salida al dejar la isla.
    """
    figura, ax = preparar("Autómata de las aves (guanay y piquero)", (-1.6, 17.6, -3.3, 12.2), 13.5)

    recuadro(ax, -0.6, 0.0, 13.8, 10.9, "vivas (energía > 0)")

    buscar = estado(ax, 2.3, 7.0, "Buscar")
    reclutar = estado(ax, 2.3, 2.4, "Reclutar")
    zambullirse = estado(ax, 7.4, 2.0, "Zambu-\nllirse")
    volver = estado(ax, 12.0, 5.6, "Volver")
    descansar = estado(ax, 7.4, 8.9, "Descansar")
    muerta = estado(ax, 15.9, 2.0, "Muerta", final=True)

    inicial(ax, buscar, "inicio\n(salen de\nla isla)", angulo=215.0)

    # Buscar y reclutar
    transicion(ax, buscar, reclutar, "d · ¬ll · ¬v · s", curva=0.2)
    transicion(ax, reclutar, buscar, "d · ¬ll · ¬v · ¬s", curva=0.2, posicion_texto=(3.45, 4.75))
    bucle(ax, buscar, "d · ¬ll · (v · ¬z  +  ¬v · ¬s)", angulo=140.0, distancia_texto=1.0)
    bucle(ax, reclutar, "d · ¬ll · (v · ¬z  +  ¬v · s)", angulo=250.0, distancia_texto=0.95)

    # Encontrar peces a su alcance y zambullirse
    transicion(ax, buscar, zambullirse, "d · ¬ll · v · z", curva=0.2, posicion_texto=(4.75, 3.95))
    transicion(ax, reclutar, zambullirse, "d · ¬ll · v · z", curva=0.0, posicion_texto=(4.85, 1.85))
    bucle(ax, zambullirse, "¬f", angulo=270.0, distancia_texto=0.6)
    transicion(ax, zambullirse, buscar, "f · ¬ll", curva=0.2, posicion_texto=(5.95, 5.55))
    transicion(ax, zambullirse, volver, "f · ll", curva=0.1)

    # Volver a la isla de noche o con el buche lleno
    transicion(ax, buscar, volver, "¬d + ll", posicion_texto=(9.2, 6.15))
    transicion(ax, reclutar, volver, "¬d + ll", posicion_texto=(9.2, 4.45))
    bucle(ax, volver, "¬i", angulo=0.0, distancia_texto=0.55)
    transicion(ax, volver, descansar, "i  /  aprende del viaje", posicion_texto=(10.9, 7.75))

    # Descansar y volver a salir con la regla de su especie
    bucle(ax, descansar, "¬r + ¬d", angulo=90.0, distancia_texto=0.8)
    transicion(ax, descansar, buscar, "r · d  /  sale con su regla", posicion_texto=(4.5, 8.55))

    # Energía en cero desde cualquier estado vivo
    flecha(ax, (13.8, 2.0), borde(muerta, 180.0, extra=0.05), "E = 0", posicion_texto=(14.5, 2.3))
    bucle(ax, muerta, "cualquiera", angulo=90.0, distancia_texto=0.8)

    # Entidades del ambiente
    entidad(ax, 0.9, 11.55, "anchovetas a < 40 m en el plano\ny a su profundidad de buceo", (2.0, 7.8))
    entidad(ax, 1.3, -0.75, "otra ave zambulléndose a < 150 m", (2.0, 1.6))
    entidad(ax, 15.6, 6.9, "reloj: amanecer 6:00,\natardecer 18:00", (12.85, 5.9))
    entidad(ax, 11.3, 11.55, "isla (radio 40 m) y balsa de guanayes", (8.1, 9.5))
    entidad(ax, 9.6, -0.75, "anchoveta a < 1 m: captura", (7.9, 1.25))

    leyenda(ax, -1.4, -1.35, [
        "d = es de día            ll = buche lleno (20 anchovetas)       E = energía",
        "v = ve anchovetas (a < 40 m en el plano y no más hondas que su buceo máximo)",
        "z = la anchoveta más cercana está a < 5 m en el plano (empieza el buceo)",
        "s = otra ave se zambulle a < 150 m (realce local)    i = llegó a la isla",
        "f = salió a la altura de vuelo (capturó, se le acabó el aire o no hay peces)",
        "r = terminó su descanso de 10 min en la isla                ¬x = no se cumple x",
        "sale con su regla: guanay → rumbo de la balsa; piquero → sitio de su último viaje con peces",
        "aprende del viaje: guanay con peces deja su rumbo en la balsa; piquero guarda o borra su sitio",
    ])
    guardar(figura, "aves.png")


if __name__ == "__main__":
    diagrama_anchoveta()
    diagrama_aves()
