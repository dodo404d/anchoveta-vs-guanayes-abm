"""
Visor 3D del modelo (fase 7): pygame + PyOpenGL para la escena, con puntos y
flechas (decisión V1), y Dear ImGui (imgui-bundle) para los paneles (decisión V2).

Muestra en vivo lo que las fases 2-5 midieron: el cardumen que se forma con
reglas locales, su fragmentación con la huida contagiada, la agregación de aves
por realce local y el hundimiento del cardumen en El Niño. El visor solo lee el
estado de la simulación (codigo/modelo/simulacion.py); no cambia ninguna regla.

Qué se ve:
  - zonas del agua como bloques semitransparentes: agua más caliente que la
    temperatura máxima de la anchoveta (naranja, solo si existe), agua apta,
    fría y con oxígeno (celeste), y agua sin oxígeno bajo la oxiclina (rojo,
    solo si la oxiclina queda sobre el fondo); el fondo marino real (61 m);
  - isla con una regla de buceo máximo: 10 m (piquero) y 32 m (guanay);
  - anchovetas como flechas, con color por estado, y un halo alrededor de cada
    grupo de anchovetas con una línea vertical que marca su profundidad;
  - aves como puntos, con color por estado y una estela de sus últimos segundos;
    una línea tenue une a cada ave que recluta con el ave zambulléndose que sigue;
  - color del cielo según la hora.

Paneles:
  - arriba a la izquierda, el estado: tiempo, anchovetas, grupos, aves y bandadas;
  - arriba al centro, el reloj con los saltos en el tiempo (sin simular);
  - abajo a la izquierda, la leyenda con la fracción de agentes en cada estado y
    las tres zonas del agua (profundidad, temperatura, oxígeno y anchovetas);
  - a la derecha, los controles y cuatro gráficas en el tiempo; al pasar el mouse
    por una gráfica aparece una lectura fija de ese momento.

Teclas (atajos de los botones): espacio pausa, R reinicia, + / - velocidad,
1 / 2 / 3 escenario, E realce local, C contagio, T recorre los grupos,
F captura, F11 pantalla completa, Esc sale.
Con el mouse: arrastrar sobre la escena para girar la cámara, clic derecho
arrastrando para desplazarla, rueda para acercar y clic sobre un halo o un ave
para que la cámara lo siga. Las flechas también desplazan la cámara (izquierda,
derecha, arriba y abajo en la pantalla) e Inicio la devuelve al centro.

Uso (desde codigo/visor/):
  python visor.py
  python visor.py --pantalla 1                          (segundo monitor)
  python visor.py --escenario nino_fuerte --aves 60 --semilla 3
  python visor.py --captura ../../figuras/visor/normal.png --minutos 5
  python visor.py --migracion                           (empieza como el botón Migración a la costa)
"""

import argparse
import math
import os
import sys
import time

import imgui_bundle
import numpy as np
import pygame
from imgui_bundle import imgui, implot
from imgui_bundle.python_backends.pygame_backend import PygameRenderer
from OpenGL.GL import (GL_BLEND, GL_COLOR_ARRAY, GL_COLOR_BUFFER_BIT, GL_DEPTH_BUFFER_BIT, GL_DEPTH_TEST,
                       GL_FLOAT, GL_LINE_LOOP, GL_LINE_STRIP, GL_LINES, GL_TRIANGLES, GL_MODELVIEW, GL_MODELVIEW_MATRIX,
                       GL_ONE_MINUS_SRC_ALPHA, GL_COMPILE, GL_POINT_SMOOTH, GL_POINTS, GL_PROJECTION,
                       GL_PROJECTION_MATRIX, GL_QUADS, GL_RGB, GL_SRC_ALPHA, GL_TRIANGLE_FAN,
                       GL_UNSIGNED_BYTE, GL_VERTEX_ARRAY, GL_VIEWPORT, glBegin, glBlendFunc, glClear,
                       glClearColor, glColor3f, glColor4f, glColorPointer, glDepthMask,
                       glDisableClientState, glDrawArrays, glEnable, glEnableClientState, glEnd,
                       glCallList, glEndList, glGenLists, glGetDoublev, glGetIntegerv, glNewList, glLineWidth, glLoadIdentity, glMatrixMode, glPointSize,
                       glReadPixels, glVertex3f, glVertexPointer, glViewport)
from OpenGL.GLU import gluLookAt, gluPerspective, gluProject
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "modelo"))

import parametros as P                                 # noqa: E402
from anchoveta import COMER, EMIGRAR, HUIR, NADAR, PROFUNDIZAR  # noqa: E402
from aves import BUSCAR, DESCANSAR, MUERTA, RECLUTAR, VOLVER, ZAMBULLIRSE  # noqa: E402
from simulacion import Simulacion                      # noqa: E402

import formas                                          # noqa: E402

# Tamaño de la ventana (cambia al maximizarla o estirarla) y ancho del panel lateral
ANCHO, ALTO = 1600, 900
ANCHO_PANEL = 350          # panel derecho: controles y gráficas
ANCHO_IZQUIERDA = 330      # columna izquierda: estado y leyenda (se puede ocultar)
ALTO_GRAFICA = 200         # alto de cada gráfica; si no caben, aparece una barra para desplazarlas
CARPETA_CAPTURAS = os.path.normpath(os.path.join(AQUI, "..", "..", "figuras", "visor"))

# Solo visual: largo de las flechas, distancia para unir anchovetas en un grupo
# dibujado con halo, y estela de las aves (una muestra cada 5 pasos, 20 muestras = 10 s)
LARGO_FLECHA = (1.5, 6.0)
DISTANCIA_GRUPO_HALO = 5.0
MINIMO_GRUPO_HALO = 5
PASOS_ENTRE_MUESTRAS_ESTELA = 5
MUESTRAS_ESTELA = 20
PASOS_ENTRE_MUESTRAS_GRAFICA = 10      # una muestra por segundo simulado
HORAS_INICIO = (("07:00", 7.0), ("17:45", 17.75))
VISTA_INICIAL = (math.radians(35), math.radians(18), 900.0)     # giro, inclinación, distancia
# Cambio de El Niño en vivo: la intensidad avanza 0.005 por paso, así que pasar de
# normal a fuerte toma 200 pasos (20 s simulados). Es solo para la demostración:
# El Niño real se instala en meses y los experimentos usan escenarios fijos.
CAMBIO_NINO_POR_PASO = 0.005
INTENSIDAD_ESCENARIO = {"normal": 0.0, "nino_moderado": 0.5, "nino_fuerte": 1.0}
# Paso del deslizador de El Niño
PASO_INTENSIDAD = 0.025
# "Ventana del guanay": El Niño justo antes del moderado, cuando el agua de 19 °C
# o más (la que el cardumen evita por el margen térmico, A9) llega a ~34 m y el
# cardumen queda a ~32 m, al alcance del guanay (bucea hasta
# 32 m) y fuera del piquero (10 m). En 30 min de día, 4 semillas: guanay 19.4
# capturas por ave, piquero 4.8 (en año normal, ~38 y ~40) [derivado de corridas
# del modelo, docs/AVANCE.md]
INTENSIDAD_VENTANA_GUANAY = 0.475
# El agua que la anchoveta evita de día: desde su máximo menos la anticipación (19 °C, A9)
TEMPERATURA_EVITADA = P.ANCHOVETA["temperatura_maxima"] - P.ANCHOVETA["anticipacion_temperatura"]
COLOR_VENTANA_GUANAY = (0.85, 0.62, 0.10)
# Botón "Migración a la costa": salta hasta 10 s de luz antes de que la anchoveta se vaya
MARGEN_MIGRACION = 10.0          # [s]
# Saltos en el tiempo: adelantan el reloj del día sin simular (texto, horas)
SALTOS = (("+30 min", 0.5), ("+1 h", 1.0), ("+3 h", 3.0), ("+6 h", 6.0))
COLOR_MARCA_NINO = (200, 160, 255)
COLOR_MARCA_SALTO = (230, 230, 230)

NOMBRE_ESCENARIO = {"normal": "Año normal", "nino_moderado": "El Niño moderado", "nino_fuerte": "El Niño fuerte"}
COLOR_PEZ = {NADAR: (0.75, 0.85, 1.00), COMER: (0.30, 0.95, 0.40),
             PROFUNDIZAR: (1.00, 0.60, 0.10), HUIR: (1.00, 0.15, 0.15), EMIGRAR: (0.80, 0.45, 1.00)}
COLOR_FONDO_MARINO = (0.42, 0.36, 0.27)
COLOR_AVE = {BUSCAR: (1.00, 1.00, 1.00), RECLUTAR: (1.00, 0.95, 0.20), ZAMBULLIRSE: (1.00, 0.20, 0.90),
             VOLVER: (0.55, 0.55, 0.55), DESCANSAR: (0.35, 0.35, 0.35), MUERTA: (0.0, 0.0, 0.0)}
COLOR_CALIENTE = (1.00, 0.55, 0.10)
COLOR_SIN_OXIGENO = (0.90, 0.15, 0.15)
COLOR_HALO = (0.55, 0.95, 1.00)
# Las aves se dibujan 8 veces más grandes que en la realidad (~0.75 m) para que
# se vean en el volumen de 600 m; las formas simples miden 1 m de diámetro.
ESCALA_AVE = 8.0
# Los modelos de Blender son más delgados que las formas simples: se agrandan un
# poco más y se aclaran, porque el plumaje del guanay es casi negro [solo visual]
ESCALA_MODELO = 12.0
ACLARAR_MODELO = 0.15
# Inclinación del ave al zambullirse (nariz abajo) y al subir [solo visual]
CABECEO_BUCEO = -1.2
CABECEO_SUBIDA = 1.2
COLOR_BALSA = (0.35, 0.55, 1.00)       # rumbo que indica la balsa de los guanayes
COLOR_SITIO = (0.30, 1.00, 0.85)       # sitio que recuerda cada piquero
COLOR_APTA = (0.30, 0.80, 1.00)
COLOR_SEGUIDO = (1.00, 0.85, 0.20)
COLOR_SEGUIDO_RGB = (255, 217, 51)
# Ayuda breve de los botones (aparece al pasar el mouse)
AYUDA = {
    "Realce local": ["Regla de las aves: un ave que ve a otra zambulléndose (radio social de"
                " 150 m) vuela hacia ella. Sin esta regla cada ave busca peces sola."],
    "Aprendizaje": ["Regla de salida de cada especie (Weimerskirch et al. 2010). Guanay: sale con"
                    " el rumbo de los guanayes que volvieron con peces (balsa de la colonia)."
                    " Piquero: vuelve al sitio de su último viaje con peces. Sin esta regla,"
                    " salen al azar."],
    "Contagio": ["Regla de las anchovetas: una anchoveta huye si alguna de sus 7 vecinas"
                " más cercanas está huyendo, aunque ella no haya visto al ave. Sin "
                "contagio solo huye la que ve al ave."],
    "07:00": ["Empieza de día: las aves pescan y la anchoveta se queda bajo el agua caliente."],
    "17:45": ["Empieza al atardecer: a las 18:00 las aves vuelven a la isla y la "
                "anchoveta sube de noche (no evita el calor de noche)."],
    "Bloques": ["Zonas del agua: caliente (naranja), apta (celeste) y sin oxígeno (rojo)."],
    "Halos": ["Anillos alrededor de cada grupo de anchovetas (agentes a menos de 5 m)."],
    "Estelas": ["Recorrido de cada ave en los últimos 10 s."],
    "Captura": ["Guarda la ventana como PNG en figuras/visor/."],
    "Vista general": ["Vuelve a la cámara del inicio. Clic sobre un halo o un ave para seguirlo."],
    "+5 min": ["Simula 5 minutos completos, paso a paso, sin dibujar cada uno."],
    "+30 min": ["Adelanta el reloj sin simular: cambian la hora (día o noche) y el plancton. "
                "Después los peces y las aves reaccionan a la nueva hora."],
    "+1 h": ["Adelanta el reloj 1 h sin simular. La energía y las capturas no cambian "
             "durante el salto."],
    "+3 h": ["Adelanta el reloj 3 h sin simular, por ejemplo de 07:00 a 10:00 o de "
             "17:00 a 20:00 (noche)."],
    "+6 h": ["Adelanta el reloj 6 h sin simular, por ejemplo de 07:00 a 13:00 o de "
             "13:00 a 19:00 (noche)."],
}

# Qué significa cada gráfica (aparece al pasar el mouse sobre ella)
SIGNIFICADO = {
    "profundidad": ["Profundidad media de todas las anchovetas.",
                    "Bajo 32 m ni el guanay las alcanza."],
    "capturas": ["Anchovetas-agente capturadas en promedio",
                 "por ave (1 agente = 1000 anchovetas)."],
    "energia": ["Reserva media de las aves vivas (1 = al",
                "inicio). Baja al volar y bucear sin comer."],
    "polarizacion": ["0: cada anchoveta nada hacia un lado;",
                     "1: todas nadan en la misma dirección."],
}


# Colores de la interfaz (RGB de 0 a 255)
TEXTO = (230, 235, 240)
COLOR_ACENTO_RGB = (90, 205, 240)
TEXTO_SUAVE = (150, 160, 175)

# Íconos de Font Awesome 6 (letra incluida en imgui-bundle), mezclados con Roboto
ICONO = {
    "controles": "\uf1de", "simulacion": "\uf04b", "seguir": "\uf04b", "pausa": "\uf04c",
    "reiniciar": "\uf2ea", "avanzar": "\uf050", "dia": "\uf185", "noche": "\uf186",
    "nino": "\uf769", "reglas": "\uf1e0", "vista": "\uf06e", "graficas": "\uf201",
    "anchoveta": "\uf578", "ave": "\uf520", "agua": "\uf773", "estado": "\uf624",
    "general": "\uf065", "agentes": "\uf0c0", "captura": "\uf030", "ocultar": "\uf100", "mostrar": "\uf101",
    "plegar": "\uf077", "desplegar": "\uf078",
}


def a_gl(x, y, z):
    """Del sistema del modelo (z hacia arriba) al de OpenGL (Y hacia arriba)."""
    return x, z, -y


