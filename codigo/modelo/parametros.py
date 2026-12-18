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
    # Fondo real (revisión del 15/12/2026, opción A): mediana del fondo marino
    # dentro del radio de forrajeo de 20 km de Isla Pescadores en ETOPO 2022
    # (NOAA, celdas de ~460 m; percentil 10 = 30 m, percentil 90 = 100 m). Antes
    # eran 250 m para contener la ZMO de 2023, pero cerca de la isla el fondo no
    # llega a esa profundidad. Con oxiclinas más hondas que el fondo (El Niño) la
    # caja no tiene zona sin oxígeno: el fondo queda oxigenado, como frente a
    # Callao en 1997-98 (Levin et al. 2002) → LHS-PRCC de 30 a 100 m.
    "profundidad_fondo": 61.0,   # [m] [derivado] ETOPO 2022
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
        "profundidad_oxiclina": 50.0,       # [m] [fuente] Bertrand et al. 2010
        "columna_temperatura": "temp_normal_C",
        "descripcion": "Año normal (oxiclina de Bertrand et al. 2010; temperatura IMARPE julio 1996)",
    },
    "nino_moderado": {
        "profundidad_oxiclina": 85.0,       # [m] [derivado] punto medio
        "columna_temperatura": "temp_nino_moderado_C",
        "descripcion": "El Niño moderado (punto medio entre normal y fuerte)",
    },
    "nino_fuerte": {
        "profundidad_oxiclina": 120.0,      # [m] [fuente] Castillo et al. 2025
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
    # Inclinación máxima del rumbo respecto a la horizontal (revisión del 17/12/2026).
    # Sin límite, el cardumen nadaba inclinado y subía y bajaba unos 20 m cada
    # ~45 s entre la superficie y la oxiclina o el fondo. Con 30° el año normal
    # queda entre 4 y 13 m de profundidad. Solo en el modelo con ambiente
    # (Cardumen.paso); el experimento 1 en espacio abierto no la usa.
    "inclinacion_maxima": 30.0,  # [grados] [supuesto] entra al LHS-PRCC
    # Regla métrica (decisión C1): se atiende a todas las vecinas visibles dentro de ra

    # Anchovetas-agente por cardumen. Decisión C2: 300 en total; desde la fase 4
    # se reparten en 3 cardúmenes de 100 (el experimento 2 usa uno de 300)
    "numero": 100,              # [supuesto]
    # Decisión C3 (revisada el 14/12/2026 para la fase 4): cada anchoveta-agente
    # es un superindividuo (Scheffer et al. 1995), un grupo de anchovetas que se
    # mueve junto, y 1 unidad de Couzin = 1 m [supuesto]. Con 100 agentes el
    # cardumen mide unos 10-20 m y se ve desde el aire. Así la velocidad de
    # Couzin (3 unidades/s) queda en 3 m/s [derivado, por verificar].
    # (Con 1 unidad = 1 pez de 14 cm el cardumen medía 2-3 m y ~100 aves lo
    # agotaban en minutos.)
    "metros_por_unidad": 1.0,   # [m]
    # Anchovetas que representa cada superindividuo; una captura le resta una
    "peces_por_agente": 1000,   # [supuesto]
    # Cardúmenes en el volumen y agentes por cardumen (fase 4, consultado el 14/12/2026)
    "numero_cardumenes": 3,     # [supuesto]
    # Radio de la esfera donde aparecen 100 peces (crece con la raíz cúbica de N)
    "radio_inicial_100": 6.0,   # [unidades] [supuesto]
    # Profundidad donde aparece el cardumen: mediana de 7 m en año normal
    "profundidad_inicial": 7.0,  # [m] [fuente] Weimerskirch et al. 2012
}

