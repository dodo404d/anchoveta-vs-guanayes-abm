"""
Experimento 3: realce local en las aves (fase 4).

Dos partes, con réplicas:
  realce      escenario normal, de día: 10, 50 y 150 aves, con y sin realce
              local. ¿Las aves forman bandadas y comen más cuando ven a otras
              aves zambulléndose?
  escenarios  una simulación completa (60 aves, con realce) en los tres
              escenarios de El Niño.

Ejecutar desde la raíz del proyecto:
    python codigo/experimentos/exp3_realce_local.py              (todo)
    python codigo/experimentos/exp3_realce_local.py figuras      (solo figuras)

Resultados en resultados/exp3/*.csv y figuras/f04_*.png.
"""

import os

for variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(variable, "1")

import argparse
import csv
import sys
from multiprocessing import Pool

import numpy as np

RAIZ = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(RAIZ, "codigo", "modelo"))

from aves import ZAMBULLIRSE  # noqa: E402
from simulacion import Simulacion  # noqa: E402

SALIDA = os.path.join(RAIZ, "resultados", "exp3")
FIGURAS = os.path.join(RAIZ, "figuras")

SEMILLA = 2028
REPLICAS = 30
PASOS = 6000                # 10 min simulados, de día [supuesto]
CADA = 100                  # pasos entre mediciones (10 s)
NUMEROS_AVES = (10, 50, 150)  # como la prueba 04 [supuesto]
AVES_ESCENARIOS = 60        # dentro del rango del plan (60-150) [supuesto]
ESCENARIOS = {"normal": "Normal", "nino_moderado": "El Niño moderado", "nino_fuerte": "El Niño fuerte"}


def semilla_de(*claves):
    """Semilla reproducible para una parte y combinación del experimento."""
    return np.random.SeedSequence([SEMILLA] + [int(c) for c in claves]).generate_state(1)[0]


def correr(escenario, numero_aves, realce, semilla):
    """Una corrida. Devuelve el resumen (diccionario) y la serie en el tiempo."""
    sim = Simulacion(escenario, numero_aves, semilla=semilla, realce=realce)
    pasos_zambullendo = 0.0
    pasos_vivas = 0.0
    bandadas = []
    serie = []
    for t in range(1, PASOS + 1):
        sim.paso()
        aves = sim.aves
        vivas = aves.vivas()
        pasos_zambullendo += np.sum(aves.estados == ZAMBULLIRSE)
        pasos_vivas += vivas
        if t % CADA == 0:
            bandadas.extend(sim.bandadas())
            serie.append([t * sim.dt, np.sum(aves.estados == ZAMBULLIRSE) / max(vivas, 1),
                          aves.capturas.sum() / numero_aves, sim.profundidad_media()])
    aves = sim.aves
    encontraron = ~np.isnan(aves.primer_hallazgo)
    resumen = {
        "fraccion_comiendo": pasos_zambullendo / max(pasos_vivas, 1),
        "minuto_primer_hallazgo": np.nanmean(aves.primer_hallazgo) / 60.0 if encontraron.any() else np.nan,
        "fraccion_encontraron": encontraron.mean(),
        "bandada_media": np.mean(bandadas) if bandadas else 0.0,
        "bandada_maxima": max(bandadas) if bandadas else 0,
        "capturas_por_ave": aves.capturas.mean(),
        "aves_vivas": aves.vivas(),
        "peces_capturados_fraccion": 1.0 - sum(c.total_peces() for c in sim.cardumenes) / sim.peces_iniciales,
        "profundidad_media_m": sim.profundidad_media(),
    }
    return resumen, np.array(serie)


def tarea_realce(tarea):
    """Una réplica de la parte de realce."""
    numero_aves, realce, replica = tarea
    resumen, serie = correr("normal", numero_aves, realce, semilla_de(1, numero_aves, int(realce), replica))
    return numero_aves, realce, replica, resumen, serie


def tarea_escenario(tarea):
    """Una réplica de la parte de escenarios."""
    indice, escenario, replica = tarea
    resumen, serie = correr(escenario, AVES_ESCENARIOS, True, semilla_de(2, indice, replica))
    return escenario, replica, resumen, serie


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


CLAVES = ["fraccion_comiendo", "minuto_primer_hallazgo", "fraccion_encontraron", "bandada_media",
          "bandada_maxima", "capturas_por_ave", "aves_vivas", "peces_capturados_fraccion", "profundidad_media_m"]


def formato(valor):
    """Número con 4 decimales o vacío si no existe."""
    return "" if valor is None or (isinstance(valor, float) and np.isnan(valor)) else f"{valor:.4f}"


