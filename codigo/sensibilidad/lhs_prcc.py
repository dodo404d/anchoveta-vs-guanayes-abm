"""
Análisis de sensibilidad LHS-PRCC (fase 6), como en la PC3 (Marino et al. 2008).

1. Cada parámetro [supuesto] recibe una distribución triangular de ±50 % en
   torno a su valor base (decisión E2); la temperatura máxima de la anchoveta
   usa su rango propio de 17 a 24 °C (decisión A6).
2. Se muestrean N combinaciones con hipercubo latino (scipy.stats.qmc).
3. Cada combinación se corre una vez con 60 aves y 30 min de día, en El Niño
   moderado (intensidad 0.5, donde el umbral de temperatura está en juego) y,
   aparte, en año normal (intensidad 0), para ver qué pesa lejos del umbral.
4. PRCC (correlación parcial de rangos) de cada parámetro con cada salida, en
   varios tiempos, con su p-valor. Un parámetro ficticio, que no entra al
   modelo, sirve de control: su PRCC debe salir cerca de 0 (Marino et al. 2008).

Salidas (decisión E2): capturas por ave, energía media de las aves y polarización.

Ejecutar desde la raíz del proyecto:
    python codigo/sensibilidad/lhs_prcc.py                         (El Niño moderado)
    python codigo/sensibilidad/lhs_prcc.py --escenario normal      (año normal)
    python codigo/sensibilidad/lhs_prcc.py figuras [--escenario normal]   (solo figuras)

Resultados en resultados/lhs_prcc/ (moderado) y resultados/lhs_prcc_normal/, y
figuras f06_*.png (moderado) y f06_*_normal.png. Las corridas se
guardan una por una: si se interrumpe, al volver a ejecutar continúa.
"""

import argparse
import os
import sys
from multiprocessing import Pool

import numpy as np

RAIZ = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(RAIZ, "codigo", "experimentos"))
from corridas import correr_simulacion, escribir_csv, leer_csv  # noqa: E402

import parametros as P  # noqa: E402

FIGURAS = os.path.join(RAIZ, "figuras")
# Escenario del análisis: intensidad, carpeta de resultados, sufijo de figuras y nombre
ESCENARIOS_LHS = {
    "moderado": (0.5, "lhs_prcc", "", "El Niño moderado"),
    "normal": (0.0, "lhs_prcc_normal", "_normal", "año normal"),
}
SALIDA = os.path.join(RAIZ, "resultados", "lhs_prcc")
SUFIJO = ""
NOMBRE_ESCENARIO = "El Niño moderado"

SEMILLA = 2030
MUESTRAS = 100           # decisión E2 (150 bajado a 100 por tiempo); Marino et al. 2008 piden N > (4/3) K
PASOS = 18000            # 30 min de día, como el experimento 4
CADA = 3000              # PRCC cada 5 min
NUMERO_AVES = 60
INTENSIDAD = 0.5         # se cambia con --escenario
SALIDAS = {"capturas_por_ave": 2, "energia_media": 3, "polarizacion": 6}   # columnas de la serie
ALFA = 0.01              # nivel de significancia


def configurar(escenario):
    """Fija la intensidad, la carpeta de resultados y el sufijo de figuras del escenario."""
    global INTENSIDAD, SALIDA, SUFIJO, NOMBRE_ESCENARIO
    intensidad, carpeta, SUFIJO, NOMBRE_ESCENARIO = ESCENARIOS_LHS[escenario]
    INTENSIDAD = intensidad
    SALIDA = os.path.join(RAIZ, "resultados", carpeta)


def base(*clave):
    """Valor base de un parámetro de parametros.py."""
    tabla = getattr(P, clave[0])
    for parte in clave[1:]:
        tabla = tabla[parte]
    return tabla


