# Fase 5: escenarios de El Niño y experimentos con réplicas

**Estado:** hecha (14/12/2026). Resultados en `docs/proceso/AVANCE.md`. El colapso es un umbral entre 90 y 100 m de oxiclina.

## Objetivo

Responder la pregunta central: ¿a qué profundidad del hábitat de la anchoveta colapsa la alimentación de las aves, y es gradual o un umbral?

## Depende de

- Fase 4.
- Decisión E1 (número de réplicas y duración de cada corrida).

## Tareas

1. `codigo/experimentos/corridas.py`: ejecutar escenarios en paralelo con `multiprocessing` y guardar series de tiempo en CSV.
2. Experimento 4, barrido de El Niño: variar la profundidad de la oxiclina desde el valor normal hasta el de El Niño fuerte en pasos regulares, con réplicas.
3. Series en el tiempo con bandas (media ± desviación o percentiles): aves vivas, capturas por ave, anchovetas vivas, profundidad media de la anchoveta, polarización y tamaño de las bandadas.
4. Tabla comparativa normal, moderado y fuerte.
5. Gráfica de capturas por ave frente a la profundidad de la oxiclina, con las profundidades de buceo marcadas, para ver si hay umbral.

## Salidas

- `codigo/experimentos/exp4_barrido_nino.py`, `resultados/exp4/*.csv`, `figuras/f05_*.png`.

## Criterio de terminado

- Cada curva tiene al menos el número de réplicas acordado en E1.
- Las conclusiones se escriben como comparaciones dentro del modelo, no como predicciones.

## Estado

Terminada el 14/12/2026. Los experimentos 2, 3 y 4 se repitieron con el modelo final en Google Cloud el 15/12/2026 (segunda ronda, ver `docs/proceso/AVANCE.md`).
