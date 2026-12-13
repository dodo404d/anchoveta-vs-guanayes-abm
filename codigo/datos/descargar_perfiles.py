"""
Descarga los datos crudos de temperatura y oxígeno usados por el ambiente.

Fuentes (ver docs/FUENTES.txt):
- World Ocean Atlas 2023 (NOAA NCEI): climatología anual a 1°, temperatura
  (promedio de décadas) y oxígeno disuelto.
- IMARPE en PANGAEA: botellas Niskin frente a Callao, cerca de Isla Pescadores.
  Callao_0796_5 (julio de 1996, año normal), Callao_0697_11 (junio de 1997,
  El Niño 1997-98), Callao_0997_5 y Callao_0997_18 (setiembre de 1997) y
  Callao_0597_17 (mayo de 1997).

Uso: python descargar_perfiles.py   (desde codigo/datos/)
Los archivos quedan en datos/crudos/ y no se modifican.
"""

import os
import urllib.request

CARPETA_CRUDOS = os.path.join(os.path.dirname(__file__), "..", "..", "datos", "crudos")

WOA23 = {
    "woa23/woa23_decav_t00an01.csv.gz":
        "https://www.ncei.noaa.gov/data/oceans/woa/WOA23/DATA/temperature/csv/decav/1.00/woa23_decav_t00an01.csv.gz",
    "woa23/woa23_all_o00an01.csv.gz":
        "https://www.ncei.noaa.gov/data/oceans/woa/WOA23/DATA/oxygen/csv/all/1.00/woa23_all_o00an01.csv.gz",
}

PANGAEA = {
    "Callao_0796_5": 327954,
    "Callao_0597_17": 418218,
    "Callao_0697_11": 388839,
    "Callao_0997_5": 392037,
    "Callao_0997_18": 392029,
}


def descargar(url, destino):
    """Descarga url en destino si el archivo todavía no existe."""
    if os.path.exists(destino):
        print("ya existe:", destino)
        return
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    print("descargando:", url)
    urllib.request.urlretrieve(url, destino)


def main():
    """Descarga todos los archivos crudos."""
    for nombre, url in WOA23.items():
        descargar(url, os.path.join(CARPETA_CRUDOS, nombre))
    for estacion, identificador in PANGAEA.items():
        url = f"https://doi.pangaea.de/10.1594/PANGAEA.{identificador}?format=textfile"
        destino = os.path.join(CARPETA_CRUDOS, "imarpe_pangaea", f"PANGAEA_{identificador}.tab")
        descargar(url, destino)


if __name__ == "__main__":
    main()