# (nombre corto, clave en parametros.py o None para el ficticio, mínimo, moda, máximo, entero)
def lista_parametros():
    """Parámetros [supuesto] con su distribución triangular (decisión E2)."""
    claves = [
        ("escala_m", ("CARDUMEN", "metros_por_unidad")),
        ("margen_temperatura", ("ANCHOVETA", "margen_temperatura")),
        ("umbral_comer", ("ANCHOVETA", "umbral_comer")),
        ("consumo_plancton", ("ANCHOVETA", "consumo_por_paso")),
        ("peso_plancton", ("ANCHOVETA", "peso_plancton")),
        ("radio_deteccion_pez", ("HUIDA", "radio_deteccion")),
        ("memoria_amenaza", ("HUIDA", "memoria_pasos")),
        ("factor_velocidad_huida", ("HUIDA", "factor_velocidad")),
        ("factor_giro_huida", ("HUIDA", "factor_giro")),
        ("vecinas_contagio", ("HUIDA", "vecinas_contagio")),
        ("velocidad_vuelo", ("AVES", "velocidad_vuelo")),
        ("radio_deteccion_ave", ("AVES", "radio_deteccion_peces")),
        ("radio_social", ("AVES", "radio_social")),
        ("radio_inicio_buceo", ("AVES", "radio_inicio_buceo")),
        ("radio_captura", ("AVES", "radio_captura")),
        ("memoria_ave", ("AVES", "memoria")),
        ("gasto_vuelo", ("AVES", "gasto_vuelo")),
        ("gasto_buceo", ("AVES", "gasto_buceo")),
        ("ganancia_por_pez", ("AVES", "ganancia_por_pez")),
        ("capacidad_buche", ("AVES", "capacidad_buche")),
        ("descanso_isla", ("AVES", "descanso_isla")),
        ("velocidad_buceo_guanay", ("ESPECIES", "guanay", "velocidad_buceo")),
        ("duracion_buceo_guanay", ("ESPECIES", "guanay", "duracion_buceo")),
        ("velocidad_buceo_piquero", ("ESPECIES", "piquero", "velocidad_buceo")),
        ("duracion_buceo_piquero", ("ESPECIES", "piquero", "duracion_buceo")),
        # Aprendizaje entre viajes (revisión del 15/12/2026)
        ("memoria_balsa", ("APRENDIZAJE", "memoria_balsa")),
        ("dispersion_rumbo_balsa", ("APRENDIZAJE", "dispersion_rumbo_balsa")),
    ]
    lista = []
    for nombre, clave in claves:
        valor = base(*clave)
        lista.append((nombre, clave, 0.5 * valor, valor, 1.5 * valor, isinstance(valor, int)))
    # Decisión A6: rango propio, con el máximo de la zona óptima de Castillo et al. 2022
    lista.insert(1, ("temperatura_maxima", ("ANCHOVETA", "temperatura_maxima"), 17.0,
                     base("ANCHOVETA", "temperatura_maxima"), 24.0, False))
    # Anticipación: de 0 (la regla de umbral anterior) a 2 °C
    lista.insert(2, ("anticipacion_temperatura", ("ANCHOVETA", "anticipacion_temperatura"), 0.0,
                     base("ANCHOVETA", "anticipacion_temperatura"), 2.0, False))
    # Fondo marino real (revisión del 15/12/2026): percentiles 10 y 90 de ETOPO 2022
    # dentro del radio de forrajeo de 20 km de la isla. La tolerancia sin refugio
    # y el regreso no entran: en corridas de 30 min nunca se alcanza un día de luz
    # Inclinación máxima del nado (revisión del 17/12/2026): de 10° a 45°
    lista.insert(3, ("inclinacion_maxima", ("CARDUMEN", "inclinacion_maxima"), 10.0,
                     base("CARDUMEN", "inclinacion_maxima"), 45.0, False))
    lista.append(("profundidad_fondo", ("VOLUMEN", "profundidad_fondo"), 30.0,
                  base("VOLUMEN", "profundidad_fondo"), 100.0, False))
    lista.append(("ficticio", None, 0.5, 1.0, 1.5, False))
    return lista


