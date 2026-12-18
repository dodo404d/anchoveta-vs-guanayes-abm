"""
Experimento 4: barrido de la intensidad de El Niño (fase 5).

Pregunta central: ¿a qué profundidad del hábitat de la anchoveta colapsa la
alimentación de las aves, y es gradual o un umbral?

La intensidad va de 0 (año normal) a 1 (El Niño fuerte). Con ella se hunden
juntas la oxiclina (de 50 a 120 m) y se calienta el agua (perfil interpolado
entre los dos escenarios; el moderado es la intensidad 0.5).
Cada nivel: 60 aves, 3 cardúmenes de 100 agentes, 30 minutos de día, 20 réplicas
(decisiones E1 y E4).

Ejecutar desde la raíz del proyecto:
    python codigo/experimentos/exp4_barrido_nino.py            (todo)
    python codigo/experimentos/exp4_barrido_nino.py figuras    (solo figuras)

Resultados en resultados/exp4/*.csv y figuras/f05_*.png.
"""

import argparse
import os
import sys
from multiprocessing import Pool

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from corridas import RAIZ, SERIE, correr_simulacion, escribir_csv, leer_csv  # noqa: E402

import parametros as P  # noqa: E402

SALIDA = os.path.join(RAIZ, "resultados", "exp4")
FIGURAS = os.path.join(RAIZ, "figuras")

SEMILLA = 2029
REPLICAS = 20            # decisión E1
PASOS = 18000            # 30 min de día (decisión E4)
CADA = 300               # mediciones cada 30 s
NUMERO_AVES = 60         # dentro del rango del plan (60-150) [supuesto]
OXICLINA_NORMAL = P.ESCENARIOS["normal"]["profundidad_oxiclina"]
OXICLINA_FUERTE = P.ESCENARIOS["nino_fuerte"]["profundidad_oxiclina"]
# Oxiclina de 50 a 120 m cada 10 m, más la ventana del guanay (83.25 m,
# intensidad 0.475, la del botón del visor) y el moderado (85 m)
OXICLINAS = (50.0, 60.0, 70.0, 80.0, 83.25, 85.0, 90.0, 100.0, 110.0, 120.0)
RESUMEN = ["capturas_por_ave", "energia_media", "aves_vivas", "anchovetas_vivas", "profundidad_media",
           "polarizacion", "bandada_media", "fraccion_zambullendo", "capturas_guanay", "capturas_piquero"]
TABLA = {"Normal": 50.0, "Ventana del guanay": 83.25, "El Niño moderado": 85.0, "El Niño fuerte": 120.0}


def intensidad_de(oxiclina):
    """Intensidad (0 a 1) que corresponde a una profundidad de oxiclina."""
    return (oxiclina - OXICLINA_NORMAL) / (OXICLINA_FUERTE - OXICLINA_NORMAL)


def tarea(argumentos):
    """Una réplica de un nivel del barrido."""
    indice, oxiclina, replica, pasos = argumentos
    semilla = np.random.SeedSequence([SEMILLA, indice, replica]).generate_state(1)[0]
    resumen, serie = correr_simulacion(NUMERO_AVES, semilla, pasos, CADA, intensidad=intensidad_de(oxiclina))
    return oxiclina, replica, resumen, serie