# ---------------------------------------------------------------------------
# Anchoveta frente al ambiente y al peligro (fase 3)
# ---------------------------------------------------------------------------
# Las distancias van en unidades de Couzin (se pasan a metros con metros_por_unidad).
ANCHOVETA = {
    # Decisión A6. Ninguna fuente leída da un umbral: Castillo et al. (2022)
    # registran cardúmenes con temperatura superficial de 14.5-24.0 °C en la zona
    # óptima y 16.1-25.0 °C en la de estrés. Valor base [supuesto]; rango para el
    # LHS-PRCC 17-24 °C, con el máximo de la zona óptima como tope [derivado].
    "temperatura_maxima": 20.0,       # [°C] [supuesto]
    # Grados por encima del máximo con los que el empuje hacia abajo llega a 1
    "margen_temperatura": 1.0,        # [°C] [supuesto]
    # Grados ANTES del máximo desde los que ya evita el agua (revisión del
    # 15/12/2026). Los peces responden de forma gradual a un gradiente de
    # temperatura y no como un interruptor; con 0 se vuelve a la regla de umbral,
    # que hacía oscilar al cardumen justo en el borde de los 20 °C. Ninguna fuente
    # leída da la cifra para la anchoveta [supuesto] → LHS-PRCC.
    "anticipacion_temperatura": 1.0,  # [°C] [supuesto]
    # Plancton mínimo en la celda para comer (estado COMER)
    "umbral_comer": 0.2,              # [adimensional] [supuesto]
    # Plancton que come cada anchoveta-agente por paso
    "consumo_por_paso": 1e-4,         # [adimensional] [supuesto]
    # Peso del gradiente de plancton al buscar alimento (estado NADAR)
    "peso_plancton": 0.2,             # [supuesto]
    # Decisión D3 [supuesto]: de noche no evita el agua cálida y sube a comer;
    # reproduce que en El Niño la anchoveta sube a los primeros 40 m de noche
    # (Castillo et al. 2025) [fuente del patrón].
    "evita_calor_de_noche": False,
    # Salida y regreso (revisión del 15/12/2026). Cada anchoveta-agente cuenta el
    # tiempo de luz que pasa en agua sobre su temperatura máxima, pegada al piso
    # (fondo u oxiclina) sin poder bajar más; el contador vuelve a 0 en cuanto
    # está en agua apta. Al llegar a la tolerancia emigra hacia la costa (borde
    # de la isla): en El Niño la anchoveta se repliega hacia la costa (IMARPE,
    # crucero 9711; "33 años de aplicación hidroacústica"). Ninguna fuente leída
    # da cuánto aguanta antes de irse: un día de luz [supuesto] → LHS-PRCC.
    "tolerancia_sin_refugio": 12 * 3600.0,   # [s] [supuesto]
    # Peso del rumbo hacia la costa frente a las reglas del cardumen al emigrar
    "peso_emigrar": 0.8,              # [supuesto]
    # Cuando vuelve a haber agua apta, los cardúmenes que salieron vuelven a
    # entrar desde la costa uno tras otro, con este intervalo entre cardúmenes
    "intervalo_regreso": 300.0,       # [s] [supuesto]
}

# Huida con memoria corta y contagio (decisión C4: regla de la prueba 03)
HUIDA = {
    "radio_deteccion": 4.0,       # [unidades] [supuesto] prueba 03
    "memoria_pasos": 10,          # [pasos] [supuesto] prueba 03
    "factor_velocidad": 1.5,      # velocidad de huida / normal [supuesto] prueba 03
    "factor_giro": 2.0,           # giro máximo al huir / normal [supuesto] prueba 03
    # Vecinas más cercanas a las que mira para contagiarse. Ballerini et al. (2008)
    # dan 6-7 vecinos en estorninos [por verificar en el texto]; prueba 03 [supuesto]
    "vecinas_contagio": 7,
}

# Depredador de prueba del experimento 2 (fase 3; no es un agente del modelo final)
DEPREDADOR_PRUEBA = {
    "velocidad": 5.0,             # [unidades/s] [supuesto] prueba 03
    "radio_captura": 0.6,         # [unidades] [supuesto] prueba 03
    "distancia_inicio": 25.0,     # [unidades] desde el centro del cardumen [supuesto]
    "duracion_ataque": 200,       # [pasos] (20 s) [supuesto]
    "pausa_entre_ataques": 50,    # [pasos] (5 s) [supuesto]
}

