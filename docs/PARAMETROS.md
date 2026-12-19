# Parámetros del modelo y su origen

Tabla generada con `python codigo/automatas/tabla_parametros.py` a partir de `codigo/modelo/parametros.py`; no se edita a mano. Las fuentes completas están en `docs/FUENTES.txt` y las decisiones en `docs/proceso/DECISIONES_PENDIENTES.md`.

Origen:

- fuente: valor tomado de una fuente leída.
- derivado: calculado a partir de fuentes o datos.
- supuesto: sin fuente; entra al análisis LHS-PRCC (fase 6) con el rango de la última columna (triangular, con el valor base como moda).

Total: 82 parámetros (17 de fuente, 4 derivados y 61 supuestos; 31 entran al LHS-PRCC).


## Volumen de simulación

| Parámetro | Valor | Unidad | Origen | Fuente o nota | Rango LHS-PRCC |
|---|---|---|---|---|---|
| `largo_x` | 600 | m | supuesto | Lados horizontales comprimidos: el forrajeo real llega a ~20 km de la colonia (Weimerskirch et al. 2012), aquí se reduce a unos cientos de metros. |  |
| `ancho_y` | 600 | m | supuesto |  |  |
| `profundidad_fondo` | 61 | m | derivado | Fondo real (revisión del 15/12/2026, opción A): mediana del fondo marino dentro del radio de forrajeo de 20 km de Isla Pescadores en ETOPO 2022 (NOAA, celdas de ~460 m; percentil 10 = 30 m, percentil 90 = 100 m). — ETOPO 2022 | 30 a 100 |
| `altura_aire` | 60 | m | supuesto | Altura del aire donde vuelan y buscan las aves |  |

## Isla guanera

| Parámetro | Valor | Unidad | Origen | Fuente o nota | Rango LHS-PRCC |
|---|---|---|---|---|---|
| `x` | 0 | m | supuesto | borde del volumen |  |
| `y` | 300 | m | supuesto | centro del lado |  |
| `radio` | 40 | m | supuesto | tamaño en el visor y zona de llegada |  |

## Escenarios de El Niño

| Parámetro | Valor | Unidad | Origen | Fuente o nota | Rango LHS-PRCC |
|---|---|---|---|---|---|
| `normal.profundidad_oxiclina` | 50 | m | fuente | Bertrand et al. 2010 |  |
| `nino_moderado.profundidad_oxiclina` | 85 | m | derivado | punto medio |  |
| `nino_fuerte.profundidad_oxiclina` | 120 | m | fuente | Castillo et al. 2025 |  |

## Otras constantes

| Parámetro | Valor | Unidad | Origen | Fuente o nota | Rango LHS-PRCC |
|---|---|---|---|---|---|
| `ESPESOR_BORDE_OXICLINA` | 10 | m | supuesto |  |  |

## Ciclo día-noche

| Parámetro | Valor | Unidad | Origen | Fuente o nota | Rango LHS-PRCC |
|---|---|---|---|---|---|
| `horas_de_luz` | 12 | h | derivado | A 12°S el día dura entre ~11.4 y ~12.8 h a lo largo del año; se usa 12 h |  |
| `hora_amanecer` | 6 | h | derivado |  |  |
| `hora_inicial` | 7 | h | supuesto | Hora del día al empezar la simulación |  |
| `factor_tiempo` | 1 |  | supuesto | Segundos de día simulado por segundo de simulación. 1 = tiempo real. |  |

## Plancton (campo del ambiente)

| Parámetro | Valor | Unidad | Origen | Fuente o nota | Rango LHS-PRCC |
|---|---|---|---|---|---|
| `celda_horizontal` | 20 | m | supuesto |  |  |
| `celda_vertical` | 5 | m | supuesto |  |  |
| `numero_parches` | 4 |  | supuesto |  |  |
| `radio_parche` | 60 | m | supuesto | Los puntos calientes depredador-presa miden menos de 10 km (Bertrand et al. 2014); en la escala comprimida se usan parches de decenas de metros. |  |
| `profundidad_caracteristica` | 20 | m | supuesto | El plancton se concentra arriba y decae con la profundidad |  |
| `capacidad` | 1 |  | supuesto | concentración máxima (adimensional) |  |
| `fondo` | 0.05 |  | supuesto | concentración fuera de los parches |  |
| `tasa_recuperacion` | 0.001667 | 1/s | supuesto | regreso hacia la capacidad |  |

## Buceo de las aves (referencias)

| Parámetro | Valor | Unidad | Origen | Fuente o nota | Rango LHS-PRCC |
|---|---|---|---|---|---|
| `buceo_maximo.guanay` | 32 | m | fuente | Weimerskirch et al. 2012 |  |
| `buceo_maximo.piquero` | 10 | m | fuente | Weimerskirch et al. 2012 ("ocasionalmente") |  |
| `buceo_mediana.guanay` | 4 | m | fuente | Weimerskirch et al. 2012 |  |
| `buceo_mediana.piquero` | 2 | m | fuente | Weimerskirch et al. 2012 |  |

