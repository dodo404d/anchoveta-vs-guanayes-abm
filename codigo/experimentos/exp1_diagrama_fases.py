"""
Experimento 1: estados colectivos del cardumen, sin depredadores y en espacio
abierto, como en Couzin et al. (2002).

Tres partes, todas con réplicas:
  series      p y m en el tiempo para cuatro combinaciones representativas.
  diagrama    barrido de (delta_ro, delta_ra) de 0 a 15 (Fig. 3 del paper).
  histeresis  memoria colectiva: ro sube y luego baja sin reiniciar (Fig. 4).

Ejecutar desde la raíz del proyecto:
    python codigo/experimentos/exp1_diagrama_fases.py            (todo)
    python codigo/experimentos/exp1_diagrama_fases.py figuras    (solo figuras)

Los resultados van a resultados/exp1/*.csv. El diagrama se guarda combinación
por combinación: si se interrumpe, al volver a ejecutar continúa donde quedó.
"""

import os

# Cada proceso usa un solo hilo de álgebra lineal: el paralelismo es por procesos
for variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(variable, "1")

import argparse
import csv
import sys
from multiprocessing import Pool

import numpy as np

RAIZ = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(RAIZ, "codigo", "modelo"))

import anchoveta as A  # noqa: E402
import metricas as M   # noqa: E402
import parametros as P  # noqa: E402

SALIDA = os.path.join(RAIZ, "resultados", "exp1")
FIGURAS = os.path.join(RAIZ, "figuras")

SEMILLA = 2026
NUMERO = 100            # peces por réplica, como en la Fig. 3 [fuente]
REPLICAS = 30           # como en la Fig. 3 [fuente]
PASOS = 5000            # el paper llega al estado estable antes de 5000 [fuente]
VENTANA = 1000          # se promedia sobre los últimos pasos [supuesto]
CADA = 50               # pasos entre mediciones dentro de la ventana [supuesto]
VALORES = range(0, 16)  # delta_ro y delta_ra, paso 1 [supuesto: el paper no lo dice]

# Combinaciones representativas (las de la prueba 02): (delta_ro, delta_ra)
ESTADOS = {
    "Enjambre": (0.0, 10.0),
    "Toro": (1.5, 14.0),
    "Paralelo dinámico": (5.0, 10.0),
    "Muy paralelo": (12.0, 10.0),
}

# Histéresis (Fig. 4): ra = 14 fijo y ro variable; paso de ro [supuesto]
RA_HISTERESIS = 14.0
RO_HISTERESIS = np.arange(1.0, 5.501, 0.25)
REPLICAS_HISTERESIS = 15   # [fuente]
PASOS_HISTERESIS = 2000    # por cada valor de ro [fuente]


def generador_de(*claves):
    """Generador reproducible para una parte y combinación del experimento."""
    return np.random.default_rng(np.random.SeedSequence([SEMILLA] + [int(c) for c in claves]))


def inicio(delta_ro, delta_ra, generador, replicas, numero=NUMERO):
    """Estado inicial: esfera pequeña donde los peces pueden percibirse."""
    rr = P.CARDUMEN["radio_repulsion"]
    radio = min(P.CARDUMEN["radio_inicial_100"] * (numero / 100.0) ** (1.0 / 3.0),
                rr + delta_ro + delta_ra)
    return A.condicion_inicial(numero, radio, generador, replicas=replicas)


def numero_de_grupos(posiciones, direcciones, delta_ro, delta_ra):
    """Grupos de cada réplica (lista)."""
    ra = P.CARDUMEN["radio_repulsion"] + delta_ro + delta_ra
    return [M.grupos(posiciones[r], direcciones[r], ra, P.CARDUMEN["campo_percepcion"])[0]
            for r in range(len(posiciones))]


