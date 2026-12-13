"""
Parámetros del modelo. Cada valor lleva su origen:
[fuente]     valor de una fuente leída (ver docs/FUENTES.txt);
[derivado]   calculado a partir de fuentes o datos;
[supuesto]   sin fuente; entra al análisis LHS-PRCC (fase 6).

Unidades: metros, segundos y grados Celsius. El eje z apunta hacia arriba:
z = 0 es la superficie del mar, z < 0 es agua y z > 0 es aire.
"""

import os

RAIZ_PROYECTO = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", ".."))
RUTA_PERFILES = os.path.join(RAIZ_PROYECTO, "datos", "procesados", "perfiles_escenarios.csv")

# ---------------------------------------------------------------------------
# Volumen de simulación (decisión D4: vertical real, horizontal comprimida)
# ---------------------------------------------------------------------------
VOLUMEN = {
    # Lados horizontales comprimidos: el forrajeo real llega a ~20 km de la
    # colonia (Weimerskirch et al. 2012), aquí se reduce a unos cientos de metros.
    "largo_x": 600.0,          # [m] [supuesto]
    "ancho_y": 600.0,          # [m] [supuesto]
    # Fondo: debajo de la ZMO más profunda de 2023 (230 m, Castillo et al. 2025)
    "profundidad_fondo": 250.0,  # [m] [derivado]
    # Altura del aire donde vuelan y buscan las aves
    "altura_aire": 60.0,       # [m] [supuesto]
}

# Isla guanera (decisión D6: Isla Pescadores, colonia de Weimerskirch et al. 2012).
# Se ubica en el borde x = 0, a media altura del lado y.
ISLA = {
    "x": 0.0,                  # [m] [supuesto] borde del volumen
    "y": 300.0,                # [m] [supuesto] centro del lado
    "radio": 40.0,             # [m] [supuesto] tamaño en el visor y zona de llegada
    "nombre": "Isla Pescadores",
}

# ---------------------------------------------------------------------------
# Escenarios de El Niño (decisión D1: la oxiclina fija el piso del hábitat)
# ---------------------------------------------------------------------------
# profundidad_oxiclina: límite superior de la zona de mínimo oxígeno.
#   normal: ~50 m en promedio entre 8°S y 16°S (Bertrand et al. 2010) [fuente].
#     Controles con datos: 67 m en la climatología WOA23 de la celda de Callao
#     y 84 m en la botella IMARPE de julio de 1996 (procesar_perfiles.py) [derivado].
#   nino_fuerte: ZMO entre 120 y 230 m en 2023; se toma el valor más somero
#     (Castillo et al. 2025) [fuente]. En la botella IMARPE de junio de 1997 el O2
#     no baja del umbral en los primeros 100 m [derivado, coherente].
#   nino_moderado: punto medio [derivado].
# columna_temperatura: columna del CSV de perfiles (datos IMARPE + WOA23).
ESCENARIOS = {
    "normal": {
        "profundidad_oxiclina": 50.0,
        "columna_temperatura": "temp_normal_C",
        "descripcion": "Año normal (oxiclina de Bertrand et al. 2010; temperatura IMARPE julio 1996)",
    },
    "nino_moderado": {
        "profundidad_oxiclina": 85.0,
        "columna_temperatura": "temp_nino_moderado_C",
        "descripcion": "El Niño moderado (punto medio entre normal y fuerte)",
    },
    "nino_fuerte": {
        "profundidad_oxiclina": 120.0,
        "columna_temperatura": "temp_nino_fuerte_C",
        "descripcion": "El Niño fuerte (ZMO de 2023, Castillo et al. 2025; temperatura IMARPE junio 1997)",
    },
}

# Rango para el barrido del experimento 4 (fase 5): de la oxiclina costera más
# somera (< 25 m, Bertrand et al. 2010) a la ZMO más profunda de 2023 (230 m,
# Castillo et al. 2025) [fuente].
RANGO_OXICLINA_BARRIDO = (25.0, 230.0)

# Espesor de la franja sobre la oxiclina en la que los peces empiezan a evitarla
ESPESOR_BORDE_OXICLINA = 10.0  # [m] [supuesto]