def series_csv(ruta, grupos):
    """Guarda la media y los percentiles 10-90 de las series por grupo."""
    filas = []
    for clave, series in grupos.items():
        datos = np.stack(series)
        media = datos.mean(axis=0)
        p10 = np.percentile(datos, 10, axis=0)
        p90 = np.percentile(datos, 90, axis=0)
        for k in range(datos.shape[1]):
            filas.append(list(clave) + [f"{media[k, 0]:.1f}"] +
                         [f"{v:.4f}" for c in (1, 2, 3) for v in (media[k, c], p10[k, c], p90[k, c])])
    return filas


def parte_realce(grupo, replicas):
    """Corre 10, 50 y 150 aves con y sin realce; guarda réplicas, series y pruebas."""
    from scipy.stats import mannwhitneyu
    tareas = [(n, realce, r) for n in NUMEROS_AVES for realce in (False, True) for r in range(replicas)]
    resultados = grupo.map(tarea_realce, tareas)
    escribir_csv(os.path.join(SALIDA, "realce_replicas.csv"), ["aves", "realce", "replica"] + CLAVES,
                 [[n, int(rl), r] + [formato(float(res[c])) for c in CLAVES] for n, rl, r, res, _ in resultados])
    grupos = {}
    for n, rl, _, _, serie in resultados:
        grupos.setdefault((n, int(rl)), []).append(serie)
    escribir_csv(os.path.join(SALIDA, "realce_series.csv"),
                 ["aves", "realce", "tiempo_s", "zambullendo_media", "zambullendo_p10", "zambullendo_p90",
                  "capturas_por_ave_media", "capturas_por_ave_p10", "capturas_por_ave_p90",
                  "profundidad_media", "profundidad_p10", "profundidad_p90"], series_csv(None, grupos))
    # Mann-Whitney por número de aves: con realce frente a sin realce
    pruebas = []
    for n in NUMEROS_AVES:
        for clave, alternativa in (("fraccion_comiendo", "greater"), ("minuto_primer_hallazgo", "less"),
                                   ("bandada_media", "greater"), ("capturas_por_ave", "greater")):
            con = [res[clave] for m, rl, _, res, _ in resultados if m == n and rl and not np.isnan(res[clave])]
            sin = [res[clave] for m, rl, _, res, _ in resultados if m == n and not rl and not np.isnan(res[clave])]
            prueba = mannwhitneyu(con, sin, alternative=alternativa)
            pruebas.append([n, clave, f"{np.mean(sin):.4f}", f"{np.std(sin, ddof=1):.4f}",
                            f"{np.mean(con):.4f}", f"{np.std(con, ddof=1):.4f}", alternativa,
                            f"{prueba.pvalue:.2e}"])
    escribir_csv(os.path.join(SALIDA, "realce_pruebas.csv"),
                 ["aves", "medida", "sin_realce_media", "sin_realce_de", "con_realce_media", "con_realce_de",
                  "hipotesis_con_realce", "p_valor"], pruebas)
    print("realce: listo", flush=True)


def parte_escenarios(grupo, replicas):
    """Corre la simulación completa en los tres escenarios."""
    tareas = [(i, esc, r) for i, esc in enumerate(ESCENARIOS) for r in range(replicas)]
    resultados = grupo.map(tarea_escenario, tareas)
    escribir_csv(os.path.join(SALIDA, "escenarios_replicas.csv"), ["escenario", "replica"] + CLAVES,
                 [[e, r] + [formato(float(res[c])) for c in CLAVES] for e, r, res, _ in resultados])
    grupos = {}
    for e, _, _, serie in resultados:
        grupos.setdefault((e,), []).append(serie)
    escribir_csv(os.path.join(SALIDA, "escenarios_series.csv"),
                 ["escenario", "tiempo_s", "zambullendo_media", "zambullendo_p10", "zambullendo_p90",
                  "capturas_por_ave_media", "capturas_por_ave_p10", "capturas_por_ave_p90",
                  "profundidad_media", "profundidad_p10", "profundidad_p90"], series_csv(None, grupos))
    print("escenarios: listo", flush=True)


# ----------------------------------------------------------------------
# Figuras
# ----------------------------------------------------------------------
TINTA = "#666666"
SIN_REALCE = "#f47230"   # naranja
CON_REALCE = "#257de0"   # azul
COLORES = ["#257de0", "#f47230", "#00b894"]