def correr_combinacion(tarea):
    """Todas las réplicas de una casilla del diagrama. Devuelve filas para el CSV."""
    delta_ro, delta_ra, replicas, pasos = tarea
    generador = generador_de(1, delta_ro, delta_ra)
    x, v = inicio(delta_ro, delta_ra, generador, replicas)
    suma_p = np.zeros(replicas)
    suma_m = np.zeros(replicas)
    mediciones = 0
    for t in range(1, pasos + 1):
        x, v = A.paso_libre(x, v, delta_ro, delta_ra, generador)
        if t > pasos - VENTANA and t % CADA == 0:
            suma_p += M.polarizacion(v)
            suma_m += M.momento_angular(x, v)
            mediciones += 1
    grupos = numero_de_grupos(x, v, delta_ro, delta_ra)
    return [[delta_ro, delta_ra, r, f"{suma_p[r] / mediciones:.4f}",
             f"{suma_m[r] / mediciones:.4f}", grupos[r]] for r in range(replicas)]


def correr_serie(tarea):
    """p y m cada 10 pasos para un estado representativo, con todas sus réplicas."""
    indice, nombre, replicas, pasos = tarea
    delta_ro, delta_ra = ESTADOS[nombre]
    generador = generador_de(2, indice)
    x, v = inicio(delta_ro, delta_ra, generador, replicas)
    filas = []
    for t in range(0, pasos + 1):
        if t % 10 == 0:
            p = M.polarizacion(v)
            m = M.momento_angular(x, v)
            filas.append([nombre, f"{t * P.CARDUMEN['paso_tiempo']:.1f}",
                          f"{p.mean():.4f}", f"{np.percentile(p, 10):.4f}", f"{np.percentile(p, 90):.4f}",
                          f"{m.mean():.4f}", f"{np.percentile(m, 10):.4f}", f"{np.percentile(m, 90):.4f}"])
        if t < pasos:
            x, v = A.paso_libre(x, v, delta_ro, delta_ra, generador)
    grupos = numero_de_grupos(x, v, delta_ro, delta_ra)
    fragmentadas = sum(g > 1 for g in grupos)
    return nombre, filas, fragmentadas


def correr_histeresis(replicas):
    """ro sube y después baja, conservando posiciones y rumbos entre valores."""
    generador = generador_de(3)
    rr = P.CARDUMEN["radio_repulsion"]
    x, v = inicio(RO_HISTERESIS[0] - rr, RA_HISTERESIS - RO_HISTERESIS[0], generador, replicas)
    filas = []
    for sentido, valores in (("sube", RO_HISTERESIS), ("baja", RO_HISTERESIS[::-1])):
        for ro in valores:
            delta_ro = ro - rr
            delta_ra = RA_HISTERESIS - ro
            suma_p = np.zeros(replicas)
            suma_m = np.zeros(replicas)
            mediciones = 0
            for t in range(1, PASOS_HISTERESIS + 1):
                x, v = A.paso_libre(x, v, delta_ro, delta_ra, generador)
                if t > PASOS_HISTERESIS - 500 and t % CADA == 0:
                    suma_p += M.polarizacion(v)
                    suma_m += M.momento_angular(x, v)
                    mediciones += 1
            grupos = numero_de_grupos(x, v, delta_ro, delta_ra)
            for r in range(replicas):
                filas.append([sentido, f"{ro:.2f}", r, f"{suma_p[r] / mediciones:.4f}",
                              f"{suma_m[r] / mediciones:.4f}", grupos[r]])
        print(f"histéresis: terminó el recorrido que {sentido}", flush=True)
    return filas


def escribir_csv(ruta, encabezado, filas):
    """Escribe un CSV completo."""
    with open(ruta, "w", newline="", encoding="utf-8") as archivo:
        escritor = csv.writer(archivo, lineterminator="\n")
        escritor.writerow(encabezado)
        escritor.writerows(filas)


def leer_csv(ruta):
    """Lee un CSV como lista de diccionarios."""
    with open(ruta, encoding="utf-8") as archivo:
        return list(csv.DictReader(archivo))