## Cardumen de anchovetas (Couzin et al. 2002)

| Parámetro | Valor | Unidad | Origen | Fuente o nota | Rango LHS-PRCC |
|---|---|---|---|---|---|
| `radio_repulsion` | 1 | unidades | fuente | Couzin 2002, Tabla 1 |  |
| `campo_percepcion` | 270 | grados | fuente | Couzin 2002, Fig. 3 |  |
| `giro_maximo` | 40 | grados/s | fuente | Couzin 2002, Fig. 3 |  |
| `velocidad` | 3 | unidades/s | fuente | Couzin 2002, Fig. 3 |  |
| `ruido` | 0.05 | rad | fuente | Couzin 2002, Fig. 3 |  |
| `paso_tiempo` | 0.1 | s | fuente | Couzin 2002 |  |
| `inclinacion_maxima` | 30 | grados | supuesto | Inclinación máxima del rumbo respecto a la horizontal (revisión del 17/12/2026). — entra al LHS-PRCC | 10 a 45 |
| `numero` | 100 |  | supuesto | Anchovetas-agente por cardumen. Decisión C2: 300 en total; desde la fase 4 se reparten en 3 cardúmenes de 100 (el experimento 2 usa uno de 300) |  |
| `metros_por_unidad` | 1 | m | supuesto | Decisión C3 (revisada el 14/12/2026 para la fase 4): cada anchoveta-agente es un superindividuo (Scheffer et al. 1995), un grupo de anchovetas que se mueve junto, y 1 unidad de Couzin = 1 m . | 0.5 a 1.5 |
| `peces_por_agente` | 1000 |  | supuesto | Anchovetas que representa cada superindividuo; una captura le resta una |  |
| `numero_cardumenes` | 3 |  | supuesto | Cardúmenes en el volumen y agentes por cardumen (fase 4, consultado el 14/12/2026) |  |
| `radio_inicial_100` | 6 | unidades | supuesto | Radio de la esfera donde aparecen 100 peces (crece con la raíz cúbica de N) |  |
| `profundidad_inicial` | 7 | m | fuente | Profundidad donde aparece el cardumen: mediana de 7 m en año normal — Weimerskirch et al. 2012 |  |

## Anchoveta frente al ambiente

| Parámetro | Valor | Unidad | Origen | Fuente o nota | Rango LHS-PRCC |
|---|---|---|---|---|---|
| `temperatura_maxima` | 20 | °C | supuesto | Decisión A6. Ninguna fuente leída da un umbral: Castillo et al. (2022) registran cardúmenes con temperatura superficial de 14.5-24.0 °C en la zona óptima y 16.1-25.0 °C en la de estrés. | 17 a 24 |
| `margen_temperatura` | 1 | °C | supuesto | Grados por encima del máximo con los que el empuje hacia abajo llega a 1 | 0.5 a 1.5 |
| `anticipacion_temperatura` | 1 | °C | supuesto | Grados ANTES del máximo desde los que ya evita el agua (revisión del 15/12/2026). | 0 a 2 |
| `umbral_comer` | 0.2 | adimensional | supuesto | Plancton mínimo en la celda para comer (estado COMER) | 0.1 a 0.3 |
| `consumo_por_paso` | 0.0001 | adimensional | supuesto | Plancton que come cada anchoveta-agente por paso | 5e-05 a 0.00015 |
| `peso_plancton` | 0.2 |  | supuesto | Peso del gradiente de plancton al buscar alimento (estado NADAR) | 0.1 a 0.3 |
| `evita_calor_de_noche` | False |  | supuesto | Decisión D3 : de noche no evita el agua cálida y sube a comer; reproduce que en El Niño la anchoveta sube a los primeros 40 m de noche (Castillo et al. 2025) . |  |
| `tolerancia_sin_refugio` | 43200 | s | supuesto | Salida y regreso (revisión del 15/12/2026). Cada anchoveta-agente cuenta el tiempo de luz que pasa en agua sobre su temperatura máxima, pegada al piso (fondo u oxiclina) sin poder bajar más; el contador vuelve a 0 en cuanto está … |  |
| `peso_emigrar` | 0.8 |  | supuesto | Peso del rumbo hacia la costa frente a las reglas del cardumen al emigrar |  |
| `intervalo_regreso` | 300 | s | supuesto | Cuando vuelve a haber agua apta, los cardúmenes que salieron vuelven a entrar desde la costa uno tras otro, con este intervalo entre cardúmenes |  |

## Huida y contagio de la alarma