def correr(grupo, replicas, pasos):
    """Corre el barrido y guarda réplicas, series y la tabla comparativa."""
    tareas = [(i, ox, r, pasos) for i, ox in enumerate(OXICLINAS) for r in range(replicas)]
    resultados = []
    for numero, resultado in enumerate(grupo.imap_unordered(tarea, tareas), 1):
        resultados.append(resultado)
        if numero % 20 == 0:
            print(f"barrido: {numero}/{len(tareas)}", flush=True)
    resultados.sort(key=lambda r: (r[0], r[1]))
    escribir_csv(os.path.join(SALIDA, "barrido_replicas.csv"),
                 ["oxiclina_m", "intensidad", "replica"] + RESUMEN,
                 [[f"{ox:g}", f"{intensidad_de(ox):.3f}", r] + [f"{res[c]:.4f}" for c in RESUMEN]
                  for ox, r, res, _ in resultados])
    filas = []
    for ox in OXICLINAS:
        datos = np.stack([s for o, _, _, s in resultados if o == ox])
        media, p10, p90 = datos.mean(axis=0), np.percentile(datos, 10, axis=0), np.percentile(datos, 90, axis=0)
        for k in range(datos.shape[1]):
            filas.append([f"{ox:g}", f"{media[k, 0]:.0f}"] +
                         [f"{v:.4f}" for c in range(1, len(SERIE)) for v in (media[k, c], p10[k, c], p90[k, c])])
    escribir_csv(os.path.join(SALIDA, "barrido_series.csv"),
                 ["oxiclina_m", "tiempo_s"] + [f"{c}_{s}" for c in SERIE[1:] for s in ("media", "p10", "p90")], filas)
    # Tabla comparativa de los tres escenarios: media ± desviación estándar
    tabla = []
    for nombre, ox in TABLA.items():
        valores = [res for o, _, res, _ in resultados if o == ox]
        tabla.append([nombre, f"{ox:g}"] + [f"{np.mean([v[c] for v in valores]):.3f} ± "
                                            f"{np.std([v[c] for v in valores], ddof=1):.3f}" for c in RESUMEN])
    escribir_csv(os.path.join(SALIDA, "tabla_escenarios.csv"), ["escenario", "oxiclina_m"] + RESUMEN, tabla)
    print("barrido: listo", flush=True)


# ----------------------------------------------------------------------
# Figuras
# ----------------------------------------------------------------------
TINTA = "#666666"
AZUL = "#257de0"
COLORES = ["#257de0", "#f47230", "#00b894"]


def figura_umbral(plt):
    """Capturas por ave y profundidad del cardumen frente a la oxiclina."""
    filas = leer_csv(os.path.join(SALIDA, "barrido_replicas.csv"))
    fig, ejes = plt.subplots(1, 2, figsize=(11, 4.3))
    generador = np.random.default_rng(0)
    for eje, clave, titulo in ((ejes[0], "capturas_por_ave", "anchovetas capturadas por ave en 30 min"),
                               (ejes[1], "profundidad_media", "profundidad media del cardumen [m]")):
        medias = []
        for ox in OXICLINAS:
            valores = np.array([float(f[clave]) for f in filas if float(f["oxiclina_m"]) == ox])
            eje.scatter(ox + generador.uniform(-1.2, 1.2, len(valores)), valores, s=10, color=AZUL,
                        alpha=0.35, edgecolors="none")
            medias.append(valores.mean())
        eje.plot(OXICLINAS, medias, color="#191919", linewidth=2, marker="o", markersize=4, label="media")
        if clave == "capturas_por_ave":
            # Por especie: el contraste de alcance de buceo (guanay 32 m, piquero 10 m)
            for especie, color, estilo in (("guanay", "#f47230", ":"), ("piquero", "#00b894", "--")):
                por_especie = [np.mean([float(f["capturas_" + especie]) for f in filas
                                        if float(f["oxiclina_m"]) == ox]) for ox in OXICLINAS]
                eje.plot(OXICLINAS, por_especie, color=color, linestyle=estilo, linewidth=1.6,
                         marker="s", markersize=3, label=especie)
            eje.legend(frameon=False, fontsize=8, loc="center left")
        eje.set_title(titulo, fontsize=10)
        eje.set_xlabel("oxiclina [m]   (50 normal · 85 moderado · 120 fuerte)")
        eje.grid(color="#e7e7e7", linewidth=0.8)
    ejes[0].set_ylim(bottom=0)
    for especie, estilo in (("guanay", ":"), ("piquero", "--")):
        maximo = P.BUCEO_MAXIMO[especie]
        ejes[1].axhline(maximo, color=TINTA, linestyle=estilo, linewidth=1)
        ejes[1].text(51, maximo - 1.5, f"buceo máximo del {especie} ({maximo:.0f} m)", fontsize=8, color=TINTA)
    ejes[1].plot(OXICLINAS, OXICLINAS, color=TINTA, linewidth=1, linestyle="-.", label="oxiclina")
    fondo = P.VOLUMEN["profundidad_fondo"]
    ejes[1].axhline(fondo, color="#8a6d3b", linewidth=1.4, label=f"fondo marino ({fondo:.0f} m)")
    ejes[1].invert_yaxis()
    ejes[1].legend(frameon=False, fontsize=8, loc="lower left")
    fig.text(0.5, 0.005, f"{NUMERO_AVES} aves, 3 cardúmenes, 30 min de día. Cada punto es una réplica; "
             "la temperatura se interpola junto con la oxiclina.", ha="center", fontsize=8, color=TINTA)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(os.path.join(FIGURAS, "f05_umbral.png"), dpi=150)
    plt.close(fig)