def parte_series(grupo, replicas, pasos):
    """Corre los cuatro estados representativos y guarda sus series."""
    tareas = [(i, nombre, replicas, pasos) for i, nombre in enumerate(ESTADOS)]
    resultados = grupo.map(correr_serie, tareas)
    filas = [fila for _, filas_estado, _ in resultados for fila in filas_estado]
    escribir_csv(os.path.join(SALIDA, "series.csv"),
                 ["estado", "tiempo_s", "p_media", "p_p10", "p_p90", "m_media", "m_p10", "m_p90"], filas)
    escribir_csv(os.path.join(SALIDA, "series_fragmentacion.csv"),
                 ["estado", "delta_ro", "delta_ra", "replicas", "replicas_fragmentadas"],
                 [[n, ESTADOS[n][0], ESTADOS[n][1], replicas, f] for n, _, f in resultados])
    print("series: listas", flush=True)


def parte_diagrama(grupo, replicas, pasos, valores):
    """Barre la rejilla y guarda cada casilla apenas termina."""
    ruta = os.path.join(SALIDA, "diagrama_fases.csv")
    encabezado = ["delta_ro", "delta_ra", "replica", "p", "m", "grupos"]
    hechas = leer_csv(ruta) if os.path.exists(ruta) else []
    listas = {(int(f["delta_ro"]), int(f["delta_ra"])) for f in hechas}
    tareas = [(dro, dra, replicas, pasos) for dro in valores for dra in valores
              if (dro, dra) not in listas]
    print(f"diagrama: {len(tareas)} casillas por correr ({len(listas)} ya hechas)", flush=True)
    if not os.path.exists(ruta):
        escribir_csv(ruta, encabezado, [])
    for numero, filas in enumerate(grupo.imap_unordered(correr_combinacion, tareas), 1):
        with open(ruta, "a", newline="", encoding="utf-8") as archivo:
            csv.writer(archivo, lineterminator="\n").writerows(filas)
        if numero % 16 == 0 or numero == len(tareas):
            print(f"diagrama: {numero}/{len(tareas)}", flush=True)
    # Orden fijo, para que el archivo no dependa de qué proceso terminó primero
    filas = sorted(leer_csv(ruta), key=lambda f: (int(f["delta_ro"]), int(f["delta_ra"]), int(f["replica"])))
    escribir_csv(ruta, encabezado, [[f[c] for c in encabezado] for f in filas])


