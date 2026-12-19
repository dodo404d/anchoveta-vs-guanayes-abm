"""
Tabla final de parámetros con su origen (fase 8).

Lee codigo/modelo/parametros.py línea por línea: cada parámetro es una entrada
"nombre": valor de un diccionario, y su origen es la marca [fuente],
[derivado] o [supuesto] del comentario de su línea o, si la línea no la tiene,
del comentario que está justo encima. A los [supuesto] les agrega el rango con
que entran al LHS-PRCC (codigo/sensibilidad/lhs_prcc.py).

Escribe docs/PARAMETROS.md. Ejecutar desde la raíz del proyecto:
    python codigo/automatas/tabla_parametros.py
"""

import os
import re
import sys

RAIZ = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(RAIZ, "codigo", "modelo"))
sys.path.insert(0, os.path.join(RAIZ, "codigo", "sensibilidad"))

import lhs_prcc
import parametros as P

RUTA_PARAMETROS = os.path.join(RAIZ, "codigo", "modelo", "parametros.py")
RUTA_SALIDA = os.path.join(RAIZ, "docs", "PARAMETROS.md")

# Diccionarios que no son parámetros del modelo final
OMITIR = {"DEPREDADOR_PRUEBA"}
# Entradas que son textos o datos, no parámetros
NO_PARAMETROS = {"nombre", "descripcion", "columna_temperatura"}

MARCAS = ["fuente", "derivado", "supuesto"]
PATRON_DICCIONARIO = re.compile(r"^([A-Z_]+)\s*=\s*\{")
PATRON_CONSTANTE = re.compile(r"^([A-Z_]+)\s*=\s*([-\d.()\s,]+?)\s*#\s*(.*)$")
PATRON_ENTRADA = re.compile(r'^\s*"(\w+)":\s*(.+?),?\s*(?:#\s*(.*))?$')
PATRON_SUBDICCIONARIO = re.compile(r'^\s*"(\w+)":\s*\{')

SECCIONES = {
    "VOLUMEN": "Volumen de simulación",
    "ISLA": "Isla guanera",
    "ESCENARIOS": "Escenarios de El Niño",
    "CONSTANTES": "Otras constantes",
    "CICLO_DIA": "Ciclo día-noche",
    "PLANCTON": "Plancton (campo del ambiente)",
    "BUCEO_MAXIMO": "Buceo de las aves (referencias)",
    "BUCEO_MEDIANA": "Buceo de las aves (referencias)",
    "CARDUMEN": "Cardumen de anchovetas (Couzin et al. 2002)",
    "ANCHOVETA": "Anchoveta frente al ambiente",
    "HUIDA": "Huida y contagio de la alarma",
    "AVES": "Aves guaneras",
    "APRENDIZAJE": "Aprendizaje entre viajes",
    "ESPECIES": "Diferencias entre guanay y piquero",
}


def marca_de(texto):
    """La marca de origen que aparece primero en el texto (o None)."""
    primera, posicion = None, len(texto) + 1
    for marca in MARCAS:
        indice = texto.find("[" + marca)
        if 0 <= indice < posicion:
            primera, posicion = marca, indice
    return primera


def resumen(lineas, largo_minimo=60, largo_maximo=230):
    """Primeras oraciones del comentario que está encima de un parámetro."""
    texto = limpiar_comentario(" ".join(lineas))
    # Corta en punto o punto y coma seguidos de mayúscula, salvo en "et al."
    oraciones = re.split(r"(?<! al\.)(?<=[.;])\s+(?=[A-ZÁÉÍÓÚ])", texto)
    salida = ""
    for oracion in oraciones:
        if len(salida) >= largo_minimo:
            break
        salida = (salida + " " + oracion).strip()
    if len(salida) > largo_maximo:
        salida = salida[:largo_maximo].rsplit(" ", 1)[0] + " …"
    return salida


def valor_real(ruta):
    """Valor del parámetro en parametros.py (ya evaluado)."""
    valor = getattr(P, ruta[0])
    for clave in ruta[1:]:
        valor = valor[clave]
    return valor


def texto_valor(valor):
    """Valor corto para la tabla."""
    if isinstance(valor, bool) or isinstance(valor, str):
        return str(valor)
    if isinstance(valor, int):
        return str(valor)
    if isinstance(valor, float):
        if valor.is_integer() and abs(valor) < 1e6:
            return str(int(valor))
        return f"{valor:.4g}"
    return str(valor)


def limpiar_comentario(texto):
    """Quita la unidad entre corchetes y las marcas de origen; deja la fuente o la nota."""
    texto = re.sub(r"\[(fuente|derivado|supuesto)[^\]]*\]", "", texto)
    texto = re.sub(r"^\s*\[[^\]]*\]", "", texto)          # unidad al inicio, como [m]
    return " ".join(texto.split()).strip(" ,;")


def unidad_de(texto):
    """Unidad entre corchetes al inicio del comentario, como [m] o [°C]."""
    hallado = re.match(r"\s*\[([^\]]+)\]", texto or "")
    if hallado and marca_de("[" + hallado.group(1) + "]") is None:
        return hallado.group(1)
    return ""


