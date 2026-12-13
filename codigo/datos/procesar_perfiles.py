"""
Arma los perfiles de temperatura y oxígeno de cada escenario a partir de los
datos crudos y los guarda en datos/procesados/perfiles_escenarios.csv.

Escenarios (decisión D1: la oxiclina fija el piso del hábitat de la anchoveta):
- normal: botella IMARPE Callao_0796_5 (julio de 1996).
- nino_fuerte: botella IMARPE Callao_0697_11 (junio de 1997, El Niño 1997-98).
- nino_moderado: promedio de los dos anteriores [derivado].
Las botellas llegan a 100 m. Debajo se usa la forma de la climatología WOA23
(celda 12.5°S, 77.5°W) con la diferencia en 100 m reducida linealmente hasta
cero en 250 m [supuesto].

También calcula la profundidad donde el oxígeno cae a 0.8 mL/L (umbral medio del
límite superior de la ZMO según Bertrand et al. 2010) en cada perfil medido,
solo como control de las profundidades de oxiclina elegidas en parametros.py.

Uso: python procesar_perfiles.py   (desde codigo/datos/)
"""

import csv
import gzip
import os
import numpy as np

RAIZ = os.path.join(os.path.dirname(__file__), "..", "..")
CRUDOS = os.path.join(RAIZ, "datos", "crudos")
PROCESADOS = os.path.join(RAIZ, "datos", "procesados")

CELDA_WOA = (-12.5, -77.5)          # celda de 1° más cercana a Isla Pescadores
PROFUNDIDADES = np.arange(0, 251, 5)  # rejilla de salida [m]
MICROMOL_POR_ML = 44.66             # 1 mL/L de O2 = 44.66 µmol/L
UMBRAL_OXICLINA_ML = 0.8            # Bertrand et al. 2010

ESTACIONES = {
    "Callao_0796_5": "PANGAEA_327954.tab",
    "Callao_0697_11": "PANGAEA_388839.tab",
    "Callao_0997_5": "PANGAEA_392037.tab",
    "Callao_0997_18": "PANGAEA_392029.tab",
    "Callao_0597_17": "PANGAEA_418218.tab",
}


def leer_woa(nombre_archivo):
    """Devuelve (profundidades, valores) de la celda CELDA_WOA en un CSV de WOA23."""
    ruta = os.path.join(CRUDOS, "woa23", nombre_archivo)
    with gzip.open(ruta, "rt") as archivo:
        next(archivo)
        cabecera = next(archivo)
        profundidades = [float(x) for x in cabecera.split(":")[1].strip().strip(",").split(",")]
        for linea in archivo:
            partes = [x.strip() for x in linea.strip().split(",")]
            if float(partes[0]) == CELDA_WOA[0] and float(partes[1]) == CELDA_WOA[1]:
                valores = [float(v) for v in partes[2:] if v != ""]
                return np.array(profundidades[:len(valores)]), np.array(valores)
    raise ValueError("No se encontró la celda en " + nombre_archivo)


def leer_botella(nombre_archivo):
    """Lee una estación de PANGAEA: devuelve profundidad, temperatura y O2 (µmol/L)."""
    ruta = os.path.join(CRUDOS, "imarpe_pangaea", nombre_archivo)
    with open(ruta, encoding="utf-8") as archivo:
        lineas = archivo.read().split("*/")[1].strip().splitlines()
    cabecera = lineas[0].split("\t")
    i_prof = cabecera.index("Depth water [m]")
    i_temp = cabecera.index("Temp [°C]")
    i_o2 = cabecera.index("O2 [µmol/l]")
    profundidad, temperatura, oxigeno = [], [], []
    for linea in lineas[1:]:
        partes = linea.split("\t")
        profundidad.append(float(partes[i_prof]))
        temperatura.append(float(partes[i_temp]))
        oxigeno.append(float(partes[i_o2]) if partes[i_o2] != "" else np.nan)
    return np.array(profundidad), np.array(temperatura), np.array(oxigeno)