def arreglo_gl(posiciones):
    """Lo mismo que a_gl para un arreglo (n, 3), en float32 para OpenGL."""
    return np.column_stack([posiciones[:, 0], posiciones[:, 2], -posiciones[:, 1]]).astype(np.float32)


def color_cielo(hora):
    """Color de fondo según la hora: día, atardecer o amanecer de media hora, y noche."""
    dia = (0.10, 0.17, 0.28)
    noche = (0.01, 0.015, 0.04)
    amanecer = P.CICLO_DIA["hora_amanecer"]
    atardecer = amanecer + P.CICLO_DIA["horas_de_luz"]
    if amanecer + 0.5 <= hora < atardecer - 0.5:
        luz = 1.0
    elif atardecer - 0.5 <= hora < atardecer + 0.5:
        luz = (atardecer + 0.5 - hora)
    elif amanecer - 0.5 <= hora < amanecer + 0.5:
        luz = (hora - amanecer + 0.5)
    else:
        luz = 0.0
    return tuple(n + luz * (d - n) for d, n in zip(dia, noche))


# ----------------------------------------------------------------------
# Registro de las métricas en el tiempo (para las gráficas del panel)
# ----------------------------------------------------------------------
class Historial:
    """Series de tiempo de la simulación, una muestra por segundo simulado."""

    def __init__(self):
        self.minutos = []
        self.horas = []
        self.marcas = []          # (minuto, texto, color): cambios de El Niño y saltos en el tiempo
        self.profundidad = []
        self.capturas_guanay = []
        self.capturas_piquero = []
        self.energia = []
        self.polarizacion = []

    def registrar(self, sim):
        """Agrega una muestra con el estado actual de la simulación."""
        aves = sim.aves
        vivas = aves.estados != MUERTA
        por_especie = sim.capturas_por_especie()
        self.minutos.append(sim.tiempo / 60.0)
        self.horas.append(sim.ambiente.hora_del_dia())
        self.profundidad.append(sim.profundidad_media())
        self.capturas_guanay.append(por_especie["guanay"])
        self.capturas_piquero.append(por_especie["piquero"])
        self.energia.append(float(aves.energia[vivas].mean()) if np.any(vivas) else 0.0)
        self.polarizacion.append(sim.polarizacion_media())


# ----------------------------------------------------------------------
# Interfaz: tema, letras y piezas de Dear ImGui
# ----------------------------------------------------------------------
FUENTES = {}
BANDERAS_PANEL = (imgui.WindowFlags_.no_move | imgui.WindowFlags_.no_resize | imgui.WindowFlags_.no_collapse |
                  imgui.WindowFlags_.no_title_bar | imgui.WindowFlags_.no_saved_settings)
BANDERAS_FLOTANTE = (BANDERAS_PANEL | imgui.WindowFlags_.always_auto_resize |
                     imgui.WindowFlags_.no_focus_on_appearing | imgui.WindowFlags_.no_scrollbar)


def c4(color, alfa=1.0):
    """Color de ImGui a partir de un RGB de 0 a 1 o de 0 a 255."""
    escala = 255.0 if max(color[:3]) > 1.0 else 1.0
    return imgui.ImVec4(color[0] / escala, color[1] / escala, color[2] / escala, alfa)


def u32(color, alfa=1.0):
    """Color empaquetado para la lista de dibujo de ImGui."""
    return imgui.color_convert_float4_to_u32(c4(color, alfa))


def iniciar_imgui():
    """Crea los contextos de ImGui e ImPlot, carga las letras y aplica el tema."""
    imgui.create_context()
    implot.create_context()
    io = imgui.get_io()
    io.set_ini_filename("")          # no guarda imgui.ini en la carpeta donde se ejecuta
    carpeta = os.path.join(os.path.dirname(imgui_bundle.__file__), "assets", "fonts", "Roboto")
    iconos = os.path.join(os.path.dirname(imgui_bundle.__file__), "assets", "fonts",
                          "Font_Awesome_6_Free-Solid-900.otf")
    for nombre, archivo in (("normal", "Roboto-Regular.ttf"), ("negrita", "Roboto-Bold.ttf")):
        FUENTES[nombre] = io.fonts.add_font_from_file_ttf(os.path.join(carpeta, archivo), 15.0)
        # Los íconos se mezclan en la misma letra, un poco más chicos y bajados 1 px
        mezcla = imgui.ImFontConfig()
        mezcla.merge_mode = True
        mezcla.glyph_offset = imgui.ImVec2(0, 1)
        io.fonts.add_font_from_file_ttf(iconos, 13.0, mezcla)
    aplicar_tema()
    return PygameRenderer()


def aplicar_tema():
    """Tema oscuro azul marino con acento celeste, esquinas redondeadas y más aire."""
    estilo = imgui.get_style()
    estilo.window_rounding = 10.0
    estilo.child_rounding = 8.0
    estilo.frame_rounding = 6.0
    estilo.grab_rounding = 6.0
    estilo.popup_rounding = 6.0
    estilo.window_padding = imgui.ImVec2(14, 12)
    estilo.frame_padding = imgui.ImVec2(8, 5)
    estilo.item_spacing = imgui.ImVec2(7, 6)
    estilo.window_border_size = 1.0
    estilo.frame_border_size = 0.0
    estilo.grab_min_size = 14.0
    colores = {
        imgui.Col_.window_bg: (0.055, 0.075, 0.125, 0.97),
        imgui.Col_.popup_bg: (0.07, 0.09, 0.15, 0.98),
        imgui.Col_.border: (0.20, 0.28, 0.42, 0.60),
        imgui.Col_.text: (0.90, 0.93, 0.97, 1.0),
        imgui.Col_.text_disabled: (0.55, 0.60, 0.68, 1.0),
        imgui.Col_.frame_bg: (0.11, 0.15, 0.23, 1.0),
        imgui.Col_.frame_bg_hovered: (0.15, 0.21, 0.32, 1.0),
        imgui.Col_.frame_bg_active: (0.18, 0.26, 0.40, 1.0),
        imgui.Col_.button: (0.13, 0.18, 0.28, 1.0),
        imgui.Col_.button_hovered: (0.19, 0.27, 0.42, 1.0),
        imgui.Col_.button_active: (0.13, 0.55, 0.75, 1.0),
        imgui.Col_.slider_grab: (0.35, 0.80, 0.95, 1.0),
        imgui.Col_.slider_grab_active: (0.55, 0.90, 1.00, 1.0),
        imgui.Col_.separator: (0.20, 0.28, 0.42, 0.60),
        imgui.Col_.table_row_bg: (0.0, 0.0, 0.0, 0.0),
        imgui.Col_.table_border_light: (0.20, 0.28, 0.42, 0.40),
        imgui.Col_.plot_histogram: (0.35, 0.80, 0.95, 1.0),
    }
    for clave, valor in colores.items():
        estilo.set_color_(clave, imgui.ImVec4(*valor))
    estilo_graficas = implot.get_style()
    if hasattr(estilo_graficas, "set_color_"):
        estilo_graficas.set_color_(implot.Col_.frame_bg, imgui.ImVec4(0.0, 0.0, 0.0, 0.0))
        estilo_graficas.set_color_(implot.Col_.plot_bg, imgui.ImVec4(0.03, 0.05, 0.09, 1.0))
        estilo_graficas.set_color_(implot.Col_.plot_border, imgui.ImVec4(0.20, 0.28, 0.42, 0.6))


def texto_suave(texto):
    """Texto secundario, en gris."""
    imgui.text_colored(c4(TEXTO_SUAVE), texto)


def encabezado(icono, titulo, subtitulo):
    """Título del panel con su ícono en el color de acento y un subtítulo gris."""
    imgui.push_font(FUENTES["negrita"], 18.0)
    imgui.text_colored(c4(COLOR_ACENTO_RGB), icono)
    imgui.same_line()
    imgui.text(titulo)
    imgui.pop_font()
    texto_suave(subtitulo)
    imgui.spacing()


def seccion_plegable(icono, texto, abierta_al_inicio=True):
    """
    Barra de sección con flecha para plegarla o desplegarla (empieza abierta).
    Devuelve True si está abierta; entonces hay que cerrar con fin_seccion().
    """
    imgui.spacing()
    imgui.push_font(FUENTES["negrita"], 13.0)
    imgui.push_style_color(imgui.Col_.text, c4(COLOR_ACENTO_RGB))
    imgui.push_style_color(imgui.Col_.header, imgui.ImVec4(0.09, 0.13, 0.21, 1.0))
    imgui.push_style_color(imgui.Col_.header_hovered, imgui.ImVec4(0.13, 0.19, 0.30, 1.0))
    imgui.push_style_color(imgui.Col_.header_active, imgui.ImVec4(0.15, 0.22, 0.34, 1.0))
    abierta = imgui.tree_node_ex(f"{icono}   {texto.upper()}##{texto}",
                                 (imgui.TreeNodeFlags_.default_open if abierta_al_inicio else 0) |
                                 imgui.TreeNodeFlags_.framed |
                                 imgui.TreeNodeFlags_.span_avail_width | imgui.TreeNodeFlags_.no_tree_push_on_open)
    imgui.pop_style_color(4)
    imgui.pop_font()
    if abierta:
        imgui.indent(4)
    return abierta


def borde_derecho():
    """Borde derecho del contenido de la ventana actual, en coordenadas de la ventana."""
    return imgui.get_window_width() - imgui.get_style().window_padding.x


def fin_seccion():
    """Cierra el contenido de una sección abierta con seccion_plegable."""
    imgui.unindent(4)


def ayuda(clave):
    """Ayuda breve del último control al pasar el mouse."""
    clave = "".join(letra for letra in clave if letra < "\ue000").strip()   # sin el ícono
    if clave in AYUDA:
        imgui.set_item_tooltip(" ".join(AYUDA[clave]))


def botones_opcion(opciones, activo):
    """
    Fila de botones del mismo ancho; activo(valor) dice cuáles se resaltan.
    Devuelve [valor] del botón presionado o None (una lista, porque el valor
    puede ser 0).
    """
    estilo = imgui.get_style()
    ancho = (imgui.get_content_region_avail().x - estilo.item_spacing.x * (len(opciones) - 1)) / len(opciones)
    elegido = None
    for k, (texto, valor) in enumerate(opciones):
        if k:
            imgui.same_line()
        resaltado = activo(valor)
        if resaltado:
            imgui.push_style_color(imgui.Col_.button, imgui.ImVec4(0.12, 0.48, 0.70, 1.0))
            imgui.push_style_color(imgui.Col_.button_hovered, imgui.ImVec4(0.16, 0.56, 0.80, 1.0))
        if imgui.button(f"{texto}##{texto}{k}", imgui.ImVec2(ancho, 0)):
            elegido = [valor]
        if resaltado:
            imgui.pop_style_color(2)
        ayuda(texto)
    return elegido


def barra(fraccion, color, texto="", ancho=-1, alto=8):
    """
    Barra que se llena según la fracción (0 a 1), del color dado; el texto va a
    su derecha para que se lea aunque la barra sea clara.
    """
    fraccion = min(max(fraccion, 0.0), 1.0)
    if ancho < 0:
        ancho = imgui.get_content_region_avail().x
    # Se dibuja a mano, centrada en la altura de la línea, para alinearla con el texto
    alto_linea = imgui.get_text_line_height()
    inicio = imgui.get_cursor_screen_pos()
    arriba = inicio.y + (alto_linea - alto) / 2
    lista = imgui.get_window_draw_list()
    lista.add_rect_filled(imgui.ImVec2(inicio.x, arriba), imgui.ImVec2(inicio.x + ancho, arriba + alto),
                          u32((0.10, 0.13, 0.20)), alto / 2)
    if fraccion > 0:
        lista.add_rect_filled(imgui.ImVec2(inicio.x, arriba), imgui.ImVec2(inicio.x + ancho * fraccion, arriba + alto),
                              u32(color, 0.85), alto / 2)
    imgui.dummy(imgui.ImVec2(ancho, alto_linea))
    if texto:
        imgui.same_line()
        imgui.text(texto)


def fila_leyenda(nombre, color, fraccion, detalle=None, existe=True):
    """Cuadrado de color, nombre y, si hay fracción, una barra con el porcentaje."""
    alfa = 1.0 if existe else 0.4
    imgui.begin_group()
    inicio = imgui.get_cursor_screen_pos()
    alto_linea = imgui.get_text_line_height()
    imgui.get_window_draw_list().add_rect_filled(imgui.ImVec2(inicio.x, inicio.y + 3),
                                                 imgui.ImVec2(inicio.x + 10, inicio.y + alto_linea - 2),
                                                 u32(color, alfa), 2.0)
    imgui.dummy(imgui.ImVec2(14, alto_linea))
    imgui.same_line()
    imgui.text_colored(c4(color, alfa), nombre)
    if fraccion is not None:
        # La barra y el porcentaje van pegados al borde derecho del panel
        imgui.same_line()
        # Posición absoluta: dentro de un grupo, same_line(x) se mide desde el grupo
        imgui.set_cursor_screen_pos(imgui.ImVec2(imgui.get_window_pos().x + borde_derecho() - 112,
                                                 imgui.get_cursor_screen_pos().y))
        barra(fraccion, color, f"{100 * fraccion:3.0f} %", 70, 8)
    imgui.end_group()
    if detalle:
        # El detalle aparece al pasar el mouse por la fila, para no llenar la columna
        imgui.set_item_tooltip(detalle)


def centrar_texto(texto, color):
    """Texto centrado en el ancho del panel."""
    ancho = imgui.calc_text_size(texto).x
    imgui.set_cursor_pos_x((imgui.get_window_width() - ancho) / 2)
    imgui.text_colored(color, texto)