def figura_series(plt):
    """Series en el tiempo de normal, moderado y fuerte."""
    filas = leer_csv(os.path.join(SALIDA, "barrido_series.csv"))
    variables = (("capturas_por_ave", "capturas por ave"), ("energia_media", "energía media de las aves"),
                 ("profundidad_media", "profundidad media del cardumen [m]"), ("polarizacion", "polarización"),
                 ("bandada_media", "aves por bandada"), ("anchovetas_vivas", "fracción de anchovetas que quedan"))
    fig, ejes = plt.subplots(2, 3, figsize=(13, 7), sharex=True)
    for eje, (clave, titulo) in zip(ejes.flat, variables):
        for color, (nombre, ox) in zip(COLORES, TABLA.items()):
            datos = [f for f in filas if float(f["oxiclina_m"]) == ox]
            t = np.array([float(f["tiempo_s"]) for f in datos]) / 60.0
            media = np.array([float(f[clave + "_media"]) for f in datos])
            bajo = np.array([float(f[clave + "_p10"]) for f in datos])
            alto = np.array([float(f[clave + "_p90"]) for f in datos])
            eje.fill_between(t, bajo, alto, color=color, alpha=0.15, linewidth=0)
            eje.plot(t, media, color=color, linewidth=2, label=nombre)
        eje.set_title(titulo, fontsize=10)
        eje.grid(color="#e7e7e7", linewidth=0.8)
    ejes[0, 2].invert_yaxis()
    for eje in ejes[1]:
        eje.set_xlabel("tiempo [min]")
    fig.legend(*ejes[0, 0].get_legend_handles_labels(), loc="upper center", ncol=3, frameon=False)
    fig.text(0.5, 0.005, "Línea: media de 20 réplicas. Banda: percentiles 10 a 90.", ha="center", fontsize=8, color=TINTA)
    fig.tight_layout(rect=(0, 0.02, 1, 0.94))
    fig.savefig(os.path.join(FIGURAS, "f05_series_escenarios.png"), dpi=150)
    plt.close(fig)


def figuras():
    """Genera las figuras a partir de los CSV que existan."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False,
                         "axes.edgecolor": "#c2c2c2", "xtick.color": TINTA, "ytick.color": TINTA})
    if os.path.exists(os.path.join(SALIDA, "barrido_replicas.csv")):
        figura_umbral(plt)
        figura_series(plt)
        print("figuras listas", flush=True)


def main():
    """Lee los argumentos y corre."""
    analizador = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    analizador.add_argument("parte", nargs="?", default="todo", choices=["todo", "figuras"])
    analizador.add_argument("--procesos", type=int, default=os.cpu_count())
    analizador.add_argument("--replicas", type=int, default=REPLICAS)
    analizador.add_argument("--pasos", type=int, default=PASOS)
    args = analizador.parse_args()
    os.makedirs(SALIDA, exist_ok=True)
    os.makedirs(FIGURAS, exist_ok=True)
    if args.parte == "todo":
        with Pool(args.procesos) as grupo:
            correr(grupo, args.replicas, args.pasos)
    figuras()


if __name__ == "__main__":
    main()