def triangular_inversa(u, minimo, moda, maximo):
    """Transforma u uniforme en [0, 1] a una triangular (minimo, moda, maximo)."""
    corte = (moda - minimo) / (maximo - minimo)
    return np.where(u < corte,
                    minimo + np.sqrt(u * (maximo - minimo) * (moda - minimo)),
                    maximo - np.sqrt((1.0 - u) * (maximo - minimo) * (maximo - moda)))


def muestrear(muestras):
    """Matriz LHS (muestras x parámetros) ya transformada a cada triangular."""
    from scipy.stats import qmc
    parametros = lista_parametros()
    u = qmc.LatinHypercube(d=len(parametros), seed=SEMILLA).random(muestras)
    matriz = np.empty_like(u)
    for j, (_, _, minimo, moda, maximo, entero) in enumerate(parametros):
        matriz[:, j] = triangular_inversa(u[:, j], minimo, moda, maximo)
        if entero:
            matriz[:, j] = np.maximum(np.round(matriz[:, j]), 1)
    return parametros, matriz


def tarea(argumentos):
    """Una corrida de una muestra LHS. Devuelve (muestra, serie)."""
    muestra, fila, pasos, intensidad = argumentos
    parametros = lista_parametros()
    cambios = {clave: valor for (_, clave, *_), valor in zip(parametros, fila) if clave is not None}
    semilla = np.random.SeedSequence([SEMILLA, muestra]).generate_state(1)[0]
    _, serie = correr_simulacion(NUMERO_AVES, semilla, pasos, CADA, intensidad=intensidad, cambios=cambios)
    return muestra, serie


def prcc(x, y):
    """
    PRCC de cada columna de x con y. Pasos (Marino et al. 2008):
    rangos; para cada parámetro, residuos de una regresión lineal de su rango y
    del rango de y sobre los demás parámetros; correlación de Pearson de los
    residuos. p-valor con t = r sqrt((N - 2 - p) / (1 - r²)), p = parámetros - 1.
    """
    from scipy.stats import rankdata, t as student
    n, k = x.shape
    rx = np.column_stack([rankdata(x[:, j]) for j in range(k)])
    ry = rankdata(y)
    coeficientes = np.zeros(k)
    p_valores = np.ones(k)
    for j in range(k):
        otros = np.column_stack([np.ones(n), np.delete(rx, j, axis=1)])
        residuo_x = rx[:, j] - otros @ np.linalg.lstsq(otros, rx[:, j], rcond=None)[0]
        residuo_y = ry - otros @ np.linalg.lstsq(otros, ry, rcond=None)[0]
        if np.std(residuo_x) == 0 or np.std(residuo_y) == 0:
            continue
        r = np.corrcoef(residuo_x, residuo_y)[0, 1]
        libertad = n - 2 - (k - 1)
        estadistico = r * np.sqrt(libertad / max(1.0 - r * r, 1e-12))
        coeficientes[j] = r
        p_valores[j] = 2.0 * student.sf(abs(estadistico), libertad)
    return coeficientes, p_valores


def correr(grupo, muestras, pasos):
    """Corre todas las muestras (continúa si ya hay corridas guardadas) y calcula el PRCC."""
    parametros, matriz = muestrear(muestras)
    nombres = [p[0] for p in parametros]
    escribir_csv(os.path.join(SALIDA, "muestras_lhs.csv"), ["muestra"] + nombres,
                 [[i] + [f"{v:.6g}" for v in fila] for i, fila in enumerate(matriz)])
    escribir_csv(os.path.join(SALIDA, "distribuciones.csv"), ["parametro", "clave", "minimo", "moda", "maximo", "entero"],
                 [[n, "/".join(c) if c else "(ficticio)", f"{a:.6g}", f"{b:.6g}", f"{m:.6g}", int(e)]
                  for n, c, a, b, m, e in parametros])
    ruta = os.path.join(SALIDA, "corridas.csv")
    columnas = ["muestra", "tiempo_s"] + list(SALIDAS)
    hechas = {int(f["muestra"]) for f in leer_csv(ruta)} if os.path.exists(ruta) else set()
    if not os.path.exists(ruta):
        escribir_csv(ruta, columnas, [])
    tareas = [(i, matriz[i], pasos, INTENSIDAD) for i in range(muestras) if i not in hechas]
    print(f"lhs: {len(tareas)} corridas por hacer ({len(hechas)} ya hechas)", flush=True)
    import csv
    for numero, (i, serie) in enumerate(grupo.imap_unordered(tarea, tareas), 1):
        with open(ruta, "a", newline="", encoding="utf-8") as archivo:
            csv.writer(archivo, lineterminator="\n").writerows(
                [[i, f"{fila[0]:.0f}"] + [f"{fila[c]:.5f}" for c in SALIDAS.values()] for fila in serie])
        if numero % 10 == 0 or numero == len(tareas):
            print(f"lhs: {numero}/{len(tareas)}", flush=True)
    calcular_prcc(matriz, nombres)