def dibujar_reloj(hora, color, radio):
    """Reloj de agujas de 12 horas, centrado en el panel."""
    lista = imgui.get_window_draw_list()
    inicio = imgui.get_cursor_screen_pos()
    centro = imgui.ImVec2(imgui.get_window_pos().x + imgui.get_window_width() / 2, inicio.y + radio + 2)
    lista.add_circle_filled(centro, radio, u32((0.04, 0.06, 0.11), 1.0), 48)
    lista.add_circle(centro, radio, u32(color), 48, 2.5)
    for marca in range(12):
        a = 2 * math.pi * marca / 12
        largo = 8 if marca % 3 == 0 else 4
        externo = imgui.ImVec2(centro.x + (radio - 4) * math.sin(a), centro.y - (radio - 4) * math.cos(a))
        interno = imgui.ImVec2(centro.x + (radio - 4 - largo) * math.sin(a), centro.y - (radio - 4 - largo) * math.cos(a))
        lista.add_line(externo, interno, u32(TEXTO), 2.0 if marca % 3 == 0 else 1.0)
    minutos = (hora % 1.0) * 60.0
    for angulo, largo, grosor, tono in ((2 * math.pi * (hora % 12.0) / 12.0, radio * 0.5, 4.0, TEXTO),
                                        (2 * math.pi * minutos / 60.0, radio * 0.8, 2.5, color)):
        punta = imgui.ImVec2(centro.x + largo * math.sin(angulo), centro.y - largo * math.cos(angulo))
        lista.add_line(centro, punta, u32(tono), grosor)
    lista.add_circle_filled(centro, 4.0, u32(color))
    imgui.dummy(imgui.ImVec2(0, 2 * radio + 6))


def dibujar_malla_panel(lista, malla, color, centro, tamano, giro):
    """
    Dibuja una malla 3D en un panel de ImGui: la gira (rumbo = giro, vista un
    poco desde arriba), ordena las caras de atrás hacia adelante y pinta cada
    una con su brillo. Usa el color de la malla (modelo de Blender) o el dado.
    """
    r = np.array([[1, 0, 0], [0, math.cos(0.45), -math.sin(0.45)], [0, math.sin(0.45), math.cos(0.45)]]) \
        @ formas.rotacion(giro, 0.0)
    # Se centra en el centro de la caja que envuelve al modelo (no en su origen) y
    # se escala con su radio, que no cambia al girar: el modelo queda centrado y quieto
    vertices = malla.triangulos.reshape(-1, 3)
    centro_modelo = (vertices.min(axis=0) + vertices.max(axis=0)) / 2
    radio = max(np.linalg.norm(vertices - centro_modelo, axis=1).max(), 1e-9)
    puntos = (malla.triangulos - centro_modelo) @ r.T
    normales = malla.normales @ r.T
    escala = 0.5 * tamano / radio
    hacia_el_ojo = normales[:, 1] < 0.0            # el ojo mira desde -y
    brillo = malla.luz(normales)
    orden = np.argsort(-puntos[:, :, 1].mean(axis=1))
    for k in orden:
        if not hacia_el_ojo[k]:
            continue
        base = color if malla.colores is None else malla.colores[k]
        a, b, c = (imgui.ImVec2(centro.x + escala * p[0], centro.y - escala * p[2]) for p in puntos[k])
        lista.add_triangle_filled(a, b, c, u32(tuple(min(v * brillo[k], 1.0) for v in base)))


def estilo_linea(color, alfa=1.0, grosor=1.0, banderas=0):
    """Estilo de una línea de ImPlot."""
    spec = implot.Spec()
    spec.line_color = c4(color, alfa)
    spec.line_weight = grosor
    spec.flags = banderas
    return spec


