"""
Experimento 2: la anchoveta frente al peligro y al ambiente (fase 3).

Dos partes, con réplicas:
  ataque       escenario normal, de día. Un depredador de prueba ataca una y
               otra vez desde arriba o desde un lado. Se compara la huida
               individual con la contagiada y con el cardumen sin ataque.
  profundidad  los tres escenarios de El Niño, de día y de noche, sin
               depredador: ¿a qué profundidad llega el cardumen por sí solo?

Ejecutar desde la raíz del proyecto:
    python codigo/experimentos/exp2_ataque.py              (todo)
    python codigo/experimentos/exp2_ataque.py figuras      (solo figuras)

Resultados en resultados/exp2/*.csv y figuras/f03_*.png.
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

import metricas as M  # noqa: E402
import parametros as P  # noqa: E402
from ambiente import Ambiente  # noqa: E402
from anchoveta import Cardumen, normalizar  # noqa: E402

SALIDA = os.path.join(RAIZ, "resultados", "exp2")
FIGURAS = os.path.join(RAIZ, "figuras")

SEMILLA = 2027
REPLICAS = 30                 # como en Couzin et al. 2002 [fuente]
PASOS_FORMACION = 300         # el cardumen se forma antes del ataque (30 s) [supuesto]
PASOS_ATAQUE = 1500           # 150 s de ataque, como la prueba 03 [supuesto]
PASOS_PROFUNDIDAD = 6000      # 10 min simulados [supuesto]
CADA = 10                     # pasos entre mediciones
NUMERO = 300                  # un cardumen con las 300 anchovetas-agente (C2)

CONDICIONES = {
    # nombre: (lado del ataque o None, contagio)
    "Sin ataque": (None, True),
    "Lateral, huida individual": ("lado", False),
    "Lateral, huida contagiada": ("lado", True),
    "Desde arriba, huida individual": ("arriba", False),
    "Desde arriba, huida contagiada": ("arriba", True),
}
ESCENARIOS = {"normal": "Normal", "nino_moderado": "El Niño moderado", "nino_fuerte": "El Niño fuerte"}
# Hora en que empieza la corrida de noche: 22 h (la corrida dura 10 min)
SEGUNDOS_HASTA_NOCHE = (22.0 - P.CICLO_DIA["hora_inicial"]) * 3600.0


def generador_de(*claves):
    """Generador reproducible para una parte y combinación del experimento."""
    return np.random.default_rng(np.random.SeedSequence([SEMILLA] + [int(c) for c in claves]))


class DepredadorPrueba:
    """
    Depredador de prueba: ataca desde arriba o desde un lado, persigue a la
    anchoveta más cercana y, tras capturar o cansarse, se retira y vuelve a atacar.
    No es un agente del modelo final; las aves llegan en la fase 4.
    """

    def __init__(self, lado, unidad, generador, d=P.DEPREDADOR_PRUEBA):
        """lado: 'arriba' o 'lado'. unidad: metros por unidad de Couzin."""
        self.lado = lado
        self.unidad = unidad
        self.generador = generador
        self.d = d
        self.posicion = None          # None mientras no ataca
        self.pasos_ataque = 0
        self.pausa = 0

    def empezar_ataque(self, cardumen):
        """Aparece a distancia_inicio del centro del cardumen, arriba o a un lado."""
        centro = cardumen.posiciones.mean(axis=0)
        if self.lado == "arriba":
            rumbo = np.array([0.0, 0.0, 1.0])
        else:
            angulo = self.generador.uniform(0.0, 2.0 * np.pi)
            rumbo = np.array([np.cos(angulo), np.sin(angulo), 0.0])
        inicio = centro + self.d["distancia_inicio"] * self.unidad * rumbo
        inicio[2] = min(inicio[2], -0.1)   # no sale del agua
        self.posicion = inicio
        self.pasos_ataque = 0

    def paso(self, cardumen):
        """Avanza un paso. Devuelve el índice de la anchoveta capturada o None."""
        if self.posicion is None:
            if self.pausa > 0:
                self.pausa -= 1
                return None
            self.empezar_ataque(cardumen)
        distancia = np.linalg.norm(cardumen.posiciones - self.posicion, axis=1)
        objetivo = int(np.argmin(distancia))
        if distancia[objetivo] < self.d["radio_captura"] * self.unidad:
            self.retirarse()
            return objetivo
        rumbo = normalizar(cardumen.posiciones[objetivo] - self.posicion)
        self.posicion = self.posicion + self.d["velocidad"] * self.unidad * P.CARDUMEN["paso_tiempo"] * rumbo
        self.pasos_ataque += 1
        if self.pasos_ataque >= self.d["duracion_ataque"]:
            self.retirarse()
        return None

    def retirarse(self):
        """Termina el ataque y espera antes del siguiente."""
        self.posicion = None
        self.pausa = self.d["pausa_entre_ataques"]


def correr_ataque(tarea):
    """Una réplica de una condición de ataque. Devuelve (resumen, serie)."""
    indice, nombre, replica = tarea
    lado, contagio = CONDICIONES[nombre]
    generador = generador_de(1, indice, replica)
    ambiente = Ambiente("normal", generador)
    cardumen = Cardumen(ambiente, generador, numero=NUMERO, contagio=contagio)
    for _ in range(PASOS_FORMACION):
        cardumen.paso()
        ambiente.actualizar(P.CARDUMEN["paso_tiempo"])
    depredador = DepredadorPrueba(lado, cardumen.unidad, generador) if lado else None

    capturas = 0
    huecos = []
    serie = []
    ra_metros = cardumen.radios()[2] * cardumen.unidad
    for t in range(1, PASOS_ATAQUE + 1):
        amenaza = None
        if depredador is not None and depredador.posicion is not None:
            amenaza = depredador.posicion[None, :]
        cardumen.paso(amenaza)
        ambiente.actualizar(P.CARDUMEN["paso_tiempo"])
        if depredador is not None:
            capturado = depredador.paso(cardumen)
            if capturado is not None:
                capturas += 1
                cardumen.eliminar(capturado)
            elif depredador.posicion is not None:
                huecos.append(np.min(np.linalg.norm(cardumen.posiciones - depredador.posicion, axis=1)))
        if t % CADA == 0:
            numero_grupos, _ = M.grupos(cardumen.posiciones, cardumen.direcciones, ra_metros,
                                        P.CARDUMEN["campo_percepcion"])
            serie.append([t * P.CARDUMEN["paso_tiempo"],
                          M.distancia_vecino_cercano(cardumen.posiciones) / cardumen.unidad,
                          numero_grupos, cardumen.fraccion_estados()["HUIR"], capturas])
    serie = np.array(serie)
    resumen = [nombre, replica, capturas,
               f"{np.mean(huecos) / cardumen.unidad:.3f}" if huecos else "",
               f"{serie[:, 1].mean():.3f}", f"{serie[:, 2].mean():.2f}", int(serie[:, 2].max()),
               f"{serie[:, 3].mean():.4f}",
               f"{M.profundidad_media(cardumen.posiciones):.2f}"]
    return resumen, serie


def correr_profundidad(tarea):
    """Una réplica de un escenario, de día o de noche. Devuelve la serie de profundidad."""
    indice, escenario, noche, replica = tarea
    generador = generador_de(2, indice, int(noche), replica)
    ambiente = Ambiente(escenario, generador)
    if noche:
        ambiente.tiempo = SEGUNDOS_HASTA_NOCHE
    cardumen = Cardumen(ambiente, generador, numero=NUMERO)
    serie = []
    for t in range(1, PASOS_PROFUNDIDAD + 1):
        cardumen.paso()
        ambiente.actualizar(P.CARDUMEN["paso_tiempo"])
        if t % 50 == 0:
            estados = cardumen.fraccion_estados()
            serie.append([t * P.CARDUMEN["paso_tiempo"], M.profundidad_media(cardumen.posiciones),
                          estados["PROFUNDIZAR"], estados["COMER"]])
    return escenario, noche, replica, np.array(serie)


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


def bandas(series, columna):
    """Media y percentiles 10 y 90 entre réplicas de una columna de las series."""
    datos = np.stack([s[:, columna] for s in series])
    return datos.mean(axis=0), np.percentile(datos, 10, axis=0), np.percentile(datos, 90, axis=0)


def parte_ataque(grupo, replicas):
    """Corre las condiciones de ataque y guarda resumen, series y prueba estadística."""
    from scipy.stats import mannwhitneyu
    tareas = [(i, nombre, r) for i, nombre in enumerate(CONDICIONES) for r in range(replicas)]
    resultados = grupo.map(correr_ataque, tareas)
    escribir_csv(os.path.join(SALIDA, "ataque_replicas.csv"),
                 ["condicion", "replica", "capturas", "hueco_medio_unidades", "vecino_cercano_unidades",
                  "grupos_medio", "grupos_maximo", "fraccion_huyendo", "profundidad_final_m"],
                 [r for r, _ in resultados])
    filas = []
    for nombre in CONDICIONES:
        series = [s for (r, s) in resultados if r[0] == nombre]
        t = series[0][:, 0]
        columnas = [bandas(series, c) for c in (1, 2, 3, 4)]
        for k in range(len(t)):
            filas.append([nombre, f"{t[k]:.1f}"] + [f"{v[k]:.4f}" for media, p10, p90 in columnas
                                                    for v in (media, p10, p90)])
    escribir_csv(os.path.join(SALIDA, "ataque_series.csv"),
                 ["condicion", "tiempo_s",
                  "vecino_media", "vecino_p10", "vecino_p90", "grupos_media", "grupos_p10", "grupos_p90",
                  "huyendo_media", "huyendo_p10", "huyendo_p90", "capturas_media", "capturas_p10", "capturas_p90"],
                 filas)
    # Prueba de Mann-Whitney: ¿la huida contagiada reduce las capturas?
    pruebas = []
    for lado in ("Lateral", "Desde arriba"):
        individual = [int(r[2]) for r, _ in resultados if r[0] == f"{lado}, huida individual"]
        contagiada = [int(r[2]) for r, _ in resultados if r[0] == f"{lado}, huida contagiada"]
        prueba = mannwhitneyu(contagiada, individual, alternative="less")
        pruebas.append([lado, f"{np.mean(individual):.2f}", f"{np.std(individual, ddof=1):.2f}",
                        f"{np.mean(contagiada):.2f}", f"{np.std(contagiada, ddof=1):.2f}",
                        f"{prueba.statistic:.1f}", f"{prueba.pvalue:.2e}"])
    escribir_csv(os.path.join(SALIDA, "ataque_prueba_capturas.csv"),
                 ["ataque", "capturas_individual_media", "capturas_individual_de",
                  "capturas_contagiada_media", "capturas_contagiada_de", "U", "p_valor_unilateral"], pruebas)
    print("ataque: listo", flush=True)


def parte_profundidad(grupo, replicas):
    """Corre los escenarios de día y de noche y guarda series y resumen."""
    tareas = [(i, esc, noche, r) for i, esc in enumerate(ESCENARIOS)
              for noche in (False, True) for r in range(replicas)]
    resultados = grupo.map(correr_profundidad, tareas)
    filas_series = []
    filas_resumen = []
    for escenario in ESCENARIOS:
        for noche in (False, True):
            series = [s for (e, n, _, s) in resultados if e == escenario and n == noche]
            momento = "noche" if noche else "dia"
            t = series[0][:, 0]
            columnas = [bandas(series, c) for c in (1, 2)]
            for k in range(len(t)):
                filas_series.append([escenario, momento, f"{t[k]:.1f}"]
                                    + [f"{v[k]:.4f}" for media, p10, p90 in columnas for v in (media, p10, p90)])
            # Profundidad media del último 20 % de cada réplica
            finales = [s[int(0.8 * len(s)):, 1].mean() for s in series]
            filas_resumen.append([escenario, momento, replicas, f"{np.mean(finales):.2f}",
                                  f"{np.std(finales, ddof=1):.2f}", f"{np.min(finales):.2f}",
                                  f"{np.max(finales):.2f}"])
    escribir_csv(os.path.join(SALIDA, "profundidad_series.csv"),
                 ["escenario", "momento", "tiempo_s", "profundidad_media", "profundidad_p10", "profundidad_p90",
                  "profundizar_media", "profundizar_p10", "profundizar_p90"], filas_series)
    escribir_csv(os.path.join(SALIDA, "profundidad_resumen.csv"),
                 ["escenario", "momento", "replicas", "profundidad_final_media_m", "profundidad_final_de_m",
                  "profundidad_final_min_m", "profundidad_final_max_m"], filas_resumen)
    print("profundidad: lista", flush=True)


# ----------------------------------------------------------------------
# Figuras
# ----------------------------------------------------------------------
TINTA = "#666666"
# Colores categóricos en orden fijo (azul, naranja, aqua, amarillo, magenta),
# validados para daltonismo; cada serie lleva además su nombre en la leyenda
COLORES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac"]


def figura_capturas(plt):
    """Capturas por réplica en cada condición con ataque."""
    filas = leer_csv(os.path.join(SALIDA, "ataque_replicas.csv"))
    nombres = [n for n in CONDICIONES if CONDICIONES[n][0] is not None]
    fig, eje = plt.subplots(figsize=(8, 4.2))
    generador = np.random.default_rng(0)
    for i, nombre in enumerate(nombres):
        valores = np.array([int(f["capturas"]) for f in filas if f["condicion"] == nombre])
        color = COLORES[1] if "individual" in nombre else COLORES[0]
        eje.scatter(i + generador.uniform(-0.15, 0.15, len(valores)), valores, s=22,
                    color=color, alpha=0.6, edgecolors="white", linewidths=0.6)
        eje.plot([i - 0.28, i + 0.28], [valores.mean()] * 2, color="#191919", linewidth=2)
        eje.text(i + 0.32, valores.mean(), f"{valores.mean():.1f}", va="center", fontsize=9, color="#191919")
    eje.set_xticks(range(len(nombres)))
    eje.set_xticklabels([n.replace(", ", "\n") for n in nombres], fontsize=9)
    eje.set_ylabel("anchovetas capturadas en 150 s")
    eje.set_ylim(bottom=0)
    eje.grid(axis="y", color="#e7e7e7", linewidth=0.8)
    eje.set_title("Capturas del depredador de prueba (punto: réplica; línea: media)", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(FIGURAS, "f03_capturas.png"), dpi=150)
    plt.close(fig)


def figura_ataque_series(plt):
    """Fracción de anchovetas huyendo y distancia al vecino más cercano en el tiempo."""
    filas = leer_csv(os.path.join(SALIDA, "ataque_series.csv"))
    fig, ejes = plt.subplots(1, 2, figsize=(11, 4), sharex=True)
    claves = (("huyendo", "fracción de anchovetas huyendo"), ("vecino", "vecino más cercano [unidades = m]"))
    for eje, (clave, titulo) in zip(ejes, claves):
        for color, nombre in zip(COLORES, CONDICIONES):
            datos = [f for f in filas if f["condicion"] == nombre]
            t = np.array([float(f["tiempo_s"]) for f in datos])
            media = np.array([float(f[clave + "_media"]) for f in datos])
            bajo = np.array([float(f[clave + "_p10"]) for f in datos])
            alto = np.array([float(f[clave + "_p90"]) for f in datos])
            eje.fill_between(t, bajo, alto, color=color, alpha=0.12, linewidth=0)
            eje.plot(t, media, color=color, linewidth=1.6, label=nombre)
        eje.set_title(titulo, fontsize=10)
        eje.set_xlabel("tiempo desde el inicio del ataque [s]")
        eje.grid(color="#e7e7e7", linewidth=0.8)
        eje.set_ylim(bottom=0)
    fig.legend(*ejes[0].get_legend_handles_labels(), loc="upper center", ncol=3, frameon=False, fontsize=9)
    fig.text(0.5, 0.005, "Línea: media de las réplicas. Banda: percentiles 10 a 90.",
             ha="center", fontsize=8, color=TINTA)
    fig.tight_layout(rect=(0, 0.02, 1, 0.86))
    fig.savefig(os.path.join(FIGURAS, "f03_ataque_series.png"), dpi=150)
    plt.close(fig)


def figura_profundidad(plt):
    """Profundidad media del cardumen en el tiempo por escenario, de día y de noche."""
    filas = leer_csv(os.path.join(SALIDA, "profundidad_series.csv"))
    fig, ejes = plt.subplots(1, 2, figsize=(11, 4.4), sharey=True)
    for eje, momento, titulo in ((ejes[0], "dia", "De día"), (ejes[1], "noche", "De noche")):
        for color, (escenario, nombre) in zip(COLORES, ESCENARIOS.items()):
            datos = [f for f in filas if f["escenario"] == escenario and f["momento"] == momento]
            t = np.array([float(f["tiempo_s"]) for f in datos])
            media = np.array([float(f["profundidad_media"]) for f in datos])
            bajo = np.array([float(f["profundidad_p10"]) for f in datos])
            alto = np.array([float(f["profundidad_p90"]) for f in datos])
            eje.fill_between(t, bajo, alto, color=color, alpha=0.15, linewidth=0)
            eje.plot(t, media, color=color, linewidth=2, label=nombre)
            oxiclina = P.ESCENARIOS[escenario]["profundidad_oxiclina"]
            eje.axhline(oxiclina, color=color, linestyle="--", linewidth=1)
        eje.axhline(P.BUCEO_MAXIMO["guanay"], color=TINTA, linestyle=":", linewidth=1)
        eje.text(5, P.BUCEO_MAXIMO["guanay"] - 1.5, "buceo máximo del guanay (32 m)", fontsize=8, color=TINTA)
        eje.set_title(titulo, fontsize=11)
        eje.set_xlabel("tiempo [s]")
        eje.grid(color="#e7e7e7", linewidth=0.8)
    ejes[0].set_ylabel("profundidad media del cardumen [m]")
    ejes[0].set_ylim(130, 0)
    fig.legend(*ejes[0].get_legend_handles_labels(), loc="upper center", ncol=3, frameon=False)
    fig.text(0.5, 0.005, "Línea continua: media de las réplicas; banda: percentiles 10 a 90; "
             "línea discontinua: oxiclina de cada escenario.", ha="center", fontsize=8, color=TINTA)
    fig.tight_layout(rect=(0, 0.03, 1, 0.92))
    fig.savefig(os.path.join(FIGURAS, "f03_profundidad.png"), dpi=150)
    plt.close(fig)


def figuras():
    """Genera las figuras a partir de los CSV que existan."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False,
                         "axes.edgecolor": "#c2c2c2", "xtick.color": TINTA, "ytick.color": TINTA})
    for archivo, funciones in (("ataque_replicas.csv", (figura_capturas, figura_ataque_series)),
                               ("profundidad_series.csv", (figura_profundidad,))):
        if os.path.exists(os.path.join(SALIDA, archivo)):
            for funcion in funciones:
                funcion(plt)
            print("figuras de", archivo, flush=True)


def main():
    """Lee los argumentos y corre las partes pedidas."""
    analizador = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    analizador.add_argument("parte", nargs="?", default="todo",
                            choices=["todo", "ataque", "profundidad", "figuras"])
    analizador.add_argument("--procesos", type=int, default=os.cpu_count())
    analizador.add_argument("--replicas", type=int, default=REPLICAS)
    args = analizador.parse_args()
    os.makedirs(SALIDA, exist_ok=True)
    os.makedirs(FIGURAS, exist_ok=True)
    if args.parte != "figuras":
        with Pool(args.procesos) as grupo:
            if args.parte in ("todo", "ataque"):
                parte_ataque(grupo, args.replicas)
            if args.parte in ("todo", "profundidad"):
                parte_profundidad(grupo, args.replicas)
    figuras()


if __name__ == "__main__":
    main()