def calcular_prcc(matriz, nombres):
    """PRCC de cada parámetro con cada salida en cada tiempo de medición."""
    corridas = leer_csv(os.path.join(SALIDA, "corridas.csv"))
    tiempos = sorted({float(f["tiempo_s"]) for f in corridas})
    filas = []
    for salida in SALIDAS:
        for tiempo in tiempos:
            valores = {int(f["muestra"]): float(f[salida]) for f in corridas if float(f["tiempo_s"]) == tiempo}
            orden = sorted(valores)
            y = np.array([valores[i] for i in orden])
            if np.any(np.isnan(y)):
                buenas = ~np.isnan(y)
                orden = [i for i, b in zip(orden, buenas) if b]
                y = y[buenas]
            coeficientes, p_valores = prcc(matriz[orden], y)
            for nombre, r, p in zip(nombres, coeficientes, p_valores):
                filas.append([salida, f"{tiempo:.0f}", nombre, f"{r:.4f}", f"{p:.3e}", int(p < ALFA)])
    escribir_csv(os.path.join(SALIDA, "prcc.csv"),
                 ["salida", "tiempo_s", "parametro", "prcc", "p_valor", f"significativo_{ALFA:g}"], filas)
    print("prcc: listo", flush=True)


# ----------------------------------------------------------------------
# Figuras
# ----------------------------------------------------------------------
TINTA = "#666666"
POSITIVO = "#257de0"
NEGATIVO = "#f47230"
TITULOS = {"capturas_por_ave": "capturas por ave", "energia_media": "energía media de las aves",
           "polarizacion": "polarización del cardumen"}


def figura_final(plt):
    """Barras de PRCC al final de la corrida, una columna por salida."""
    filas = leer_csv(os.path.join(SALIDA, "prcc.csv"))
    final = max(float(f["tiempo_s"]) for f in filas)
    nombres = [p[0] for p in lista_parametros()]
    fig, ejes = plt.subplots(1, len(SALIDAS), figsize=(14, 7.5), sharey=True)
    for eje, salida in zip(ejes, SALIDAS):
        datos = {f["parametro"]: f for f in filas if f["salida"] == salida and float(f["tiempo_s"]) == final}
        valores = np.array([float(datos[n]["prcc"]) for n in nombres])
        significativo = np.array([datos[n]["significativo_0.01"] == "1" for n in nombres])
        y = np.arange(len(nombres))
        colores = [POSITIVO if v >= 0 else NEGATIVO for v in valores]
        barras = eje.barh(y, valores, color=colores, height=0.7)
        # Las no significativas se dibujan claras
        for barra, sig in zip(barras, significativo):
            barra.set_alpha(1.0 if sig else 0.25)
        eje.axvline(0, color="#c2c2c2", linewidth=1)
        eje.set_xlim(-1, 1)
        eje.set_title(TITULOS[salida], fontsize=10)
        eje.set_xlabel("PRCC")
        eje.grid(axis="x", color="#e7e7e7", linewidth=0.8)
    ejes[0].set_yticks(np.arange(len(nombres)))
    ejes[0].set_yticklabels(nombres, fontsize=8)
    ejes[0].invert_yaxis()
    fig.text(0.5, 0.005, f"PRCC a los {final / 60:.0f} min, {NOMBRE_ESCENARIO}. Barras opacas: p < {ALFA:g}; "
             "claras: no significativas. Azul: aumenta la salida; naranja: la reduce. "
             "'ficticio' no entra al modelo (control).", ha="center", fontsize=8, color=TINTA)
    fig.tight_layout(rect=(0, 0.02, 1, 1))
    fig.savefig(os.path.join(FIGURAS, f"f06_prcc_final{SUFIJO}.png"), dpi=150)
    plt.close(fig)