def leer_parametros():
    """Lista de filas (sección, ruta, nombre, valor, unidad, origen, nota) en el orden del archivo."""
    filas = []
    diccionario = None
    subdiccionario = None
    comentario_previo = []
    with open(RUTA_PARAMETROS, encoding="utf-8") as archivo:
        lineas = archivo.read().splitlines()
    for linea in lineas:
        limpia = linea.strip()
        if limpia.startswith("#"):
            comentario_previo.append(limpia.lstrip("# "))
            continue
        hallado = PATRON_DICCIONARIO.match(linea)
        if hallado:
            diccionario = hallado.group(1)
            subdiccionario = None
            comentario_previo = []
            continue
        if diccionario is None:
            hallado = PATRON_CONSTANTE.match(linea)
            if hallado:
                nombre, valor, comentario = hallado.groups()
                origen = marca_de(comentario) or marca_de(" ".join(comentario_previo))
                filas.append(("CONSTANTES", (nombre,), nombre, texto_valor(getattr(P, nombre)), unidad_de(comentario),
                              origen, limpiar_comentario(comentario)))
            comentario_previo = [] if limpia else comentario_previo
            continue
        if linea.startswith("}"):
            diccionario = None
            comentario_previo = []
            continue
        hallado = PATRON_SUBDICCIONARIO.match(linea)
        if hallado:
            subdiccionario = hallado.group(1)
            comentario_previo = []
            continue
        if limpia.startswith("},"):
            subdiccionario = None
            comentario_previo = []
            continue
        hallado = PATRON_ENTRADA.match(linea)
        if hallado and diccionario not in OMITIR:
            nombre, valor, comentario = hallado.groups()
            comentario = comentario or ""
            if nombre not in NO_PARAMETROS:
                origen = marca_de(comentario) or marca_de(" ".join(comentario_previo))
                nota = limpiar_comentario(comentario)
                previa = resumen(comentario_previo)
                if previa and (not nota or len(nota) < 25):
                    nota = (previa + (" — " + nota if nota else "")).strip()
                ruta = (diccionario, subdiccionario, nombre) if subdiccionario else (diccionario, nombre)
                if subdiccionario:
                    etiqueta = f"{subdiccionario}.{nombre}"
                elif diccionario.startswith("BUCEO_"):
                    etiqueta = f"{diccionario.lower()}.{nombre}"
                else:
                    etiqueta = nombre
                filas.append((diccionario, ruta, etiqueta, texto_valor(valor_real(ruta)), unidad_de(comentario),
                              origen, nota))
        comentario_previo = []
    return filas


def rangos_lhs():
    """Rango (mínimo, máximo) de cada parámetro del LHS-PRCC, por su ruta en parametros.py."""
    rangos = {}
    for _, clave, minimo, _, maximo, entero in lhs_prcc.lista_parametros():
        if clave is not None:
            rangos[tuple(clave)] = (minimo, maximo, entero)
    return rangos


def formato(numero, entero):
    """Número corto para la tabla."""
    if entero:
        return str(int(round(numero)))
    return f"{numero:.4g}"


def escribir(filas, rangos):
    """Escribe docs/PARAMETROS.md."""
    cuenta = {marca: 0 for marca in MARCAS}
    sin_origen = []
    for fila in filas:
        if fila[5] is None:
            sin_origen.append(fila[2])
        else:
            cuenta[fila[5]] += 1
    partes = [
        "# Parámetros del modelo y su origen",
        "",
        "Tabla generada con `python codigo/automatas/tabla_parametros.py` a partir de "
        "`codigo/modelo/parametros.py`; no se edita a mano. Las fuentes completas están en "
        "`docs/FUENTES.txt` y las decisiones en `docs/proceso/DECISIONES_PENDIENTES.md`.",
        "",
        "Origen:",
        "",
        "- fuente: valor tomado de una fuente leída.",
        "- derivado: calculado a partir de fuentes o datos.",
        "- supuesto: sin fuente; entra al análisis LHS-PRCC (fase 6) con el rango de la última "
        "columna (triangular, con el valor base como moda).",
        "",
        f"Total: {len(filas)} parámetros ({cuenta['fuente']} de fuente, {cuenta['derivado']} derivados "
        f"y {cuenta['supuesto']} supuestos; {sum(1 for f in filas if tuple(f[1]) in rangos)} entran al "
        "LHS-PRCC).",
        "",
    ]
    seccion_actual = None
    for seccion, ruta, nombre, valor, unidad, origen, nota in filas:
        titulo = SECCIONES.get(seccion, seccion)
        if titulo != seccion_actual:
            seccion_actual = titulo
            partes += ["", f"## {titulo}", "",
                       "| Parámetro | Valor | Unidad | Origen | Fuente o nota | Rango LHS-PRCC |",
                       "|---|---|---|---|---|---|"]
        rango = rangos.get(tuple(ruta))
        texto_rango = f"{formato(rango[0], rango[2])} a {formato(rango[1], rango[2])}" if rango else ""
        nota = nota.replace("|", "/")
        partes.append(f"| `{nombre}` | {valor} | {unidad} | {origen or 'SIN ORIGEN'} | {nota} | {texto_rango} |")
    partes += ["", "Nota: el escenario moderado es la intensidad 0.5 entre el año normal y El Niño fuerte "
               "(la oxiclina y la temperatura se interpolan).", ""]
    with open(RUTA_SALIDA, "w", encoding="utf-8") as archivo:
        archivo.write("\n".join(partes))
    return sin_origen


def main():
    filas = leer_parametros()
    rangos = rangos_lhs()
    sin_origen = escribir(filas, rangos)
    print(f"{len(filas)} parámetros escritos en {os.path.relpath(RUTA_SALIDA, RAIZ)}")
    faltan = [" / ".join(str(c) for c in clave) for clave in rangos
              if clave not in {tuple(f[1]) for f in filas}]
    if faltan:
        print("parámetros del LHS-PRCC que no están en la tabla:", faltan)
    if sin_origen:
        print("SIN ORIGEN:", sin_origen)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