# ---------------------------------------------------------------------------
# Aves guaneras (fase 4): guanay y piquero
# ---------------------------------------------------------------------------
# Las velocidades bajo el agua están en la escala del cardumen: las anchovetas
# nadan a 3 m/s y huyen a 4.5 m/s (escala de Couzin, decisión C3), así que el
# ave debe ser más rápida para alcanzarlas. Por eso se toman de la prueba 03.
AVES = {
    "velocidad_vuelo": 10.0,         # [m/s] [supuesto] (sin fuente; prueba 04)
    "altura_vuelo": 10.0,            # [m] sobre el agua [supuesto]
    "giro_busqueda": 0.5,            # [rad/s] desvío máximo al buscar [supuesto] prueba 04
    # Ve un cardumen si está a menos de esta distancia horizontal y a menos de su
    # profundidad de buceo (profundidad útil)
    "radio_deteccion_peces": 40.0,   # [m] [supuesto]
    # Realce local: ve a otras aves zambulléndose solo si están cerca (percepción
    # limitada). Thiebault et al. (2014) dan reacción a < 10 km en el alcatraz del
    # Cabo, pero en el volumen comprimido de 600 m eso haría que cada ave viera
    # todas las zambullidas (información global). Se fija en 150 m, un cuarto del
    # volumen [supuesto], y entra al LHS-PRCC (revisión del 15/12/2026).
    "radio_social": 150.0,           # [m] [supuesto]
    # Para medir bandadas: dos aves que se zambullen a menos de esta distancia
    # horizontal están en la misma bandada (solo para la métrica, no para decidir)
    "distancia_bandada": 20.0,       # [m] [supuesto]
    "radio_inicio_buceo": 5.0,       # [m] horizontal; empieza a zambullirse [supuesto]
    "radio_captura": 1.0,            # [m] [supuesto] (1 unidad, como la prueba 03)
    # Decisión A4: recuerda la última zona con peces durante unos minutos
    "memoria": 300.0,                # [s] [supuesto]
    # Decisión A2: energía en unidades arbitrarias, todo [supuesto] → LHS-PRCC
    "energia_inicial": 1.0,          # [supuesto] energía al salir de la isla el primer día
    "gasto_vuelo": 1.0 / (4 * 3600.0),     # [1/s] [supuesto] sin comer, muere en 4 h de vuelo
    "gasto_buceo": 3.0 / (4 * 3600.0),     # [1/s] [supuesto] bucear cuesta el triple
    "gasto_reposo": 1.0 / (24 * 3600.0),   # [1/s] [supuesto] en la isla
    "ganancia_por_pez": 0.02,        # [supuesto] por anchoveta capturada
    "capacidad_buche": 20,           # [supuesto] anchovetas antes de volver a la isla
    "descanso_isla": 600.0,          # [s] [supuesto] en la isla antes de volver a salir
    "fraccion_guanay": 2.0 / 3.0,    # [supuesto] resto: piqueros
}

# Aprendizaje entre viajes (revisión del 15/12/2026): cada especie elige el rumbo
# de salida con su propia regla (ESPECIES[...]["regla_salida"]). Weimerskirch et
# al. (2010), con GPS en Perú: los guanayes forman una balsa frente a la colonia
# cuya posición sigue el rumbo de las bandadas que regresan, y salen en esa
# dirección; los piqueros se guían sobre todo por su memoria personal. El
# artículo no da cifras de cuánto dura la información ni de su precisión.
APRENDIZAJE = {
    # Cuánto tiempo sigue en la balsa el rumbo de un guanay que volvió con peces
    "memoria_balsa": 1800.0,          # [s] [supuesto]
    # Desvío al azar del rumbo que toma de la balsa (la balsa indica una
    # dirección, no un punto)
    "dispersion_rumbo_balsa": 0.35,   # [rad] (~20°) [supuesto]
    # Piquero: guarda el sitio de su último viaje con peces y lo olvida tras un
    # viaje sin peces (regla "gana-se-queda, pierde-cambia") [supuesto]
}

ESPECIES = {
    "guanay": {   # buceador de persecución
        "buceo_maximo": BUCEO_MAXIMO["guanay"],   # [m] [fuente] Weimerskirch 2012
        "velocidad_buceo": 5.0,                   # [m/s] [supuesto] prueba 03
        "duracion_buceo": 40.0,                   # [s] máximo bajo el agua [supuesto]
        # Al salir de la isla se guía por la balsa de la colonia: el rumbo de las
        # aves que volvieron con peces [fuente] Weimerskirch et al. 2010
        "regla_salida": "balsa",
    },
    "piquero": {  # buceador en picada
        "buceo_maximo": BUCEO_MAXIMO["piquero"],  # [m] [fuente] Weimerskirch 2012
        "velocidad_buceo": 8.0,                   # [m/s] [supuesto] picada más rápida
        "duracion_buceo": 10.0,                   # [s] [supuesto]
        # Al salir de la isla se guía por su propia memoria: vuelve al sitio de su
        # último viaje con peces [fuente] Weimerskirch et al. 2010
        "regla_salida": "memoria_propia",
    },
}