# ---------------------------------------------------------------------------
# Ciclo día-noche (decisión D3)
# ---------------------------------------------------------------------------
CICLO_DIA = {
    # A 12°S el día dura entre ~11.4 y ~12.8 h a lo largo del año; se usa 12 h
    "horas_de_luz": 12.0,      # [h] [derivado]
    "hora_amanecer": 6.0,      # [h] [derivado]
    # Hora del día al empezar la simulación
    "hora_inicial": 7.0,       # [h] [supuesto]
    # Segundos de día simulado por segundo de simulación. 1 = tiempo real.
    # La escala de tiempo está pendiente (decisión E4): el cardumen usa pasos de
    # 0.1 s y un día completo serían 864 000 pasos.
    "factor_tiempo": 1.0,      # [supuesto]
}
# Las aves guaneras forrajean de día y vuelven a la colonia al atardecer
# (Weimerskirch et al. 2012) [fuente].

# ---------------------------------------------------------------------------
# Plancton (decisión A3): campo de parches en una rejilla 3D
# ---------------------------------------------------------------------------
PLANCTON = {
    "celda_horizontal": 20.0,   # [m] [supuesto]
    "celda_vertical": 5.0,      # [m] [supuesto]
    "numero_parches": 4,        # [supuesto]
    # Los puntos calientes depredador-presa miden menos de 10 km (Bertrand et al.
    # 2014); en la escala comprimida se usan parches de decenas de metros.
    "radio_parche": 60.0,       # [m] [supuesto]
    # El plancton se concentra arriba y decae con la profundidad
    "profundidad_caracteristica": 20.0,  # [m] [supuesto]
    "capacidad": 1.0,           # concentración máxima (adimensional) [supuesto]
    "fondo": 0.05,              # concentración fuera de los parches [supuesto]
    "tasa_recuperacion": 1.0 / 600.0,  # [1/s] regreso hacia la capacidad [supuesto]
}

# ---------------------------------------------------------------------------
# Referencias de las aves usadas en las figuras del ambiente
# ---------------------------------------------------------------------------
BUCEO_MAXIMO = {
    "guanay": 32.0,    # [m] [fuente] Weimerskirch et al. 2012
    "piquero": 10.0,   # [m] [fuente] Weimerskirch et al. 2012 ("ocasionalmente")
}
BUCEO_MEDIANA = {
    "guanay": 4.0,     # [m] [fuente] Weimerskirch et al. 2012
    "piquero": 2.0,    # [m] [fuente] Weimerskirch et al. 2012
}

# ---------------------------------------------------------------------------
# Cardumen de anchovetas (fase 2): modelo de zonas de Couzin et al. (2002)
# ---------------------------------------------------------------------------
# Las distancias están en unidades de Couzin (1 unidad = radio de repulsión).
CARDUMEN = {
    "radio_repulsion": 1.0,     # [unidades] [fuente] Couzin 2002, Tabla 1
    "campo_percepcion": 270.0,  # [grados] [fuente] Couzin 2002, Fig. 3
    "giro_maximo": 40.0,        # [grados/s] [fuente] Couzin 2002, Fig. 3
    "velocidad": 3.0,           # [unidades/s] [fuente] Couzin 2002, Fig. 3
    "ruido": 0.05,              # [rad] [fuente] Couzin 2002, Fig. 3
    "paso_tiempo": 0.1,         # [s] [fuente] Couzin 2002
    # Regla métrica (decisión C1): se atiende a todas las vecinas visibles dentro de ra
    # Anchovetas-agente en la simulación (decisión C2)
    "numero": 300,              # [supuesto]
    # Decisión C3: 1 unidad = 1 longitud corporal. La longitud común de la
    # anchoveta es 14 cm de longitud total (FishBase) [fuente]; que la unidad de
    # Couzin equivalga a una longitud corporal es [supuesto].
    "metros_por_unidad": 0.14,  # [m]
    # Radio de la esfera donde aparecen 100 peces (crece con la raíz cúbica de N)
    "radio_inicial_100": 6.0,   # [unidades] [supuesto]
    # Profundidad donde aparece el cardumen: mediana de 7 m en año normal
    "profundidad_inicial": 7.0,  # [m] [fuente] Weimerskirch et al. 2012
}