def profundidad_umbral(profundidad, oxigeno, umbral):
    """Primera profundidad (interpolada) donde el O2 baja del umbral; NaN si no baja."""
    for k in range(1, len(profundidad)):
        if oxigeno[k] < umbral <= oxigeno[k - 1]:
            fraccion = (oxigeno[k - 1] - umbral) / (oxigeno[k - 1] - oxigeno[k])
            return profundidad[k - 1] + fraccion * (profundidad[k] - profundidad[k - 1])
    return np.nan


def extender_con_woa(profundidad, valores, prof_woa, val_woa):
    """
    Interpola la botella en PROFUNDIDADES hasta 100 m y debajo sigue la forma de
    WOA23, con la diferencia en 100 m reducida linealmente a cero en 250 m.
    """
    resultado = np.zeros(len(PROFUNDIDADES))
    woa_en_rejilla = np.interp(PROFUNDIDADES, prof_woa, val_woa)
    diferencia_100 = np.interp(100.0, profundidad, valores) - np.interp(100.0, prof_woa, val_woa)
    for k, z in enumerate(PROFUNDIDADES):
        if z <= 100:
            resultado[k] = np.interp(z, profundidad, valores)
        else:
            peso = max(0.0, (250.0 - z) / 150.0)
            resultado[k] = woa_en_rejilla[k] + peso * diferencia_100
    return resultado


def main():
    """Genera el CSV de perfiles por escenario e imprime el control de oxiclinas."""
    prof_t_woa, temp_woa = leer_woa("woa23_decav_t00an01.csv.gz")
    prof_o_woa, o2_woa = leer_woa("woa23_all_o00an01.csv.gz")

    print("Control: profundidad donde el O2 baja de 0.8 mL/L")
    umbral = UMBRAL_OXICLINA_ML * MICROMOL_POR_ML
    for estacion, archivo in ESTACIONES.items():
        prof, temp, o2 = leer_botella(archivo)
        z = profundidad_umbral(prof, o2, umbral)
        texto = f"{z:.0f} m" if not np.isnan(z) else "más de 100 m (no baja en la botella)"
        print(f"  {estacion}: superficie {temp[0]:.1f} °C, oxiclina {texto}")
    # WOA23 da el O2 en µmol/kg; con densidad ~1.026 kg/L el umbral cambia muy poco
    z_woa = profundidad_umbral(prof_o_woa, o2_woa, umbral / 1.026)
    print(f"  WOA23 celda {CELDA_WOA}: superficie {temp_woa[0]:.1f} °C, oxiclina {z_woa:.0f} m")

    prof_n, temp_n, _ = leer_botella(ESTACIONES["Callao_0796_5"])
    prof_f, temp_f, _ = leer_botella(ESTACIONES["Callao_0697_11"])
    temp_normal = extender_con_woa(prof_n, temp_n, prof_t_woa, temp_woa)
    temp_fuerte = extender_con_woa(prof_f, temp_f, prof_t_woa, temp_woa)
    temp_moderado = 0.5 * (temp_normal + temp_fuerte)
    temp_climatologia = np.interp(PROFUNDIDADES, prof_t_woa, temp_woa)

    os.makedirs(PROCESADOS, exist_ok=True)
    ruta_salida = os.path.join(PROCESADOS, "perfiles_escenarios.csv")
    with open(ruta_salida, "w", newline="", encoding="utf-8") as archivo:
        escritor = csv.writer(archivo)
        escritor.writerow(["profundidad_m", "temp_normal_C", "temp_nino_moderado_C",
                           "temp_nino_fuerte_C", "temp_climatologia_woa23_C"])
        for k, z in enumerate(PROFUNDIDADES):
            escritor.writerow([int(z), round(temp_normal[k], 3), round(temp_moderado[k], 3),
                               round(temp_fuerte[k], 3), round(temp_climatologia[k], 3)])
    print("Guardado:", os.path.normpath(ruta_salida))


if __name__ == "__main__":
    main()