def figura_tiempo(plt):
    """PRCC en el tiempo de los parámetros significativos al final."""
    filas = leer_csv(os.path.join(SALIDA, "prcc.csv"))
    final = max(float(f["tiempo_s"]) for f in filas)
    paleta = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#6a4ce2"]
    # Cada parámetro conserva su color en los tres paneles (orden de aparición)
    seleccion = {}
    for salida in SALIDAS:
        finales = [f for f in filas if f["salida"] == salida and float(f["tiempo_s"]) == final
                   and f["significativo_0.01"] == "1"]
        finales.sort(key=lambda f: -abs(float(f["prcc"])))
        seleccion[salida] = finales[:6]
    nombres = list(dict.fromkeys(f["parametro"] for lista in seleccion.values() for f in lista))
    color_de = {n: paleta[i % len(paleta)] for i, n in enumerate(nombres)}
    fig, ejes = plt.subplots(1, len(SALIDAS), figsize=(14, 4.3), sharey=True)
    for eje, salida in zip(ejes, SALIDAS):
        for f in seleccion[salida]:
            color = color_de[f["parametro"]]
            datos = sorted([g for g in filas if g["salida"] == salida and g["parametro"] == f["parametro"]],
                           key=lambda g: float(g["tiempo_s"]))
            t = [float(g["tiempo_s"]) / 60 for g in datos]
            eje.plot(t, [float(g["prcc"]) for g in datos], color=color, linewidth=2, marker="o",
                     markersize=4, label=f["parametro"])
        eje.axhline(0, color="#c2c2c2", linewidth=1)
        eje.set_ylim(-1, 1)
        eje.set_title(TITULOS[salida], fontsize=10)
        eje.set_xlabel("tiempo [min]")
        eje.grid(color="#e7e7e7", linewidth=0.8)
        eje.legend(frameon=False, fontsize=7, loc="best")
    ejes[0].set_ylabel("PRCC")
    fig.text(0.5, 0.005, f"Parámetros con p < {ALFA:g} al final (como mucho 6 por salida).",
             ha="center", fontsize=8, color=TINTA)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(os.path.join(FIGURAS, f"f06_prcc_tiempo{SUFIJO}.png"), dpi=150)
    plt.close(fig)


def figuras():
    """Genera las figuras a partir de prcc.csv."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False,
                         "axes.edgecolor": "#c2c2c2", "xtick.color": TINTA, "ytick.color": TINTA})
    if os.path.exists(os.path.join(SALIDA, "prcc.csv")):
        figura_final(plt)
        figura_tiempo(plt)
        print("figuras listas", flush=True)


def main():
    """Lee los argumentos y corre."""
    analizador = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    analizador.add_argument("parte", nargs="?", default="todo", choices=["todo", "prcc", "figuras"])
    analizador.add_argument("--procesos", type=int, default=os.cpu_count())
    analizador.add_argument("--muestras", type=int, default=MUESTRAS)
    analizador.add_argument("--escenario", default="moderado", choices=list(ESCENARIOS_LHS))
    analizador.add_argument("--pasos", type=int, default=PASOS)
    args = analizador.parse_args()
    configurar(args.escenario)
    os.makedirs(SALIDA, exist_ok=True)
    os.makedirs(FIGURAS, exist_ok=True)
    if args.parte == "todo":
        with Pool(args.procesos) as grupo:
            correr(grupo, args.muestras, args.pasos)
    elif args.parte == "prcc":
        parametros, matriz = muestrear(args.muestras)
        calcular_prcc(matriz, [p[0] for p in parametros])
    figuras()


if __name__ == "__main__":
    main()