def figura_realce(plt):
    """Fracción del tiempo comiendo, primer hallazgo y bandada media por número de aves."""
    filas = leer_csv(os.path.join(SALIDA, "realce_replicas.csv"))
    medidas = (("fraccion_comiendo", "fracción del tiempo zambulléndose"),
               ("minuto_primer_hallazgo", "minutos hasta el primer hallazgo"),
               ("bandada_media", "aves por bandada (media)"))
    fig, ejes = plt.subplots(1, 3, figsize=(12, 4))
    generador = np.random.default_rng(0)
    for eje, (clave, titulo) in zip(ejes, medidas):
        for i, n in enumerate(NUMEROS_AVES):
            for desplazamiento, realce, color in ((-0.18, "0", SIN_REALCE), (0.18, "1", CON_REALCE)):
                valores = np.array([float(f[clave]) for f in filas
                                    if f["aves"] == str(n) and f["realce"] == realce and f[clave] != ""])
                x = i + desplazamiento
                eje.scatter(x + generador.uniform(-0.06, 0.06, len(valores)), valores, s=12,
                            color=color, alpha=0.5, edgecolors="white", linewidths=0.4)
                eje.plot([x - 0.12, x + 0.12], [valores.mean()] * 2, color="#191919", linewidth=2)
        eje.set_xticks(range(len(NUMEROS_AVES)))
        eje.set_xticklabels([f"{n} aves" for n in NUMEROS_AVES])
        eje.set_title(titulo, fontsize=10)
        eje.set_ylim(bottom=0)
        eje.grid(axis="y", color="#e7e7e7", linewidth=0.8)
    from matplotlib.lines import Line2D
    leyenda = [Line2D([], [], marker="o", linestyle="", color=SIN_REALCE, label="sin realce local"),
               Line2D([], [], marker="o", linestyle="", color=CON_REALCE, label="con realce local"),
               Line2D([], [], color="#191919", linewidth=2, label="media")]
    fig.legend(handles=leyenda, loc="upper center", ncol=3, frameon=False)
    fig.text(0.5, 0.005, "Escenario normal, de día, 10 min. Cada punto es una réplica.",
             ha="center", fontsize=8, color=TINTA)
    fig.tight_layout(rect=(0, 0.03, 1, 0.9))
    fig.savefig(os.path.join(FIGURAS, "f04_realce_local.png"), dpi=150)
    plt.close(fig)


def figura_escenarios(plt):
    """Capturas por ave en el tiempo y profundidad del cardumen por escenario."""
    filas = leer_csv(os.path.join(SALIDA, "escenarios_series.csv"))
    fig, ejes = plt.subplots(1, 2, figsize=(11, 4))
    for eje, clave, titulo in ((ejes[0], "capturas_por_ave", "anchovetas capturadas por ave"),
                               (ejes[1], "profundidad", "profundidad media del cardumen [m]")):
        for color, (escenario, nombre) in zip(COLORES, ESCENARIOS.items()):
            datos = [f for f in filas if f["escenario"] == escenario]
            t = np.array([float(f["tiempo_s"]) for f in datos]) / 60.0
            media = np.array([float(f[clave + "_media"]) for f in datos])
            bajo = np.array([float(f[clave + "_p10"]) for f in datos])
            alto = np.array([float(f[clave + "_p90"]) for f in datos])
            eje.fill_between(t, bajo, alto, color=color, alpha=0.15, linewidth=0)
            eje.plot(t, media, color=color, linewidth=2, label=nombre)
        eje.set_title(titulo, fontsize=10)
        eje.set_xlabel("tiempo [min]")
        eje.grid(color="#e7e7e7", linewidth=0.8)
    ejes[1].axhline(32.0, color=TINTA, linestyle=":", linewidth=1)
    ejes[1].text(0.2, 30.5, "buceo máximo del guanay (32 m)", fontsize=8, color=TINTA)
    ejes[1].set_ylim(110, 0)
    fig.legend(*ejes[0].get_legend_handles_labels(), loc="upper center", ncol=3, frameon=False)
    fig.text(0.5, 0.005, f"{AVES_ESCENARIOS} aves con realce local, de día. Línea: media; banda: percentiles 10 a 90.",
             ha="center", fontsize=8, color=TINTA)
    fig.tight_layout(rect=(0, 0.03, 1, 0.9))
    fig.savefig(os.path.join(FIGURAS, "f04_escenarios.png"), dpi=150)
    plt.close(fig)


def figuras():
    """Genera las figuras a partir de los CSV que existan."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False,
                         "axes.edgecolor": "#c2c2c2", "xtick.color": TINTA, "ytick.color": TINTA})
    for archivo, funcion in (("realce_replicas.csv", figura_realce), ("escenarios_series.csv", figura_escenarios)):
        if os.path.exists(os.path.join(SALIDA, archivo)):
            funcion(plt)
            print("figura de", archivo, flush=True)


def main():
    """Lee los argumentos y corre las partes pedidas."""
    analizador = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    analizador.add_argument("parte", nargs="?", default="todo", choices=["todo", "realce", "escenarios", "figuras"])
    analizador.add_argument("--procesos", type=int, default=os.cpu_count())
    analizador.add_argument("--replicas", type=int, default=REPLICAS)
    args = analizador.parse_args()
    os.makedirs(SALIDA, exist_ok=True)
    os.makedirs(FIGURAS, exist_ok=True)
    if args.parte != "figuras":
        with Pool(args.procesos) as grupo:
            if args.parte in ("todo", "realce"):
                parte_realce(grupo, args.replicas)
            if args.parte in ("todo", "escenarios"):
                parte_escenarios(grupo, min(args.replicas, 10))
    figuras()


if __name__ == "__main__":
    main()