| Parámetro | Valor | Unidad | Origen | Fuente o nota | Rango LHS-PRCC |
|---|---|---|---|---|---|
| `radio_deteccion` | 4 | unidades | supuesto | prueba 03 | 2 a 6 |
| `memoria_pasos` | 10 | pasos | supuesto | prueba 03 | 5 a 15 |
| `factor_velocidad` | 1.5 |  | supuesto | velocidad de huida / normal prueba 03 | 0.75 a 2.25 |
| `factor_giro` | 2 |  | supuesto | giro máximo al huir / normal prueba 03 | 1 a 3 |
| `vecinas_contagio` | 7 |  | supuesto | Vecinas más cercanas a las que mira para contagiarse. Ballerini et al. (2008) dan 6-7 vecinos en estorninos [por verificar en el texto]; prueba 03 | 4 a 10 |

## Aves guaneras

| Parámetro | Valor | Unidad | Origen | Fuente o nota | Rango LHS-PRCC |
|---|---|---|---|---|---|
| `velocidad_vuelo` | 10 | m/s | supuesto | (sin fuente; prueba 04) | 5 a 15 |
| `altura_vuelo` | 10 | m | supuesto | sobre el agua |  |
| `giro_busqueda` | 0.5 | rad/s | supuesto | desvío máximo al buscar prueba 04 |  |
| `radio_deteccion_peces` | 40 | m | supuesto | Ve un cardumen si está a menos de esta distancia horizontal y a menos de su profundidad de buceo (profundidad útil) | 20 a 60 |
| `radio_social` | 150 | m | supuesto | Realce local: ve a otras aves zambulléndose solo si están cerca (percepción limitada). | 75 a 225 |
| `distancia_bandada` | 20 | m | supuesto | Para medir bandadas: dos aves que se zambullen a menos de esta distancia horizontal están en la misma bandada (solo para la métrica, no para decidir) |  |
| `radio_inicio_buceo` | 5 | m | supuesto | horizontal; empieza a zambullirse | 2.5 a 7.5 |
| `radio_captura` | 1 | m | supuesto | (1 unidad, como la prueba 03) | 0.5 a 1.5 |
| `memoria` | 300 | s | supuesto | Decisión A4: recuerda la última zona con peces durante unos minutos | 150 a 450 |
| `energia_inicial` | 1 |  | supuesto | energía al salir de la isla el primer día |  |
| `gasto_vuelo` | 6.944e-05 | 1/s | supuesto | sin comer, muere en 4 h de vuelo | 3.472e-05 a 0.0001042 |
| `gasto_buceo` | 0.0002083 | 1/s | supuesto | bucear cuesta el triple | 0.0001042 a 0.0003125 |
| `gasto_reposo` | 1.157e-05 | 1/s | supuesto | en la isla |  |
| `ganancia_por_pez` | 0.02 |  | supuesto | por anchoveta capturada | 0.01 a 0.03 |
| `capacidad_buche` | 20 |  | supuesto | anchovetas antes de volver a la isla | 10 a 30 |
| `descanso_isla` | 600 | s | supuesto | en la isla antes de volver a salir | 300 a 900 |
| `fraccion_guanay` | 0.6667 |  | supuesto | resto: piqueros |  |

## Aprendizaje entre viajes

| Parámetro | Valor | Unidad | Origen | Fuente o nota | Rango LHS-PRCC |
|---|---|---|---|---|---|
| `memoria_balsa` | 1800 | s | supuesto | Cuánto tiempo sigue en la balsa el rumbo de un guanay que volvió con peces | 900 a 2700 |
| `dispersion_rumbo_balsa` | 0.35 | rad | supuesto | Desvío al azar del rumbo que toma de la balsa (la balsa indica una dirección, no un punto) — (~20°) | 0.175 a 0.525 |

## Diferencias entre guanay y piquero

| Parámetro | Valor | Unidad | Origen | Fuente o nota | Rango LHS-PRCC |
|---|---|---|---|---|---|
| `guanay.buceo_maximo` | 32 | m | fuente | Weimerskirch 2012 |  |
| `guanay.velocidad_buceo` | 5 | m/s | supuesto | prueba 03 | 2.5 a 7.5 |
| `guanay.duracion_buceo` | 40 | s | supuesto | máximo bajo el agua | 20 a 60 |
| `guanay.regla_salida` | balsa |  | fuente | Al salir de la isla se guía por la balsa de la colonia: el rumbo de las aves que volvieron con peces Weimerskirch et al. 2010 |  |
| `piquero.buceo_maximo` | 10 | m | fuente | Weimerskirch 2012 |  |
| `piquero.velocidad_buceo` | 8 | m/s | supuesto | picada más rápida | 4 a 12 |
| `piquero.duracion_buceo` | 10 | s | supuesto |  | 5 a 15 |
| `piquero.regla_salida` | memoria_propia |  | fuente | Al salir de la isla se guía por su propia memoria: vuelve al sitio de su último viaje con peces Weimerskirch et al. 2010 |  |

Nota: el escenario moderado es la intensidad 0.5 entre el año normal y El Niño fuerte (la oxiclina y la temperatura se interpolan).