# ----------------------------------------------------------------------
# Figuras
# ----------------------------------------------------------------------
AZUL = "#257de0"
NARANJA = "#f47230"
TINTA = "#666666"
RAMPA = ["#f4f9ff", "#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]


def figura_series(plt):
    """p y m en el tiempo, media y banda 10-90 % entre réplicas."""
    filas = leer_csv(os.path.join(SALIDA, "series.csv"))
    fig, ejes = plt.subplots(2, 2, figsize=(10, 6.4), sharex=True, sharey=True)
    for eje, (nombre, (dro, dra)) in zip(ejes.flat, ESTADOS.items()):
        datos = [f for f in filas if f["estado"] == nombre]
        t = np.array([float(f["tiempo_s"]) for f in datos])
        for clave, color, etiqueta in (("p", AZUL, "polarización p"), ("m", NARANJA, "momento angular m")):
            media = np.array([float(f[clave + "_media"]) for f in datos])
            bajo = np.array([float(f[clave + "_p10"]) for f in datos])
            alto = np.array([float(f[clave + "_p90"]) for f in datos])
            eje.fill_between(t, bajo, alto, color=color, alpha=0.18, linewidth=0)
            eje.plot(t, media, color=color, linewidth=2, label=etiqueta)
        eje.set_title(f"{nombre} (Δro = {dro:g}, Δra = {dra:g})", fontsize=10)
        eje.set_ylim(0, 1.02)
        eje.grid(color="#e7e7e7", linewidth=0.8)
    for eje in ejes[1]:
        eje.set_xlabel("tiempo [s]")
    fig.legend(*ejes[0, 0].get_legend_handles_labels(), loc="upper center", ncol=2, frameon=False)
    fig.text(0.5, 0.005, "Línea: media de las réplicas. Banda: percentiles 10 a 90.",
             ha="center", fontsize=8, color=TINTA)
    fig.tight_layout(rect=(0, 0.02, 1, 0.94))
    fig.savefig(os.path.join(FIGURAS, "f02_series_estados.png"), dpi=150)
    plt.close(fig)


def resumir_diagrama():
    """
    Matrices (delta_ro x delta_ra) de p, m y fracción de réplicas fragmentadas.
    Como en el paper, p y m promedian solo las réplicas que no se fragmentaron.
    """
    filas = leer_csv(os.path.join(SALIDA, "diagrama_fases.csv"))
    ro = sorted({int(f["delta_ro"]) for f in filas})
    ra = sorted({int(f["delta_ra"]) for f in filas})
    p = np.full((len(ro), len(ra)), np.nan)
    m = np.full_like(p, np.nan)
    fragmentado = np.full_like(p, np.nan)
    casillas = {}
    for f in filas:
        casillas.setdefault((int(f["delta_ro"]), int(f["delta_ra"])), []).append(f)
    for (dro, dra), replicas in casillas.items():
        i, j = ro.index(dro), ra.index(dra)
        enteras = [f for f in replicas if int(f["grupos"]) == 1]
        fragmentado[i, j] = 1.0 - len(enteras) / len(replicas)
        if fragmentado[i, j] <= 0.5:
            p[i, j] = np.mean([float(f["p"]) for f in enteras])
            m[i, j] = np.mean([float(f["m"]) for f in enteras])
    return ro, ra, p, m, fragmentado


def figura_diagrama(plt):
    """Mapas de p y m sobre (delta_ro, delta_ra), como la Fig. 3 del paper."""
    from matplotlib.colors import LinearSegmentedColormap
    from matplotlib.patches import Patch, Rectangle
    ro, ra, p, m, _ = resumir_diagrama()
    mapa = LinearSegmentedColormap.from_list("azules", RAMPA)
    bordes_ro = np.arange(len(ro) + 1) - 0.5
    bordes_ra = np.arange(len(ra) + 1) - 0.5
    fig, ejes = plt.subplots(1, 2, figsize=(11, 5), sharey=True)
    marcas = {"A": "Enjambre", "B": "Toro", "C": "Paralelo dinámico", "D": "Muy paralelo"}
    for eje, matriz, titulo in ((ejes[0], p, "Polarización p"), (ejes[1], m, "Momento angular m")):
        malla = eje.pcolormesh(bordes_ro, bordes_ra, np.ma.masked_invalid(matriz.T),
                               cmap=mapa, vmin=0, vmax=1)
        for i in range(len(ro)):
            for j in range(len(ra)):
                if np.isnan(matriz[i, j]):
                    eje.add_patch(Rectangle((i - 0.5, j - 0.5), 1, 1, facecolor="#e7e7e7",
                                            edgecolor="#a0a0a0", hatch="////", linewidth=0))
        for letra, nombre in marcas.items():
            dro, dra = ESTADOS[nombre]
            eje.text(dro, dra, letra, ha="center", va="center", fontsize=10, fontweight="bold",
                     bbox={"boxstyle": "circle,pad=0.2", "fc": "white", "ec": "#191919", "lw": 0.8})
        eje.set_title(titulo)
        eje.set_xlabel("ancho de la zona de orientación Δro")
        eje.set_aspect("equal")
        fig.colorbar(malla, ax=eje, shrink=0.85)
    ejes[0].set_ylabel("ancho de la zona de atracción Δra")
    clave = "   ".join(f"{letra}: {nombre.lower()}" for letra, nombre in marcas.items())
    fig.legend(handles=[Patch(facecolor="#e7e7e7", edgecolor="#a0a0a0", hatch="////",
                              label="se fragmenta en más de la mitad de las réplicas")],
               loc="lower right", frameon=False, fontsize=9)
    fig.text(0.04, 0.035, clave, fontsize=9, color=TINTA)
    fig.tight_layout(rect=(0, 0.11, 1, 0.95))
    fig.savefig(os.path.join(FIGURAS, "f02_diagrama_fases.png"), dpi=150, bbox_inches="tight")
    plt.close(fig)


def figura_histeresis(plt):
    """p y m según ro, al subir y al bajar."""
    filas = leer_csv(os.path.join(SALIDA, "histeresis.csv"))
    fig, ejes = plt.subplots(1, 2, figsize=(10, 3.8), sharex=True, sharey=True)
    for eje, clave, titulo in ((ejes[0], "p", "Polarización p"), (ejes[1], "m", "Momento angular m")):
        for sentido, color, etiqueta in (("sube", AZUL, "ro sube"), ("baja", NARANJA, "ro baja")):
            valores = sorted({float(f["r_o"]) for f in filas})
            media, error = [], []
            for ro in valores:
                datos = [float(f[clave]) for f in filas
                         if f["sentido"] == sentido and float(f["r_o"]) == ro]
                media.append(np.mean(datos))
                error.append(np.std(datos, ddof=1) / np.sqrt(len(datos)))
            eje.errorbar(valores, media, yerr=error, color=color, linewidth=2, marker="o",
                         markersize=4, label=etiqueta)
        eje.set_title(titulo)
        eje.set_xlabel("radio de orientación ro (ra = 14)")
        eje.set_ylim(0, 1.02)
        eje.grid(color="#e7e7e7", linewidth=0.8)
    ejes[0].legend(frameon=False)
    fig.tight_layout()
    fig.savefig(os.path.join(FIGURAS, "f02_histeresis.png"), dpi=150)
    plt.close(fig)


def figuras():
    """Genera las figuras a partir de los CSV que existan."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False,
                         "axes.edgecolor": "#c2c2c2", "xtick.color": TINTA, "ytick.color": TINTA})
    for archivo, funcion in (("series.csv", figura_series), ("diagrama_fases.csv", figura_diagrama),
                             ("histeresis.csv", figura_histeresis)):
        if os.path.exists(os.path.join(SALIDA, archivo)):
            funcion(plt)
            print("figura de", archivo, flush=True)


def main():
    """Lee los argumentos y corre las partes pedidas."""
    analizador = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    analizador.add_argument("parte", nargs="?", default="todo",
                            choices=["todo", "series", "diagrama", "histeresis", "figuras"])
    analizador.add_argument("--procesos", type=int, default=os.cpu_count())
    analizador.add_argument("--replicas", type=int, default=REPLICAS)
    analizador.add_argument("--pasos", type=int, default=PASOS)
    args = analizador.parse_args()
    os.makedirs(SALIDA, exist_ok=True)
    os.makedirs(FIGURAS, exist_ok=True)

    if args.parte in ("todo", "series", "diagrama"):
        with Pool(args.procesos) as grupo:
            if args.parte in ("todo", "series"):
                parte_series(grupo, args.replicas, args.pasos)
            if args.parte in ("todo", "diagrama"):
                parte_diagrama(grupo, args.replicas, args.pasos, VALORES)
    if args.parte in ("todo", "histeresis"):
        filas = correr_histeresis(min(args.replicas, REPLICAS_HISTERESIS))
        escribir_csv(os.path.join(SALIDA, "histeresis.csv"),
                     ["sentido", "r_o", "replica", "p", "m", "grupos"], filas)
    figuras()


if __name__ == "__main__":
    main()