# ----------------------------------------------------------------------
# Visor
# ----------------------------------------------------------------------
class Visor:
    """Ventana, cámara, dibujo 3D y panel de una simulación."""

    def __init__(self, args):
        self.args = args
        # Intensidad de El Niño: 0 normal, 0.5 moderado, 1 fuerte (los tres
        # escenarios son exactamente esos puntos de la interpolación)
        self.intensidad = INTENSIDAD_ESCENARIO[args.escenario]
        self.intensidad_objetivo = self.intensidad
        self.hora_inicio = P.CICLO_DIA["hora_inicial"]
        self.realce = not args.sin_realce
        self.aprendizaje = True                # regla de salida de cada especie
        self.formas = formas.formas_de_las_aves()   # .obj de Blender o forma simple
        self.forma_pez = formas.pez()
        self.contagio = not args.sin_contagio
        self.camara = list(VISTA_INICIAL)
        self.centro_camara = None              # se suaviza hacia el punto que se sigue
        self.pasos_por_cuadro = 1
        self.pausa = False
        # Lo que sigue la cámara: None (vista general), {"tipo": "grupo", "centro", "agentes"}
        # o {"tipo": "ave", "indice"}
        self.seguido = None
        self.indice_tecla_t = -1
        self.mostrar = {"bloques": True, "halos": True, "estelas": True}
        self.avance_objetivo = None            # tiempo [s] al que se quiere llegar con "Avanzar"
        self.cuadros_por_segundo = 0.0
        self.arrastrando_camara = False
        self.desplazando_camara = False        # clic derecho arrastrando
        self.desplazamiento = np.zeros(3)      # [m] corrimiento del punto que mira la cámara
        self.reloj_plegado = False
        self.presionado_en = None              # dónde se presionó el mouse sobre la escena
        self.matrices = None                   # matrices de la cámara del último cuadro
        self.lectura = None                    # lectura congelada de una gráfica
        self.valor_nino = self.intensidad      # valor del deslizador de El Niño
        self.intensidad_de_partida = self.intensidad
        self.columna_visible = True            # columna izquierda con el estado y la leyenda
        self.crear()

    # ------------------------------------------------------------------
    # Simulación
    # ------------------------------------------------------------------
    def escenario_exacto(self, intensidad):
        """Nombre del escenario fijo si la intensidad es 0, 0.5 o 1; si no, None."""
        for escenario, valor in INTENSIDAD_ESCENARIO.items():
            if abs(intensidad - valor) < 1e-9:
                return escenario
        return None

    def crear(self):
        """Crea la simulación con la intensidad y las opciones actuales."""
        # La hora de inicio se cambia solo en este proceso (el modelo la lee de parametros.py)
        P.CICLO_DIA["hora_inicial"] = self.hora_inicio
        self.intensidad = self.intensidad_objetivo
        self.intensidad_de_partida = self.intensidad
        # Con 0, 0.5 o 1 se usa el escenario fijo, igual que en los experimentos
        escenario = self.escenario_exacto(self.intensidad)
        self.sim = Simulacion(escenario or "normal", self.args.aves, semilla=self.args.semilla,
                              realce=self.realce, contagio=self.contagio, aprendizaje=self.aprendizaje,
                              intensidad=None if escenario else self.intensidad, inicio_habitable=True)
        self.isoterma = self.sim.ambiente.profundidad_isoterma(TEMPERATURA_EVITADA)
        self.historial = Historial()
        self.historial.registrar(self.sim)
        self.estela = np.repeat(self.sim.aves.posiciones[None, :, :], MUESTRAS_ESTELA, axis=0)
        self.pasos = 0
        self.avance_objetivo = None
        self.lectura = None
        self.grupos = []
        self.calcular_grupos()
        if self.seguido is not None and self.seguido["tipo"] == "grupo":
            self.fijar_seguimiento(None)

    def nombre_escenario(self):
        """Texto del escenario actual; durante un cambio en vivo, también el destino."""
        escenario = self.escenario_exacto(self.intensidad)
        texto = NOMBRE_ESCENARIO[escenario] if escenario else f"El Niño, intensidad {self.intensidad:.3g}"
        if abs(self.intensidad - self.intensidad_objetivo) > 1e-9:
            texto += f"  (cambiando a {self.intensidad_objetivo:.3g})"
        return texto

    def avanzar(self, pasos):
        """Avanza la simulación y guarda las muestras de la estela y de las gráficas."""
        for _ in range(pasos):
            self._acercar_intensidad()
            self.sim.paso()
            self.pasos += 1
            if self.pasos % PASOS_ENTRE_MUESTRAS_ESTELA == 0:
                self.estela = np.roll(self.estela, -1, axis=0)
                self.estela[-1] = self.sim.aves.posiciones
            if self.pasos % PASOS_ENTRE_MUESTRAS_GRAFICA == 0:
                self.historial.registrar(self.sim)
        self.calcular_grupos()
        self.actualizar_seguido()

    def _acercar_intensidad(self):
        """Un paso del cambio gradual de El Niño hacia la intensidad elegida."""
        diferencia = self.intensidad_objetivo - self.intensidad
        if abs(diferencia) < 1e-9:
            return
        self.intensidad += max(min(diferencia, CAMBIO_NINO_POR_PASO), -CAMBIO_NINO_POR_PASO)
        if abs(self.intensidad_objetivo - self.intensidad) < 1e-9:
            self.intensidad = self.intensidad_objetivo
        self.sim.ambiente.cambiar_intensidad(self.intensidad)
        self.isoterma = self.sim.ambiente.profundidad_isoterma(TEMPERATURA_EVITADA)

    def calcular_grupos(self):
        """
        Grupos de anchovetas para dibujar el halo: dos anchovetas están unidas si
        las separan menos de DISTANCIA_GRUPO_HALO metros (solo para el dibujo).
        Guarda una lista de (centro, radio, número de agentes), del mayor al menor.
        """
        grupos = []
        for cardumen in self.sim.cardumenes:
            if cardumen.numero == 0:
                continue
            posiciones = cardumen.posiciones
            pares = np.array(sorted(cKDTree(posiciones).query_pairs(DISTANCIA_GRUPO_HALO)), dtype=int)
            n = len(posiciones)
            if len(pares) == 0:
                etiquetas = np.arange(n)
            else:
                enlaces = coo_matrix((np.ones(len(pares)), (pares[:, 0], pares[:, 1])), shape=(n, n))
                _, etiquetas = connected_components(enlaces, directed=False)
            for etiqueta in np.unique(etiquetas):
                miembros = posiciones[etiquetas == etiqueta]
                if len(miembros) < MINIMO_GRUPO_HALO:
                    continue
                centro = miembros.mean(axis=0)
                radio = float(np.max(np.linalg.norm(miembros - centro, axis=1))) + 2.0
                grupos.append((centro, radio, len(miembros)))
        grupos.sort(key=lambda g: -g[2])
        self.grupos = grupos

    def actualizar_seguido(self):
        """
        El grupo seguido cambia de forma (se divide y se junta), así que en cada
        cuadro se busca el halo más cercano a su centro anterior.
        """
        if self.seguido is None or self.seguido["tipo"] != "grupo" or not self.grupos:
            return
        centros = np.array([g[0] for g in self.grupos])
        distancias = np.linalg.norm(centros - self.seguido["centro"], axis=1)
        k = int(np.argmin(distancias))
        if distancias[k] < 40.0:
            self.seguido["centro"] = centros[k].copy()
            self.seguido["agentes"] = self.grupos[k][2]
            self.seguido["radio"] = self.grupos[k][1]

    # ------------------------------------------------------------------
    # Acciones de los botones
    # ------------------------------------------------------------------
    def elegir_escenario(self, escenario):
        """Uno de los tres escenarios: el ambiente cambia en vivo hacia su intensidad."""
        self.elegir_intensidad(INTENSIDAD_ESCENARIO[escenario])

    def fijar_objetivo_nino(self, valor):
        """Intensidad hacia la que el ambiente cambia en vivo (mientras se arrastra)."""
        if abs(float(valor) - self.intensidad_objetivo) > 1e-9:
            self.intensidad_de_partida = self.intensidad
        self.intensidad_objetivo = float(valor)
        self.valor_nino = float(valor)

    def elegir_intensidad(self, valor):
        """Intensidad elegida (botón o deslizador al soltar); queda marcada en las gráficas."""
        self.fijar_objetivo_nino(valor)
        if abs(self.intensidad_objetivo - self.intensidad) > 1e-9:
            self.historial.marcas.append((self.sim.tiempo / 60.0, f"El Niño {valor:.3g}", COLOR_MARCA_NINO))

    def elegir_hora(self, hora):
        """Hora de inicio de la simulación (reinicia)."""
        self.hora_inicio = hora
        self.crear()

    def alternar_realce(self):
        """El realce se lee en cada paso de las aves, así que se cambia en vivo."""
        self.realce = not self.realce
        self.sim.aves.realce = self.realce

    def alternar_contagio(self):
        """El contagio se lee en cada paso de cada cardumen."""
        self.contagio = not self.contagio
        for cardumen in self.sim.cardumenes:
            cardumen.contagio = self.contagio

    def alternar_aprendizaje(self):
        """La regla de salida se lee cada vez que un ave deja la isla."""
        self.aprendizaje = not self.aprendizaje
        self.sim.aves.aprendizaje = self.aprendizaje

    def alternar_pausa(self):
        self.pausa = not self.pausa

    def fijar_velocidad(self, valor):
        self.pasos_por_cuadro = valor

    def fijar_seguimiento(self, valor):
        """None: vuelve a la vista del inicio; un número: sigue ese grupo (0 = el mayor)."""
        if valor is None:
            self.seguido = None
            self.camara = list(VISTA_INICIAL)
            self.desplazamiento = np.zeros(3)
            return
        if not self.grupos:
            return
        k = min(valor, len(self.grupos) - 1)
        centro, radio, agentes = self.grupos[k]
        self.seguido = {"tipo": "grupo", "centro": centro.copy(), "radio": radio, "agentes": agentes}
        self.desplazamiento = np.zeros(3)
        self.camara[2] = 90.0

    def seguir_ave(self, indice):
        """La cámara sigue a un ave (y con ella a su bandada)."""
        self.seguido = {"tipo": "ave", "indice": int(indice)}
        self.desplazamiento = np.zeros(3)
        self.camara[2] = 150.0

    def desplazar_camara(self, derecha, arriba):
        """
        Corre el punto que mira la cámara en el plano de la pantalla: derecha y
        arriba en píxeles, con un paso proporcional a la distancia (de cerca el
        movimiento es fino, de lejos es amplio). No sale más allá de una vez y
        media el volumen.
        """
        giro, inclinacion, distancia = self.camara
        # Ejes de la pantalla en el sistema del modelo (z hacia arriba)
        eje_derecha = np.array([math.cos(giro), math.sin(giro), 0.0])
        eje_arriba = np.array([-math.sin(giro) * math.sin(inclinacion),
                               math.cos(giro) * math.sin(inclinacion),
                               math.cos(inclinacion)])
        paso = distancia * 0.0012
        self.desplazamiento = self.desplazamiento + paso * (derecha * eje_derecha + arriba * eje_arriba)
        amb = self.sim.ambiente
        limite = 1.5 * np.array([amb.largo_x, amb.ancho_y, amb.profundidad_fondo])
        self.desplazamiento = np.clip(self.desplazamiento, -limite, limite)

    def cambiar_seguimiento(self):
        """Tecla T: pasa por los grupos de anchovetas (del mayor al menor) y vuelve a la vista general."""
        self.indice_tecla_t += 1
        if self.indice_tecla_t >= len(self.grupos):
            self.indice_tecla_t = -1
            self.fijar_seguimiento(None)
        else:
            self.fijar_seguimiento(self.indice_tecla_t)

    def seleccionar(self, x, y):
        """
        Clic sobre la escena: sigue el halo o el ave más cercano al clic en la
        pantalla (a menos de 25 píxeles del ave o dentro del halo).
        """
        if self.matrices is None:
            return
        modelo, proyeccion, vista = self.matrices
        y_gl = ALTO - y
        mejor, mejor_distancia = None, 1e9
        for k, (centro, radio, _) in enumerate(self.grupos):
            px, py, pz = gluProject(*a_gl(*centro), modelo, proyeccion, vista)
            if not 0.0 < pz < 1.0:
                continue
            borde = gluProject(*a_gl(centro[0] + radio, centro[1], centro[2]), modelo, proyeccion, vista)
            radio_pantalla = max(math.hypot(borde[0] - px, borde[1] - py), 12.0)
            distancia = math.hypot(px - x, py - y_gl)
            if distancia < radio_pantalla and distancia < mejor_distancia:
                mejor, mejor_distancia = ("grupo", k), distancia
        aves = self.sim.aves
        for ave in range(aves.numero):
            if aves.estados[ave] == MUERTA:
                continue
            px, py, pz = gluProject(*a_gl(*aves.posiciones[ave]), modelo, proyeccion, vista)
            distancia = math.hypot(px - x, py - y_gl)
            if 0.0 < pz < 1.0 and distancia < 25.0 and distancia < mejor_distancia:
                mejor, mejor_distancia = ("ave", ave), distancia
        if mejor is None:
            return
        if mejor[0] == "grupo":
            self.fijar_seguimiento(mejor[1])
        else:
            self.seguir_ave(mejor[1])

    def texto_seguido(self):
        """Qué sigue la cámara, en palabras."""
        if self.seguido is None:
            return "vista general"
        if self.seguido["tipo"] == "grupo":
            return f"grupo de {self.seguido['agentes']} agentes"
        ave = self.seguido["indice"]
        nombres = {BUSCAR: "buscando", RECLUTAR: "reclutando", ZAMBULLIRSE: "zambulléndose",
                   VOLVER: "volviendo", DESCANSAR: "descansando", MUERTA: "muerta"}
        return f"{self.sim.aves.especie[ave]} {ave + 1} ({nombres[int(self.sim.aves.estados[ave])]})"

    def alternar_capa(self, nombre):
        self.mostrar[nombre] = not self.mostrar[nombre]

    def avanzar_minutos(self, minutos):
        """Avanza sin esperar: corre varios pasos por cuadro hasta llegar."""
        self.avance_objetivo = self.sim.tiempo + minutos * 60.0

    def saltar_horas(self, horas):
        """
        Adelanta el reloj del día sin simular ese tiempo (Simulacion.saltar). Un
        cambio de El Niño en curso se completa primero. Queda marcado en las
        gráficas, cuyo eje sigue en minutos simulados.
        """
        self.completar_cambio_nino()
        self.sim.saltar(horas * 3600.0)
        texto = f"+{horas:g} h" if horas >= 1 else f"+{horas * 60:.0f} min"
        self.historial.marcas.append((self.sim.tiempo / 60.0, "salto " + texto, COLOR_MARCA_SALTO))
        self.historial.registrar(self.sim)

    def completar_cambio_nino(self):
        """Termina de golpe un cambio gradual de El Niño (antes de un salto en el tiempo)."""
        if abs(self.intensidad_objetivo - self.intensidad) > 1e-9:
            self.intensidad = self.intensidad_objetivo
            self.sim.ambiente.cambiar_intensidad(self.intensidad)
            self.isoterma = self.sim.ambiente.profundidad_isoterma(TEMPERATURA_EVITADA)

    def migracion(self):
        """
        Botón "Migración a la costa": si todavía hay agua apta pasa a El Niño fuerte
        y salta en el tiempo (sin simular) hasta que a la primera anchoveta le
        faltan MARGEN_MIGRACION segundos de luz en el fondo para irse. Desde ahí la
        salida se ve en vivo: el cardumen baja al fondo y nada hacia la costa.
        """
        tmax = P.ANCHOVETA["temperatura_maxima"]
        if self.sim.ambiente.hay_refugio(tmax, espesor=0.0):
            self.elegir_intensidad(1.0)
        self.completar_cambio_nino()
        segundos = self.sim.segundos_hasta_la_salida(MARGEN_MIGRACION)
        if segundos is None:
            return
        if segundos > 0.0:
            self.sim.saltar(segundos)
            self.historial.marcas.append((self.sim.tiempo / 60.0, f"migración (+{segundos / 3600.0:.1f} h)",
                                          COLOR_PEZ[EMIGRAR]))
            self.historial.registrar(self.sim)
        self.pausa = False

    # ------------------------------------------------------------------
    # Dibujo 3D
    # ------------------------------------------------------------------
    def inicio_escena(self):
        """Borde izquierdo de la zona 3D: después de la columna izquierda, si se ve."""
        return ANCHO_IZQUIERDA if self.columna_visible else 0

    def ancho_escena(self):
        """Ancho en píxeles de la zona 3D (entre la columna izquierda y el panel derecho)."""
        return max(ANCHO - ANCHO_PANEL - self.inicio_escena(), 100)

    def sobre_escena(self, x):
        """True si la coordenada x de la ventana cae sobre la escena 3D."""
        return self.inicio_escena() <= x < self.inicio_escena() + self.ancho_escena()

    def dibujar(self):
        """Dibuja la escena 3D y sus etiquetas (los paneles los dibuja ImGui encima)."""
        glClearColor(*color_cielo(self.sim.ambiente.hora_del_dia()), 1.0)
        glViewport(0, 0, ANCHO, ALTO)
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glViewport(self.inicio_escena(), 0, self.ancho_escena(), ALTO)
        self._camara()
        self._caja()
        self._isla_y_regla()
        self._anchovetas()
        self._aves()
        # Lo semitransparente va al final y sin escribir profundidad
        glDepthMask(False)
        if self.mostrar["estelas"]:
            self._estelas()
        self._reclutamiento()
        self._aprendizaje()
        if self.mostrar["halos"]:
            self._halos()
        self._marcar_seguido()
        amb = self.sim.ambiente
        if self.mostrar["bloques"]:
            piso = amb.piso()
            # Agua sin oxígeno solo si la oxiclina queda sobre el fondo (en El Niño baja de él)
            if amb.hay_zona_sin_oxigeno():
                self._bloque(-amb.profundidad_oxiclina, -amb.profundidad_fondo, COLOR_SIN_OXIGENO + (0.22,), "arriba")
            techo_apto = 0.0
            if self.isoterma is not None:
                abajo_caliente = -min(self.isoterma, amb.profundidad_fondo)
                if amb.es_de_dia() or P.ANCHOVETA["evita_calor_de_noche"]:
                    self._bloque(0.0, abajo_caliente, COLOR_CALIENTE + (0.11,), "abajo")
                    techo_apto = -min(self.isoterma, piso)
                else:
                    # De noche el agua sigue igual de caliente, pero la anchoveta no la
                    # evita: solo se marca el borde y toda el agua oxigenada es apta
                    self._bloque(0.0, abajo_caliente, COLOR_CALIENTE + (0.0,), "abajo")
            # Franja habitable: entre el agua caliente (o la superficie) y el piso
            if techo_apto > -piso:
                self._bloque(techo_apto, -piso, COLOR_APTA + (0.07,), None)
        self._plano(0.0, (0.25, 0.55, 0.95, 0.20))
        # Fondo marino (plano: la caja cabe en una o dos celdas de ETOPO)
        self._plano(-amb.profundidad_fondo, COLOR_FONDO_MARINO + (0.55,))
        glDepthMask(True)
        self._arena()
        self._etiquetas()

    def centro_vista(self):
        """Punto que mira la cámara: centro del volumen, del grupo seguido o del ave seguida."""
        if self.seguido is not None:
            if self.seguido["tipo"] == "grupo":
                return self.seguido["centro"] + self.desplazamiento
            return self.sim.aves.posiciones[self.seguido["indice"]] + self.desplazamiento
        amb = self.sim.ambiente
        return np.array([amb.largo_x / 2.0, amb.ancho_y / 2.0, -20.0]) + self.desplazamiento

    def _camara(self):
        """Cámara en órbita alrededor del centro de la vista."""
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        aspecto = self.ancho_escena() / ALTO
        # En una zona vertical se abre el ángulo para que el ancho visible no se reduzca
        angulo = 45.0 if aspecto >= 1.0 else math.degrees(2 * math.atan(math.tan(math.radians(22.5)) / aspecto))
        gluPerspective(angulo, aspecto, 1.0, 5000.0)
        glMatrixMode(GL_MODELVIEW)
        glLoadIdentity()
        giro, inclinacion, distancia = self.camara
        # La cámara se acerca de a poco al punto que se sigue, sin saltos
        destino = np.array(self.centro_vista(), dtype=float)
        if self.centro_camara is None:
            self.centro_camara = destino
        else:
            self.centro_camara = self.centro_camara + 0.2 * (destino - self.centro_camara)
        cx, cy, cz = a_gl(*self.centro_camara)
        ojo = (cx + distancia * math.cos(inclinacion) * math.sin(giro),
               cy + distancia * math.sin(inclinacion),
               cz + distancia * math.cos(inclinacion) * math.cos(giro))
        gluLookAt(*ojo, cx, cy, cz, 0, 1, 0)
        self.matrices = (glGetDoublev(GL_MODELVIEW_MATRIX), glGetDoublev(GL_PROJECTION_MATRIX),
                         glGetIntegerv(GL_VIEWPORT))

    def _caja(self):
        """Aristas del volumen de agua y de aire."""
        amb = self.sim.ambiente
        lx, ly = amb.largo_x, amb.ancho_y
        esquinas = [(0, 0), (lx, 0), (lx, ly), (0, ly)]
        glLineWidth(1.0)
        glColor3f(0.35, 0.45, 0.60)
        for z in (-amb.profundidad_fondo, amb.altura_aire):
            glBegin(GL_LINE_LOOP)
            for x, y in esquinas:
                glVertex3f(*a_gl(x, y, z))
            glEnd()
        glBegin(GL_LINES)
        for x, y in esquinas:
            glVertex3f(*a_gl(x, y, -amb.profundidad_fondo))
            glVertex3f(*a_gl(x, y, amb.altura_aire))
        glEnd()

    def _plano(self, z, color):
        """Plano horizontal semitransparente a la altura z (la superficie del mar)."""
        amb = self.sim.ambiente
        glColor4f(*color)
        glBegin(GL_QUADS)
        for x, y in ((0, 0), (amb.largo_x, 0), (amb.largo_x, amb.ancho_y), (0, amb.ancho_y)):
            glVertex3f(*a_gl(x, y, z))
        glEnd()

    def _arena(self):
        """
        Granos de arena sobre el fondo: puntos al azar con tonos de arena, solo
        como textura (no hay datos del tipo de fondo). Se sortean una vez.
        """
        amb = self.sim.ambiente
        if getattr(self, "lista_arena", None) is None:
            # Se guardan en una lista de OpenGL para no recorrerlos en cada cuadro
            azar = np.random.default_rng(7)
            n = 9000
            granos = np.column_stack([azar.uniform(0, amb.largo_x, n), azar.uniform(0, amb.ancho_y, n)])
            tono = azar.uniform(0.0, 1.0, (n, 1))
            claro, oscuro = np.array([0.86, 0.78, 0.60]), np.array([0.45, 0.38, 0.28])
            colores = oscuro + tono * (claro - oscuro)
            z = -amb.profundidad_fondo + 0.15
            self.lista_arena = glGenLists(1)
            glNewList(self.lista_arena, GL_COMPILE)
            glBegin(GL_POINTS)
            for (x, y), color in zip(granos, colores):
                glColor3f(*color)
                glVertex3f(*a_gl(x, y, z))
            glEnd()
            glEndList()
        glPointSize(2.0)
        glCallList(self.lista_arena)
        glPointSize(1.0)

    def _bloque(self, z_arriba, z_abajo, color, borde):
        """
        Bloque semitransparente que ocupa todo el volumen entre dos alturas.
        borde: 'arriba' o 'abajo' marca más fuerte ese límite; None no marca ninguno.
        """
        amb = self.sim.ambiente
        lx, ly = amb.largo_x, amb.ancho_y
        arriba = [(0, 0, z_arriba), (lx, 0, z_arriba), (lx, ly, z_arriba), (0, ly, z_arriba)]
        abajo = [(0, 0, z_abajo), (lx, 0, z_abajo), (lx, ly, z_abajo), (0, ly, z_abajo)]
        caras = [arriba, abajo,
                 [(0, 0, z_arriba), (lx, 0, z_arriba), (lx, 0, z_abajo), (0, 0, z_abajo)],
                 [(0, ly, z_arriba), (lx, ly, z_arriba), (lx, ly, z_abajo), (0, ly, z_abajo)],
                 [(0, 0, z_arriba), (0, ly, z_arriba), (0, ly, z_abajo), (0, 0, z_abajo)],
                 [(lx, 0, z_arriba), (lx, ly, z_arriba), (lx, ly, z_abajo), (lx, 0, z_abajo)]]
        glColor4f(*color)
        glBegin(GL_QUADS)
        for cara in caras:
            for x, y, z in cara:
                glVertex3f(*a_gl(x, y, z))
        glEnd()
        # Borde más marcado en el límite que importa: la oxiclina (arriba del
        # bloque sin oxígeno) o la isoterma (abajo del bloque caliente)
        if borde is None:
            return
        limite = arriba if borde == "arriba" else abajo
        glColor4f(color[0], color[1], color[2], 0.8)
        glLineWidth(2.0)
        glBegin(GL_LINE_LOOP)
        for x, y, z in limite:
            glVertex3f(*a_gl(x, y, z))
        glEnd()
        glLineWidth(1.0)

    def _isla_y_regla(self):
        """Isla como medio disco sobre el agua y regla de profundidades de buceo."""
        amb = self.sim.ambiente
        ix, iy, radio = P.ISLA["x"], P.ISLA["y"], P.ISLA["radio"]
        glColor3f(0.55, 0.50, 0.42)
        glBegin(GL_TRIANGLE_FAN)
        glVertex3f(*a_gl(ix, iy, 6.0))
        for k in range(25):
            angulo = -math.pi / 2 + math.pi * k / 24
            glVertex3f(*a_gl(ix + radio * math.cos(angulo), iy + radio * math.sin(angulo), 0.5))
        glEnd()
        xr, yr = ix + 2.0, iy - radio - 10.0
        glLineWidth(2.0)
        glBegin(GL_LINES)
        glColor3f(0.9, 0.9, 0.9)
        glVertex3f(*a_gl(xr, yr, 0.0))
        glVertex3f(*a_gl(xr, yr, -amb.profundidad_fondo))
        for profundidad, color in ((P.ESPECIES["piquero"]["buceo_maximo"], (0.4, 0.9, 1.0)),
                                   (P.ESPECIES["guanay"]["buceo_maximo"], (0.2, 0.5, 1.0))):
            glColor3f(*color)
            glVertex3f(*a_gl(xr - 15.0, yr, -profundidad))
            glVertex3f(*a_gl(xr + 15.0, yr, -profundidad))
        glEnd()
        glLineWidth(1.0)

    def _dibujar_arreglos(self, modo, vertices, colores):
        """Dibuja de una vez un arreglo de vértices con su color (RGBA) por vértice."""
        if len(vertices) == 0:
            return
        glEnableClientState(GL_VERTEX_ARRAY)
        glEnableClientState(GL_COLOR_ARRAY)
        glVertexPointer(3, GL_FLOAT, 0, np.ascontiguousarray(vertices, dtype=np.float32))
        glColorPointer(4, GL_FLOAT, 0, np.ascontiguousarray(colores, dtype=np.float32))
        glDrawArrays(modo, 0, len(vertices))
        glDisableClientState(GL_COLOR_ARRAY)
        glDisableClientState(GL_VERTEX_ARRAY)

    def _anchovetas(self):
        """Cada anchoveta-agente como una flecha corta (cola oscura, punta clara)."""
        largo = min(max(self.camara[2] / 150.0, LARGO_FLECHA[0]), LARGO_FLECHA[1])
        tabla = np.array([COLOR_PEZ[e] for e in (NADAR, COMER, PROFUNDIZAR, HUIR, EMIGRAR)], dtype=np.float32)
        vertices, colores = [], []
        for cardumen in self.sim.cardumenes:
            if cardumen.numero == 0:
                continue
            punta = arreglo_gl(cardumen.posiciones)
            cola = arreglo_gl(cardumen.posiciones - cardumen.direcciones * largo)
            color = tabla[cardumen.estados]
            pares = np.empty((2 * cardumen.numero, 3), dtype=np.float32)
            pares[0::2], pares[1::2] = cola, punta
            rgba = np.ones((2 * cardumen.numero, 4), dtype=np.float32)
            rgba[0::2, :3], rgba[1::2, :3] = 0.35 * color, color
            vertices.append(pares)
            colores.append(rgba)
        if vertices:
            glLineWidth(2.0)
            self._dibujar_arreglos(GL_LINES, np.concatenate(vertices), np.concatenate(colores))
            glLineWidth(1.0)

    def _aves(self):
        """
        Cada especie con su forma: guanay esfera y piquero octaedro, o su modelo
        de Blender si existe (formas.py). Con forma simple el color es el estado;
        con modelo de Blender el modelo lleva su plumaje y el estado va en un
        punto sobre el ave. Al zambullirse el ave se inclina hacia abajo.
        """
        aves = self.sim.aves
        pose_de_estado = {ZAMBULLIRSE: "buceo", DESCANSAR: "posado"}
        for (especie, pose), malla in self._mallas_por_pose():
            usa_pose = np.array([pose_de_estado.get(int(e), "vuelo") if pose_de_estado.get(int(e)) in
                                 self.formas[especie] else "vuelo" for e in aves.estados]) == pose
            elegidas = np.flatnonzero((aves.especie == especie) & (aves.estados != MUERTA) & usa_pose)
            if len(elegidas) == 0:
                continue
            cabeceos = np.zeros(len(elegidas))
            buceando = aves.estados[elegidas] == ZAMBULLIRSE
            cabeceos[buceando & ~aves.subiendo[elegidas]] = CABECEO_BUCEO
            cabeceos[buceando & aves.subiendo[elegidas]] = CABECEO_SUBIDA
            escala = ESCALA_AVE if malla.colores is None else ESCALA_MODELO
            vertices, brillo = formas.instancias(malla, aves.posiciones[elegidas], aves.rumbo[elegidas],
                                                 cabeceos, escala)
            caras = len(malla.triangulos)
            estado = np.array([COLOR_AVE[int(e)] for e in aves.estados[elegidas]])
            if malla.colores is None:
                base = np.repeat(estado, caras, axis=0)
            else:
                base = np.tile(malla.colores, (len(elegidas), 1))
            rgba = np.ones((len(base), 4), dtype=np.float32)
            rgba[:, :3] = base * brillo[:, None]
            if malla.colores is not None:
                rgba[:, :3] = ACLARAR_MODELO + (1.0 - ACLARAR_MODELO) * rgba[:, :3]
            self._dibujar_arreglos(GL_TRIANGLES, arreglo_gl(vertices), np.repeat(rgba, 3, axis=0))
            if malla.colores is not None:
                encima = aves.posiciones[elegidas] + np.array([0.0, 0.0, 0.35 * ESCALA_MODELO])
                puntos = np.ones((len(elegidas), 4), dtype=np.float32)
                puntos[:, :3] = estado
                glPointSize(6.0)
                self._dibujar_arreglos(GL_POINTS, arreglo_gl(encima), puntos)

    def _mallas_por_pose(self):
        """Pares ((especie, pose), malla) de todas las mallas cargadas."""
        return [((especie, pose), malla) for especie, poses in self.formas.items() for pose, malla in poses.items()]

    def _estelas(self):
        """Estela de cada ave en vuelo: sus últimos ~10 s, cada vez más tenue."""
        aves = self.sim.aves
        glLineWidth(1.5)
        for ave in range(aves.numero):
            if aves.estados[ave] in (MUERTA, DESCANSAR):
                continue
            puntos = arreglo_gl(np.vstack([self.estela[:, ave, :], aves.posiciones[ave][None, :]]))
            rgba = np.ones((len(puntos), 4), dtype=np.float32)
            rgba[:, :3] = COLOR_AVE[int(aves.estados[ave])]
            rgba[:, 3] = np.linspace(0.0, 0.55, len(puntos))
            self._dibujar_arreglos(GL_LINE_STRIP, puntos, rgba)
        glLineWidth(1.0)

    def _reclutamiento(self):
        """
        Línea de cada ave que recluta hacia el ave zambulléndose más cercana dentro
        de su radio social: es la regla de realce local de aves.py, solo dibujada.
        """
        aves = self.sim.aves
        zambullendo = np.flatnonzero(aves.estados == ZAMBULLIRSE)
        reclutando = np.flatnonzero(aves.estados == RECLUTAR)
        if len(zambullendo) == 0 or len(reclutando) == 0:
            return
        vertices = []
        for ave in reclutando:
            distancia = np.hypot(*(aves.posiciones[zambullendo, :2] - aves.posiciones[ave, :2]).T)
            k = int(np.argmin(distancia))
            if distancia[k] < aves.q["radio_social"]:
                vertices.append(aves.posiciones[ave])
                vertices.append(aves.posiciones[zambullendo[k]])
        if vertices:
            rgba = np.tile(np.array([1.0, 0.95, 0.2, 0.45], dtype=np.float32), (len(vertices), 1))
            self._dibujar_arreglos(GL_LINES, arreglo_gl(np.array(vertices)), rgba)

    def _aprendizaje(self):
        """
        Lo que aprendieron las aves entre viajes: el rumbo que indica la balsa de
        los guanayes (línea desde la isla) y el sitio que recuerda cada piquero (punto).
        """
        aves = self.sim.aves
        if not aves.aprendizaje:
            return
        rumbo = aves.rumbo_balsa(self.sim.tiempo)
        if rumbo is not None:
            inicio = np.array([aves.isla[0], aves.isla[1], 1.0])
            fin = np.append(aves._punto_en_rumbo(rumbo), 1.0)
            rgba = np.tile(np.array(COLOR_BALSA + (0.85,), dtype=np.float32), (2, 1))
            glLineWidth(3.0)
            self._dibujar_arreglos(GL_LINES, arreglo_gl(np.array([inicio, fin])), rgba)
            glLineWidth(1.0)
        sitios = aves.sitio_exito[~np.isnan(aves.sitio_exito[:, 0])]
        if len(sitios):
            puntos = np.column_stack([sitios, np.ones(len(sitios))])
            rgba = np.tile(np.array(COLOR_SITIO + (0.9,), dtype=np.float32), (len(puntos), 1))
            glPointSize(9.0)
            self._dibujar_arreglos(GL_POINTS, arreglo_gl(puntos), rgba)

    def _halos(self):
        """Tres anillos alrededor de cada grupo de anchovetas y una línea vertical hasta la superficie."""
        angulos = np.linspace(0.0, 2 * np.pi, 33)
        for centro, radio, _ in self.grupos:
            glColor4f(*COLOR_HALO, 0.55)
            for eje in range(3):
                glBegin(GL_LINE_LOOP)
                for a in angulos:
                    desplazamiento = [radio * math.cos(a), radio * math.sin(a)]
                    desplazamiento.insert(eje, 0.0)
                    glVertex3f(*a_gl(*(centro + np.array(desplazamiento))))
                glEnd()
            glColor4f(*COLOR_HALO, 0.30)
            glBegin(GL_LINES)
            glVertex3f(*a_gl(centro[0], centro[1], 0.0))
            glVertex3f(*a_gl(centro[0], centro[1], centro[2] + radio))
            glEnd()

    def _marcar_seguido(self):
        """Anillo amarillo alrededor del grupo o del ave que sigue la cámara."""
        if self.seguido is None:
            return
        if self.seguido["tipo"] == "grupo":
            centro, radio = self.seguido["centro"], self.seguido["radio"] + 3.0
        else:
            centro, radio = self.sim.aves.posiciones[self.seguido["indice"]], 6.0
        glLineWidth(2.5)
        glColor4f(*COLOR_SEGUIDO, 0.9)
        glBegin(GL_LINE_LOOP)
        for k in range(40):
            a = 2 * math.pi * k / 40
            glVertex3f(*a_gl(centro[0] + radio * math.cos(a), centro[1] + radio * math.sin(a), centro[2]))
        glEnd()
        glLineWidth(1.0)

    def _etiquetas(self):
        """Nombres junto a la regla de buceo y a los límites del agua, proyectados a la pantalla."""
        amb = self.sim.ambiente
        modelo, proyeccion, vista = self.matrices
        xr, yr = P.ISLA["x"] + 20.0, P.ISLA["y"] - P.ISLA["radio"] - 10.0
        marcas = [(4.0, "superficie", (110, 170, 255)),
                  (-P.ESPECIES["piquero"]["buceo_maximo"], "piquero 10 m", (100, 230, 255)),
                  (-P.ESPECIES["guanay"]["buceo_maximo"], "guanay 32 m", (70, 130, 255))]
        if amb.hay_zona_sin_oxigeno():
            marcas.append((-amb.profundidad_oxiclina, f"oxiclina {amb.profundidad_oxiclina:.0f} m", (240, 70, 70)))
            marcas.append((-amb.profundidad_fondo, f"fondo {amb.profundidad_fondo:.0f} m", (200, 175, 130)))
        else:
            marcas.append((-amb.profundidad_fondo, f"fondo {amb.profundidad_fondo:.0f} m (oxiclina a "
                           f"{amb.profundidad_oxiclina:.0f} m, bajo el fondo)", (200, 175, 130)))
        # Si el agua evitada llega al fondo, su nivel queda fuera de la caja y no se rotula
        if self.isoterma is not None and self.isoterma < amb.profundidad_fondo:
            nota = " (la evita)" if amb.es_de_dia() else " (de noche no la evita)"
            marcas.append((-self.isoterma, f"{TEMPERATURA_EVITADA:.0f} °C a {self.isoterma:.0f} m{nota}",
                           (255, 150, 40)))
        lista = imgui.get_background_draw_list()
        visibles = []
        for z, texto, color in marcas:
            px, py, pz = gluProject(*a_gl(xr, yr, z), modelo, proyeccion, vista)
            if 0.0 < pz < 1.0 and self.inicio_escena() <= px < self.inicio_escena() + self.ancho_escena() - 80 and 0 <= py < ALTO:
                visibles.append((ALTO - py - 9, px, texto, color))
        # Si dos nombres se tocan, el de abajo baja lo justo para leerse
        visibles.sort()
        ultimo = -1e9
        for y, px, texto, color in visibles:
            y = max(y, ultimo + imgui.get_text_line_height() + 3)
            ultimo = y
            if True:
                posicion = imgui.ImVec2(px, y)
                tamano = imgui.calc_text_size(texto)
                lista.add_rect_filled(imgui.ImVec2(posicion.x - 3, posicion.y - 1),
                                      imgui.ImVec2(posicion.x + tamano.x + 3, posicion.y + tamano.y + 1),
                                      u32((0.02, 0.04, 0.08), 0.55), 3.0)
                lista.add_text(posicion, u32(color), texto)

    def datos_graficas(self):
        """
        Las cuatro gráficas: (clave, título, series, mínimo, máximo, invertir,
        referencias). Las usan el panel de pygame y la previa con ImGui.
        """
        h = self.historial
        amb = self.sim.ambiente
        referencias = [(P.ESPECIES["piquero"]["buceo_maximo"], (100, 230, 255), "piquero"),
                       (P.ESPECIES["guanay"]["buceo_maximo"], (70, 130, 255), "guanay"),
                       (amb.profundidad_fondo, (200, 175, 130), "fondo")]
        if amb.hay_zona_sin_oxigeno():
            referencias.append((amb.profundidad_oxiclina, (240, 70, 70), "oxiclina"))
        if self.isoterma is not None and self.isoterma < amb.profundidad_fondo:
            referencias.append((self.isoterma, (255, 150, 40), f"{TEMPERATURA_EVITADA:.0f} °C"))
        fondo = amb.profundidad_fondo + 5.0
        return [
            ("profundidad", "Profundidad del cardumen [m]", [(h.profundidad, (180, 220, 255), "")],
             0.0, fondo, True, referencias),
            ("capturas", "Capturas por ave", [(h.capturas_guanay, (70, 130, 255), "guanay"),
                                              (h.capturas_piquero, (100, 230, 255), "piquero")],
             0.0, max(5.0, max(h.capturas_guanay + h.capturas_piquero) * 1.1), False, []),
            ("energia", "Energía media de las aves", [(h.energia, (255, 210, 90), "")],
             0.0, max(1.2, max(h.energia) * 1.1), False, [(P.AVES["energia_inicial"], TEXTO_SUAVE, "inicial")]),
            ("polarizacion", "Polarización del cardumen", [(h.polarizacion, (160, 255, 160), "")],
             0.0, 1.0, False, []),
        ]

    def leer_grafica(self, clave, minuto):
        """
        Lectura de una gráfica en el minuto dado: lista de (texto, color) con la
        hora, el valor de cada serie en la muestra más cercana y su significado.
        """
        h = self.historial
        if not h.minutos:
            return None
        i = int(np.argmin(np.abs(np.array(h.minutos) - minuto)))
        unidades = {"profundidad": " m", "capturas": "", "energia": "", "polarizacion": ""}
        nombres = {"profundidad": "profundidad media", "energia": "energía media", "polarizacion": "polarización"}
        for k, titulo, series, *_ in self.datos_graficas():
            if k != clave:
                continue
            hora = h.horas[i]
            lineas = [(titulo, TEXTO),
                      (f"t = {h.minutos[i]:.1f} min  (hora {int(hora):02d}:{int(hora % 1 * 60):02d})", TEXTO_SUAVE)]
            for valores, color, nombre in series:
                lineas.append((f"{nombre or nombres[clave]}: {valores[i]:.2f}{unidades[clave]}", color))
            lineas += [(t, (200, 205, 215)) for t in SIGNIFICADO[clave]]
            return {"clave": clave, "minuto": h.minutos[i], "lineas": lineas}
        return None

    # ------------------------------------------------------------------
    # Interfaz con Dear ImGui (decisión V2): cuatro paneles sobre la escena
    # ------------------------------------------------------------------
    def interfaz(self):
        """Arma los paneles del cuadro; ImGui los dibuja después de la escena 3D."""
        self.panel_izquierdo()
        self.panel_derecho()
        self.panel_reloj()

    # --- Panel derecho: controles y gráficas ---
    def panel_derecho(self):
        """Panel fijo a la derecha: controles en secciones plegables y gráficas con barra de desplazamiento."""
        imgui.set_next_window_pos(imgui.ImVec2(ANCHO - ANCHO_PANEL, 0))
        imgui.set_next_window_size(imgui.ImVec2(ANCHO_PANEL, ALTO))
        imgui.push_style_var(imgui.StyleVar_.window_rounding, 0.0)
        imgui.begin("Controles", None, BANDERAS_PANEL)
        imgui.pop_style_var()
        encabezado(ICONO["controles"], "Control de la simulación", "anchoveta · guanay · piquero")

        if seccion_plegable(ICONO["simulacion"], "Simulación", abierta_al_inicio=False):
            elegido = botones_opcion([(ICONO["seguir"] + "  Seguir" if self.pausa else ICONO["pausa"] + "  Pausa",
                                       "pausa"), (ICONO["reiniciar"] + "  Reiniciar", "reiniciar"),
                                      (ICONO["avanzar"] + "  +5 min", "avanzar")],
                                     lambda v: (v == "pausa" and self.pausa) or
                                               (v == "avanzar" and self.avance_objetivo is not None))
            if elegido == ["pausa"]:
                self.alternar_pausa()
            elif elegido == ["reiniciar"]:
                self.crear()
            elif elegido == ["avanzar"]:
                self.avanzar_minutos(5)
            texto_suave("Velocidad (pasos por cuadro)")
            elegido = botones_opcion([(f"x{v}", v) for v in (1, 4, 16, 64)], lambda v: self.pasos_por_cuadro == v)
            if elegido:
                self.fijar_velocidad(elegido[0])
            texto_suave("Hora de inicio (reinicia)")
            elegido = botones_opcion([(ICONO["dia"] + "  07:00", HORAS_INICIO[0][1]),
                                      (ICONO["noche"] + "  17:45", HORAS_INICIO[1][1])],
                                     lambda h: self.hora_inicio == h)
            if elegido:
                self.elegir_hora(elegido[0])
            fin_seccion()

        if seccion_plegable(ICONO["nino"], "El Niño (cambia en vivo)"):
            elegido = botones_opcion([("Normal", "normal"), ("Moderado", "nino_moderado"), ("Fuerte", "nino_fuerte")],
                                     lambda e: abs(self.intensidad_objetivo - INTENSIDAD_ESCENARIO[e]) < 1e-9)
            if elegido:
                self.elegir_escenario(elegido[0])
            # El número va fuera de la barra para que el control no lo tape
            texto_suave("intensidad")
            imgui.same_line()
            ancho_numero = imgui.calc_text_size("0.000").x
            imgui.set_next_item_width(imgui.get_content_region_avail().x - ancho_numero - 8)
            cambio, valor = imgui.slider_float("##nino", self.valor_nino, 0.0, 1.0, "")
            if cambio:
                self.fijar_objetivo_nino(round(valor / PASO_INTENSIDAD) * PASO_INTENSIDAD)
            if imgui.is_item_deactivated_after_edit():
                self.elegir_intensidad(self.valor_nino)
            imgui.same_line()
            imgui.text(f"{self.valor_nino:.3f}")
            # Botón de la situación en que solo el guanay alcanza al cardumen
            activo = abs(self.intensidad_objetivo - INTENSIDAD_VENTANA_GUANAY) < 1e-9
            claro = tuple(min(c * 1.2, 1.0) for c in COLOR_VENTANA_GUANAY)
            imgui.push_style_color(imgui.Col_.button, c4(COLOR_VENTANA_GUANAY, 1.0 if activo else 0.35))
            imgui.push_style_color(imgui.Col_.button_hovered, c4(claro, 0.85))
            imgui.push_style_color(imgui.Col_.text, c4((1, 1, 1) if activo else claro))
            if imgui.button(ICONO["ave"] + "  Ventana del guanay##ventana", imgui.ImVec2(-1, 0)):
                self.elegir_intensidad(INTENSIDAD_VENTANA_GUANAY)
            imgui.pop_style_color(3)
            if imgui.is_item_hovered():
                imgui.set_tooltip(f"El Niño a {INTENSIDAD_VENTANA_GUANAY:.3f}: el agua de 19 °C o más baja a ~34 m\n"
                                  "y el cardumen, que la evita, se refugia a ~32 m. El guanay (bucea hasta 32 m)\n"
                                  "todavía lo alcanza; el piquero (10 m) casi no come.\n"
                                  "30 min de día (20 réplicas): guanay ~9 capturas por ave, piquero ~1.")
            # Botón para ver la salida de la anchoveta hacia la costa
            hay_peces = any(c.numero > 0 for c in self.sim.cardumenes)
            violeta = COLOR_PEZ[EMIGRAR]
            imgui.push_style_color(imgui.Col_.button, c4(violeta, 0.35))
            imgui.push_style_color(imgui.Col_.button_hovered, c4(violeta, 0.85))
            imgui.push_style_color(imgui.Col_.text, c4((1, 1, 1)))
            imgui.begin_disabled(not hay_peces)
            if imgui.button(ICONO["anchoveta"] + "  Migración a la costa##migracion", imgui.ImVec2(-1, 0)):
                self.migracion()
            imgui.end_disabled()
            imgui.pop_style_color(3)
            if imgui.is_item_hovered(imgui.HoveredFlags_.allow_when_disabled):
                tolerancia = P.ANCHOVETA["tolerancia_sin_refugio"] / 3600.0
                imgui.set_tooltip(f"Pasa a El Niño fuerte (si queda agua apta) y salta en el tiempo, sin simular,\n"
                                  f"hasta {MARGEN_MIGRACION:.0f} s antes de que la anchoveta se vaya: tras {tolerancia:.0f} h de luz\n"
                                  "sin agua bajo 20 °C, baja al fondo y nada hacia la costa (estado EMIGRAR,\n"
                                  "violeta). Vuelve sola si eliges un año con agua apta."
                                  if hay_peces else "No quedan anchovetas en la caja.")
            amb = self.sim.ambiente
            evitada = f"{TEMPERATURA_EVITADA:.0f} °C"
            if self.isoterma is None:
                calor = f"sin agua de {evitada} o más"
            elif self.isoterma >= amb.profundidad_fondo:
                calor = f"agua de {evitada} o más hasta el fondo"
            else:
                calor = f"agua de {evitada} o más hasta {self.isoterma:.0f} m"
            oxiclina = (f"oxiclina {amb.profundidad_oxiclina:.0f} m" if amb.hay_zona_sin_oxigeno()
                        else f"oxiclina bajo el fondo ({amb.profundidad_fondo:.0f} m)")
            texto_suave(oxiclina)
            texto_suave(calor)
            if abs(self.intensidad - self.intensidad_objetivo) > 1e-9:
                avance = 1.0 - abs(self.intensidad_objetivo - self.intensidad) / max(
                    abs(self.intensidad_objetivo - self.intensidad_de_partida), 1e-9)
                barra(avance, COLOR_MARCA_NINO, f"cambiando a {self.intensidad_objetivo:.3g}", 160, 8)
            fin_seccion()

        if seccion_plegable(ICONO["reglas"], "Reglas de los agentes", abierta_al_inicio=False):
            elegido = botones_opcion([("Realce local", "realce"), ("Contagio", "contagio"),
                                      ("Aprendizaje", "aprendizaje")],
                                     lambda v: getattr(self, v))
            if elegido == ["realce"]:
                self.alternar_realce()
            elif elegido == ["contagio"]:
                self.alternar_contagio()
            elif elegido == ["aprendizaje"]:
                self.alternar_aprendizaje()
            fin_seccion()

        if seccion_plegable(ICONO["vista"], "Vista", abierta_al_inicio=False):
            elegido = botones_opcion([("Bloques", "bloques"), ("Halos", "halos"), ("Estelas", "estelas")],
                                     lambda n: self.mostrar[n])
            if elegido:
                self.alternar_capa(elegido[0])
            elegido = botones_opcion([(ICONO["general"] + "  Vista general", "general"),
                                      (ICONO["captura"] + "  Captura", "captura")],
                                     lambda v: v == "general" and self.seguido is None)
            if elegido == ["general"]:
                self.fijar_seguimiento(None)
            elif elegido == ["captura"]:
                print("Captura guardada en", self.guardar_captura())
            if self.seguido is None:
                texto_suave("Clic en un halo o un ave para seguirlo")
            else:
                imgui.text_colored(c4(COLOR_SEGUIDO_RGB), "Siguiendo: " + self.texto_seguido())
            fin_seccion()

        if seccion_plegable(ICONO["graficas"], "Gráficas en el tiempo"):
            self.graficas()
            fin_seccion()
        imgui.end()

    def graficas(self):
        """
        Las cuatro gráficas una debajo de otra, en una zona con barra de
        desplazamiento. Al pasar el mouse se toma una lectura que queda fija
        mientras el mouse no se mueva, aunque la gráfica siga avanzando.
        """
        h = self.historial
        if len(h.minutos) < 2:
            return
        imgui.begin_child("zona_graficas", imgui.ImVec2(0, 0))
        x = np.array(h.minutos, dtype=np.float64)
        io = imgui.get_io()
        mouse_quieto = io.mouse_delta.x == 0 and io.mouse_delta.y == 0
        alguna_sobrevolada = False
        for clave, titulo, series, minimo, maximo, invertir, referencias in self.datos_graficas():
            banderas = implot.Flags_.no_legend if len(series) == 1 else 0
            if not implot.begin_plot(titulo, imgui.ImVec2(-1, ALTO_GRAFICA), banderas | implot.Flags_.no_menus):
                continue
            implot.setup_axes("", "", implot.AxisFlags_.auto_fit, implot.AxisFlags_.invert if invertir else 0)
            implot.setup_axis_limits(implot.ImAxis_.y1, minimo, maximo, implot.Cond_.always)
            if len(series) > 1:
                implot.setup_legend(implot.Location_.north_west, implot.LegendFlags_.horizontal)
            for valores, color, nombre in series:
                implot.plot_line(nombre or clave, x, np.array(valores, dtype=np.float64), estilo_linea(color, 1.0, 2.0))
            # Referencias (buceo, 19 °C, oxiclina) y marcas (El Niño en morado, saltos en blanco)
            for valor, color, texto in referencias:
                implot.plot_inf_lines("##" + texto, np.array([valor], dtype=np.float64),
                                      estilo_linea(color, 0.7, 1.0, implot.InfLinesFlags_.horizontal))
                implot.annotation(x[0], valor, c4(color, 0.0), imgui.ImVec2(2, -8), False, texto)
            for color in (COLOR_MARCA_NINO, COLOR_MARCA_SALTO):
                minutos = [m for m, _, c in h.marcas if c == color]
                if minutos:
                    implot.plot_inf_lines(f"##marcas{color}", np.array(minutos, dtype=np.float64),
                                          estilo_linea(color, 0.8))
            if implot.is_plot_hovered():
                alguna_sobrevolada = True
                if not (mouse_quieto and self.lectura is not None and self.lectura["clave"] == clave):
                    self.lectura = self.leer_grafica(clave, implot.get_plot_mouse_pos().x)
            if self.lectura is not None and self.lectura["clave"] == clave:
                implot.plot_inf_lines("##lectura", np.array([self.lectura["minuto"]], dtype=np.float64),
                                      estilo_linea(COLOR_SEGUIDO_RGB, 1.0, 1.5))
                if implot.is_plot_hovered():
                    imgui.begin_tooltip()
                    for texto, color in self.lectura["lineas"]:
                        imgui.text_colored(c4(color), texto)
                    imgui.end_tooltip()
            implot.end_plot()
        if not alguna_sobrevolada:
            self.lectura = None
        imgui.end_child()

    # --- Columna izquierda: estado y leyenda ---
    def panel_izquierdo(self):
        """
        Columna fija a la izquierda con el estado y la leyenda; la escena 3D
        empieza a su derecha, así que no la tapa. Se oculta con su botón.
        """
        if not self.columna_visible:
            # Solo un botón pequeño para volver a mostrarla
            imgui.set_next_window_pos(imgui.ImVec2(10, 10))
            imgui.set_next_window_bg_alpha(0.88)
            imgui.begin("Mostrar columna", None, BANDERAS_FLOTANTE)
            if imgui.button(ICONO["mostrar"] + "  Estado y leyenda"):
                self.columna_visible = True
            imgui.end()
            return
        imgui.set_next_window_pos(imgui.ImVec2(0, 0))
        imgui.set_next_window_size(imgui.ImVec2(ANCHO_IZQUIERDA, ALTO))
        imgui.push_style_var(imgui.StyleVar_.window_rounding, 0.0)
        imgui.begin("Columna", None, BANDERAS_PANEL)
        imgui.pop_style_var()
        imgui.push_font(FUENTES["negrita"], 18.0)
        imgui.text_colored(c4(COLOR_ACENTO_RGB), ICONO["anchoveta"])
        imgui.same_line()
        imgui.text("Anchoveta vs. aves guaneras")
        imgui.pop_font()
        imgui.same_line(borde_derecho() - 28)
        if imgui.button(ICONO["ocultar"] + "##ocultar", imgui.ImVec2(28, 0)):
            self.columna_visible = False
        imgui.set_item_tooltip("Ocultar la columna para ver la escena más ancha")
        texto_suave("guanay y piquero  ·  " + self.nombre_escenario())
        imgui.spacing()

        if seccion_plegable(ICONO["estado"], "Estado"):
            self.tabla_estado()
            fin_seccion()
        peces, aves = self.fracciones_estados()
        if seccion_plegable(ICONO["anchoveta"], "Anchovetas"):
            texto_suave("fracción en cada estado")
            for nombre, estado in (("nadar", NADAR), ("comer", COMER), ("profundizar", PROFUNDIZAR), ("huir", HUIR),
                                   ("emigrar (hacia la costa)", EMIGRAR)):
                fila_leyenda(nombre, COLOR_PEZ[estado], peces[estado])
            fila_leyenda("halo: grupo de anchovetas", COLOR_HALO, None)
            fin_seccion()
        if seccion_plegable(ICONO["ave"], "Aves"):
            texto_suave("fracción de las vivas en cada estado")
            for nombre, grupo in (("buscar", (BUSCAR,)), ("reclutar (línea al que sigue)", (RECLUTAR,)),
                                  ("zambullirse", (ZAMBULLIRSE,)), ("volver o descansar", (VOLVER, DESCANSAR))):
                fila_leyenda(nombre, COLOR_AVE[grupo[0]], sum(aves[e] for e in grupo))
            fila_leyenda("rumbo de la balsa (guanay)", COLOR_BALSA, None)
            fila_leyenda("sitio recordado (piquero)", COLOR_SITIO, None)
            fin_seccion()
        if seccion_plegable(ICONO["agua"], "Zonas del agua"):
            texto_suave("anchovetas en cada zona (mouse: detalle)")
            for zona in self.zonas_del_agua():
                fila_leyenda(zona["nombre"], zona["color"], zona["fraccion"], zona["detalle"], zona["existe"])
            fin_seccion()
        if seccion_plegable(ICONO["agentes"], "Nuestros agentes"):
            self.tarjetas_agentes()
            fin_seccion()
        imgui.end()

    def pose_panel(self, especie):
        """En el panel las aves se muestran posadas (se distinguen mejor); si no hay esa pose, en vuelo."""
        poses = self.formas[especie]
        return poses.get("posado", poses["vuelo"])

    def tarjetas_agentes(self):
        """
        Dibujo de los tres agentes, girando, con su nombre y su papel. Es la
        misma malla que se ve en la escena (o el modelo de Blender, si existe).
        """
        aves = self.sim.aves
        guanayes = int(np.sum(aves.especie == "guanay"))
        piqueros = aves.numero - guanayes
        # Lo que se suelta al empezar (los que salen de la caja no cambian el agente)
        peces = self.sim.peces_iniciales
        agentes_pez = peces // P.CARDUMEN["peces_por_agente"]
        tarjetas = [
            (self.forma_pez, COLOR_PEZ[NADAR], "Anchoveta", "Engraulis ringens",
             f"{agentes_pez} agentes = {peces:,} peces".replace(",", " "), "cardumen: reglas de Couzin"),
            (self.pose_panel("guanay"), (0.55, 0.65, 0.85), "Guanay", "Leucocarbo bougainvillii",
             f"{guanayes} aves  ·  bucea hasta 32 m", "sale con el rumbo de la balsa"),
            (self.pose_panel("piquero"), (0.85, 0.78, 0.65), "Piquero", "Sula variegata",
             f"{piqueros} aves  ·  bucea hasta 10 m", "vuelve a su sitio recordado"),
        ]
        giro = 0.6 * pygame.time.get_ticks() / 1000.0
        for malla, color, nombre, cientifico, linea1, linea2 in tarjetas:
            inicio = imgui.get_cursor_screen_pos()
            lado = 64.0
            lista = imgui.get_window_draw_list()
            # Fondo claro para los modelos de plumaje oscuro; oscuro para las formas simples
            fondo = (0.03, 0.05, 0.09) if malla.colores is None else (0.62, 0.70, 0.80)
            lista.add_rect_filled(inicio, imgui.ImVec2(inicio.x + lado, inicio.y + lado), u32(fondo), 8.0)
            dibujar_malla_panel(lista, malla, color, imgui.ImVec2(inicio.x + lado / 2, inicio.y + lado / 2),
                                lado * 0.8, giro)
            imgui.dummy(imgui.ImVec2(lado, lado))
            if imgui.is_item_hovered():
                # Viñeta grande con el mismo modelo, para verlo mejor; va a la derecha
                # de la columna para no tapar las otras tarjetas
                alto_vineta = 240.0 + 2 * imgui.get_style().window_padding.y + imgui.get_text_line_height() + 8
                imgui.set_next_window_pos(imgui.ImVec2(ANCHO_IZQUIERDA + 8,
                                                       min(inicio.y - 60, ALTO - alto_vineta - 8)))
                imgui.begin_tooltip()
                grande = 240.0
                esquina = imgui.get_cursor_screen_pos()
                lista_grande = imgui.get_window_draw_list()
                lista_grande.add_rect_filled(esquina, imgui.ImVec2(esquina.x + grande, esquina.y + grande),
                                             u32(fondo), 10.0)
                dibujar_malla_panel(lista_grande, malla, color,
                                    imgui.ImVec2(esquina.x + grande / 2, esquina.y + grande / 2), grande * 0.85, giro)
                imgui.dummy(imgui.ImVec2(grande, grande))
                imgui.push_font(FUENTES["negrita"], 15.0)
                imgui.text(nombre)
                imgui.pop_font()
                imgui.same_line()
                texto_suave(cientifico)
                imgui.end_tooltip()
            imgui.same_line()
            imgui.begin_group()
            imgui.push_font(FUENTES["negrita"], 15.0)
            imgui.text(nombre)
            imgui.pop_font()
            imgui.same_line()
            texto_suave(cientifico)
            imgui.text(linea1)
            texto_suave(linea2)
            imgui.end_group()
            imgui.spacing()

    def tabla_estado(self):
        """Lo que pasa ahora: tiempo, anchovetas, grupos, aves y bandadas."""
        sim = self.sim
        aves = sim.aves
        vivas = aves.vivas()
        zambullendo = float(np.sum(aves.estados == ZAMBULLIRSE)) / max(vivas, 1)
        saltado = sim.ambiente.desfase / 3600.0
        tiempo = f"{sim.tiempo / 60:.1f} min" + (f" (+{saltado:.1f} h saltadas)" if saltado > 0 else "")
        quedan = sim.total_peces()
        filas = [
            ("Tiempo simulado", tiempo, None, None),
            ("Anchovetas en la caja", f"{quedan:,}".replace(",", " "), quedan / max(sim.peces_iniciales, 1),
             COLOR_PEZ[NADAR]),
            ("Se fueron a la costa", f"{sim.peces_afuera():,}".replace(",", " "),
             sim.peces_afuera() / max(sim.peces_iniciales, 1), COLOR_PEZ[EMIGRAR]),
            ("Grupos de anchovetas", f"{len(self.grupos)}", None, None),
            ("Aves vivas", f"{vivas} de {aves.numero}", vivas / max(aves.numero, 1), COLOR_AVE[BUSCAR]),
            ("Aves zambulléndose", f"{100 * zambullendo:.0f} %", zambullendo, COLOR_AVE[ZAMBULLIRSE]),
            ("Bandada mayor", f"{max(sim.bandadas() or [0])} aves", None, None),
        ]
        if imgui.begin_table("estado", 2, imgui.TableFlags_.sizing_fixed_fit):
            for nombre, valor, fraccion, color in filas:
                imgui.table_next_row()
                imgui.table_next_column()
                texto_suave(nombre)
                imgui.table_next_column()
                if fraccion is None:
                    imgui.text(valor)
                else:
                    barra(fraccion, color, valor, 80, 8)
            imgui.end_table()
        if self.seguido is not None:
            imgui.text_colored(c4(COLOR_SEGUIDO_RGB), "Cámara: " + self.texto_seguido())

    # --- Reloj: arriba al centro de la escena ---
    def panel_reloj(self):
        """Reloj de agujas con la hora del modelo y los botones para saltar en el tiempo."""
        amb = self.sim.ambiente
        hora = amb.hora_del_dia()
        de_dia = amb.es_de_dia()
        # Plegado solo queda la hora; el botón de la esquina pliega y despliega
        ancho_panel = 190.0 if self.reloj_plegado else 290.0
        x = self.inicio_escena() + self.ancho_escena() / 2 - ancho_panel / 2
        imgui.set_next_window_pos(imgui.ImVec2(max(x, self.inicio_escena() + 10), 10))
        imgui.set_next_window_size(imgui.ImVec2(ancho_panel, 0))
        imgui.set_next_window_bg_alpha(0.88)
        imgui.begin("Reloj", None, BANDERAS_FLOTANTE)
        color = (255, 210, 90) if de_dia else (150, 170, 240)
        if not self.reloj_plegado:
            dibujar_reloj(hora, color, 40.0)
        minutos = (hora % 1.0) * 60.0
        imgui.push_font(FUENTES["negrita"], 22.0)
        icono = ICONO["dia"] if de_dia else ICONO["noche"]
        y_hora = imgui.get_cursor_pos_y()
        centrar_texto(f"{icono}  {int(hora):02d}:{int(minutos):02d}  {'día' if de_dia else 'noche'}", c4(color))
        imgui.pop_font()
        if not self.reloj_plegado:
            centrar_texto("Saltar en el tiempo, sin simular", c4(TEXTO_SUAVE))
            elegido = botones_opcion([(t, h) for t, h in SALTOS], lambda h: False)
            if elegido:
                self.saltar_horas(elegido[0])
        # Botón en la esquina: arriba a la derecha desplegado, junto a la hora plegado
        fin = imgui.get_cursor_pos()
        alto_boton = imgui.get_frame_height()
        y_boton = y_hora + 2 if self.reloj_plegado else 6.0
        imgui.set_cursor_pos(imgui.ImVec2(imgui.get_window_width() - alto_boton - 6, y_boton))
        imgui.push_style_color(imgui.Col_.button, imgui.ImVec4(0, 0, 0, 0))
        icono_boton = ICONO["desplegar"] if self.reloj_plegado else ICONO["plegar"]
        if imgui.button(icono_boton + "##plegar_reloj", imgui.ImVec2(alto_boton, alto_boton)):
            self.reloj_plegado = not self.reloj_plegado
        imgui.pop_style_color()
        if imgui.is_item_hovered():
            imgui.set_tooltip("Mostrar el reloj completo" if self.reloj_plegado else "Dejar solo la hora")
        imgui.set_cursor_pos(fin)
        imgui.dummy(imgui.ImVec2(0, 0))
        imgui.end()

    def fracciones_estados(self):
        """Fracción de anchovetas (contando los superindividuos) y de aves vivas en cada estado."""
        peces = {e: 0.0 for e in (NADAR, COMER, PROFUNDIZAR, HUIR, EMIGRAR)}
        total = 0.0
        for cardumen in self.sim.cardumenes:
            for estado in peces:
                peces[estado] += float(cardumen.peces[cardumen.estados == estado].sum())
            total += float(cardumen.peces.sum())
        peces = {e: v / max(total, 1.0) for e, v in peces.items()}
        aves = self.sim.aves
        vivas = max(aves.vivas(), 1)
        estados_aves = {e: float(np.sum(aves.estados == e)) / vivas
                        for e in (BUSCAR, RECLUTAR, ZAMBULLIRSE, VOLVER, DESCANSAR)}
        return peces, estados_aves

    def zonas_del_agua(self):
        """
        Las tres zonas del agua con su rango de profundidad, temperatura (del
        perfil del escenario), oxígeno y la fracción de anchovetas en cada una.
        El oxígeno es el del modelo: sobre la oxiclina hay al menos 0.8 mL/L y
        debajo menos (umbral de Bertrand et al. 2010).
        """
        amb = self.sim.ambiente
        oxiclina = amb.profundidad_oxiclina
        fondo = amb.profundidad_fondo
        piso = amb.piso()
        isoterma = self.isoterma if self.isoterma is not None else 0.0
        isoterma = min(isoterma, piso)
        profundidades = -np.concatenate([c.posiciones[:, 2] for c in self.sim.cardumenes])
        peces = np.concatenate([c.peces for c in self.sim.cardumenes]).astype(float)
        total = max(peces.sum(), 1.0)
        tmax = TEMPERATURA_EVITADA

        def temperatura(z):
            return float(amb.temperatura(-max(z, 0.0)))

        de_noche = not (amb.es_de_dia() or P.ANCHOVETA["evita_calor_de_noche"])
        zonas = [
            {"nombre": f"{tmax:.0f} °C o más" + (" (de noche no la evita)" if de_noche else " (la evita)"),
             "color": COLOR_CALIENTE, "arriba": 0.0, "abajo": isoterma, "oxigeno": "O2 ≥ 0.8 mL/L"},
            {"nombre": "fría y con oxígeno (apta)", "color": COLOR_APTA, "arriba": isoterma, "abajo": piso,
             "oxigeno": "O2 ≥ 0.8 mL/L"},
            {"nombre": "sin oxígeno (bajo la oxiclina)", "color": COLOR_SIN_OXIGENO, "arriba": oxiclina,
             "abajo": fondo, "oxigeno": "O2 < 0.8 mL/L"},
        ]
        # Qué decir de cada zona cuando no existe
        sin_zona = [f"no hay: toda el agua está bajo {tmax:.0f} °C",
                    f"no hay: el agua de {tmax:.0f} °C o más llega al fondo",
                    f"no hay: la oxiclina ({oxiclina:.0f} m) está bajo el fondo ({fondo:.0f} m)"]
        for zona, vacia in zip(zonas, sin_zona):
            arriba, abajo = zona["arriba"], zona["abajo"]
            zona["existe"] = abajo > arriba
            dentro = (profundidades >= arriba) & (profundidades < abajo)
            zona["fraccion"] = float(peces[dentro].sum()) / total
            if zona["existe"]:
                zona["detalle"] = (f"{arriba:.0f}-{abajo:.0f} m  ·  {temperatura(arriba):.1f} a "
                                   f"{temperatura(abajo):.1f} °C  ·  {zona['oxigeno']}")
            else:
                zona["detalle"] = vacia
        return zonas

    # ------------------------------------------------------------------
    def guardar_captura(self, ruta=None):
        """Guarda la ventana actual como PNG y devuelve la ruta."""
        if ruta is None:
            os.makedirs(CARPETA_CAPTURAS, exist_ok=True)
            nombre = self.nombre_escenario().replace(" ", "_").replace(",", "")
            ruta = os.path.join(CARPETA_CAPTURAS, f"{nombre}_t{self.sim.tiempo / 60:04.1f}min.png")
        os.makedirs(os.path.dirname(os.path.abspath(ruta)), exist_ok=True)
        pixeles = glReadPixels(0, 0, ANCHO, ALTO, GL_RGB, GL_UNSIGNED_BYTE)
        imagen = pygame.image.frombuffer(pixeles, (ANCHO, ALTO), "RGB")
        pygame.image.save(pygame.transform.flip(imagen, False, True), ruta)
        return ruta

    def atender_evento(self, evento):
        """
        Mouse y teclado sobre la escena (lo que cae sobre un panel ya lo atendió
        ImGui). Devuelve False si hay que cerrar la ventana.
        """
        if evento.type == pygame.QUIT:
            return False
        if evento.type in (pygame.VIDEORESIZE, pygame.WINDOWSIZECHANGED):
            ajustar_tamano(*pygame.display.get_window_size())
        elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            if self.sobre_escena(evento.pos[0]):
                self.arrastrando_camara = True
                self.presionado_en = evento.pos
        elif evento.type == pygame.MOUSEBUTTONUP and evento.button == 1:
            # Un clic sin arrastrar sobre la escena elige qué seguir
            if (self.presionado_en is not None and
                    math.hypot(evento.pos[0] - self.presionado_en[0], evento.pos[1] - self.presionado_en[1]) < 5):
                self.seleccionar(*evento.pos)
            self.arrastrando_camara = False
            self.presionado_en = None
        elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 3:
            if self.sobre_escena(evento.pos[0]):
                self.desplazando_camara = True
        elif evento.type == pygame.MOUSEBUTTONUP and evento.button == 3:
            self.desplazando_camara = False
        elif evento.type == pygame.MOUSEMOTION and self.desplazando_camara:
            # La escena acompaña al mouse, como al arrastrar un mapa
            self.desplazar_camara(-evento.rel[0], evento.rel[1])
        elif evento.type == pygame.MOUSEMOTION and self.arrastrando_camara:
            self.camara[0] -= evento.rel[0] * 0.01
            self.camara[1] = min(max(self.camara[1] + evento.rel[1] * 0.01, -1.2), 1.5)
        elif evento.type == pygame.MOUSEWHEEL:
            if self.sobre_escena(pygame.mouse.get_pos()[0]):
                self.camara[2] = min(max(self.camara[2] * (0.9 if evento.y > 0 else 1.1), 30.0), 3000.0)
        elif evento.type == pygame.KEYDOWN:
            return self.atender_tecla(evento.key)
        return True

    def atender_tecla(self, tecla):
        """Atajos de teclado (los mismos que los botones)."""
        escenarios = {pygame.K_1: "normal", pygame.K_2: "nino_moderado", pygame.K_3: "nino_fuerte"}
        velocidades = [1, 4, 16, 64]
        if tecla == pygame.K_ESCAPE:
            return False
        if tecla == pygame.K_SPACE:
            self.alternar_pausa()
        elif tecla in (pygame.K_PLUS, pygame.K_KP_PLUS, pygame.K_EQUALS):
            indice = velocidades.index(self.pasos_por_cuadro)
            self.pasos_por_cuadro = velocidades[min(indice + 1, len(velocidades) - 1)]
        elif tecla in (pygame.K_MINUS, pygame.K_KP_MINUS):
            indice = velocidades.index(self.pasos_por_cuadro)
            self.pasos_por_cuadro = velocidades[max(indice - 1, 0)]
        elif tecla in escenarios:
            self.elegir_escenario(escenarios[tecla])
        elif tecla == pygame.K_e:
            self.alternar_realce()
        elif tecla == pygame.K_c:
            self.alternar_contagio()
        elif tecla == pygame.K_t:
            self.cambiar_seguimiento()
        elif tecla == pygame.K_r:
            self.crear()
        elif tecla == pygame.K_f:
            print("Captura guardada en", self.guardar_captura())
        elif tecla == pygame.K_HOME:
            self.desplazamiento = np.zeros(3)
        elif tecla == pygame.K_F11:
            pygame.display.toggle_fullscreen()
            ajustar_tamano(*pygame.display.get_window_size())
        return True

    def desplazar_con_flechas(self, quiere_teclado):
        """Mientras se mantiene una flecha, la cámara se desplaza en el plano de la pantalla."""
        if quiere_teclado:
            return
        teclas = pygame.key.get_pressed()
        derecha = float(teclas[pygame.K_RIGHT]) - float(teclas[pygame.K_LEFT])
        arriba = float(teclas[pygame.K_UP]) - float(teclas[pygame.K_DOWN])
        if derecha or arriba:
            self.desplazar_camara(8.0 * derecha, 8.0 * arriba)

    def actualizar(self):
        """Avanza la simulación lo que toca en este cuadro."""
        if self.avance_objetivo is not None:
            # Avance rápido: ~0.5 s de cálculo por cuadro para que la ventana siga respondiendo
            restante = int(math.ceil((self.avance_objetivo - self.sim.tiempo) / self.sim.dt - 1e-6))
            self.avanzar(min(max(restante, 0), 100))
            if restante <= 100:
                self.avance_objetivo = None
        elif not self.pausa:
            self.avanzar(self.pasos_por_cuadro)


def ajustar_tamano(ancho, alto):
    """Nuevo tamaño de la ventana (al maximizarla o estirarla)."""
    global ANCHO, ALTO
    ANCHO, ALTO = max(int(ancho), ANCHO_PANEL + 200), max(int(alto), 400)


def iniciar_ventana(pantalla=0):
    """
    Abre la ventana de OpenGL en el monitor indicado, con mezcla de
    transparencias y prueba de profundidad. Si el monitor es más chico que la
    ventana (por ejemplo, uno en vertical), la ventana se achica para caber.
    """
    global ANCHO, ALTO
    pygame.init()
    tamanos = pygame.display.get_desktop_sizes()
    pantalla = min(max(pantalla, 0), len(tamanos) - 1)
    ancho_pantalla, alto_pantalla = tamanos[pantalla]
    ANCHO = min(ANCHO, ancho_pantalla - 40)
    ALTO = min(ALTO, alto_pantalla - 120)
    pygame.display.set_mode((ANCHO, ALTO), pygame.DOUBLEBUF | pygame.OPENGL | pygame.RESIZABLE,
                            display=pantalla)
    glEnable(GL_DEPTH_TEST)
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    glEnable(GL_POINT_SMOOTH)


def main():
    """Abre el visor; con --captura corre --minutos sin modo interactivo y guarda una imagen."""
    parser = argparse.ArgumentParser(description="Visor 3D del modelo anchoveta-aves")
    parser.add_argument("--escenario", default="normal", choices=list(P.ESCENARIOS))
    parser.add_argument("--aves", type=int, default=60)
    parser.add_argument("--semilla", type=int, default=1)
    parser.add_argument("--pantalla", type=int, default=0, help="monitor donde se abre la ventana (0, 1, ...)")
    parser.add_argument("--captura", help="corre --minutos, guarda la imagen en esta ruta y sale")
    parser.add_argument("--minutos", type=float, default=5.0)
    parser.add_argument("--sin-realce", action="store_true")
    parser.add_argument("--sin-contagio", action="store_true")
    parser.add_argument("--hora", type=float, help="hora de inicio (por defecto la de parametros.py)")
    parser.add_argument("--intensidad", type=float, help="intensidad de El Niño de 0 a 1 (reemplaza al escenario)")
    parser.add_argument("--giro", type=float, help="giro de la cámara en grados")
    parser.add_argument("--inclinacion", type=float, help="inclinación de la cámara en grados")
    parser.add_argument("--distancia", type=float, help="distancia de la cámara en metros")
    parser.add_argument("--seguir", type=int, help="grupo de anchovetas que sigue la cámara (1 = el mayor)")
    parser.add_argument("--segundos", type=float,
                        help="cierra la ventana tras estos segundos e imprime los cuadros por segundo medios")
    parser.add_argument("--velocidad", type=int, default=1, choices=[1, 4, 16, 64], help="pasos por cuadro")
    parser.add_argument("--migracion", action="store_true",
                        help="al empezar, hace lo mismo que el botón Migración a la costa")
    args = parser.parse_args()

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    iniciar_ventana(args.pantalla)
    pygame.display.set_caption("Visor 3D: anchoveta frente a guanay y piquero")
    renderizador = iniciar_imgui()
    visor = Visor(args)
    visor.pasos_por_cuadro = args.velocidad
    if args.hora is not None or args.intensidad is not None:
        if args.hora is not None:
            visor.hora_inicio = args.hora
        if args.intensidad is not None:
            visor.fijar_objetivo_nino(args.intensidad)
        visor.crear()
    if args.migracion:
        visor.migracion()
    if args.giro is not None:
        visor.camara[0] = math.radians(args.giro)
    if args.inclinacion is not None:
        visor.camara[1] = math.radians(args.inclinacion)

    io = imgui.get_io()
    if args.seguir is not None:
        visor.fijar_seguimiento(args.seguir - 1)
    if args.distancia is not None:
        visor.camara[2] = args.distancia
    # Con --captura: corre los minutos pedidos sin ventana interactiva, dibuja
    # unos cuadros (ImGui necesita uno para medir los paneles) y guarda la imagen
    cuadros_captura = None
    if args.captura:
        visor.avanzar(int(round(args.minutos * 60.0 / visor.sim.dt)))
        if args.seguir is not None:
            visor.fijar_seguimiento(args.seguir - 1)
        cuadros_captura = 4
    reloj = pygame.time.Clock()
    inicio = ultimo = time.perf_counter()
    cuadros = 0
    corriendo = True
    while corriendo:
        if args.segundos is not None and time.perf_counter() - inicio >= args.segundos:
            print(f"{cuadros} cuadros en {args.segundos:.0f} s: {cuadros / args.segundos:.1f} cuadros/s "
                  f"(x{visor.pasos_por_cuadro}, {args.aves} aves, {visor.nombre_escenario()}, "
                  f"t = {visor.sim.tiempo / 60:.1f} min simulados)")
            break
        cuadros += 1
        for evento in pygame.event.get():
            renderizador.process_event(evento)
            # Lo que cae sobre un panel de ImGui no mueve la cámara
            if io.want_capture_mouse and evento.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEWHEEL):
                continue
            if io.want_capture_keyboard and evento.type == pygame.KEYDOWN:
                continue
            corriendo = visor.atender_evento(evento) and corriendo
        visor.desplazar_con_flechas(io.want_capture_keyboard)
        io.display_size = imgui.ImVec2(ANCHO, ALTO)
        renderizador.process_inputs()
        imgui.new_frame()
        visor.interfaz()
        if cuadros_captura is None:
            visor.actualizar()
        visor.dibujar()
        imgui.render()
        renderizador.render(imgui.get_draw_data())
        if cuadros_captura is not None:
            cuadros_captura -= 1
            if cuadros_captura == 0:
                print("Guardado", visor.guardar_captura(args.captura))
                break
        pygame.display.flip()
        ahora = time.perf_counter()
        visor.cuadros_por_segundo = 0.9 * visor.cuadros_por_segundo + 0.1 / max(ahora - ultimo, 1e-6)
        ultimo = ahora
        reloj.tick(60)
    pygame.quit()


if __name__ == "__main__":
    main()
