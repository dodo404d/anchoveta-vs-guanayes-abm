# Experimentos

Experimentos 1 a 4 con réplicas en paralelo (fases 2 a 5). Se ejecutan desde la raíz del proyecto.

| Archivo | Contenido | Salidas |
|---|---|---|
| `exp1_diagrama_fases.py` | Estados del cardumen: series, diagrama de fases e histéresis (fase 2). En 2 núcleos tarda cerca de una hora y media | `resultados/exp1/`, `figuras/f02_*.png` |
| `exp2_ataque.py` | Ataque de un depredador de prueba (huida individual frente a contagiada) y profundidad por escenario, de día y de noche (fase 3). En 2 núcleos tarda unos 40 minutos | `resultados/exp2/`, `figuras/f03_*.png` |
| `exp3_realce_local.py` | Aves con y sin realce local (10, 50 y 150 aves) y simulación completa en los tres escenarios (fase 4). En 2 núcleos tarda unos 45 minutos | `resultados/exp3/`, `figuras/f04_*.png` |
| `corridas.py` | Una corrida completa con mediciones en el tiempo; la usan el experimento 4 y el LHS-PRCC | — |
| `exp4_barrido_nino.py` | Barrido de la intensidad de El Niño: 9 niveles de oxiclina de 50 a 120 m, 20 réplicas de 30 min (fase 5). En 2 núcleos tarda unas 3 h | `resultados/exp4/`, `figuras/f05_*.png` |
| `medir_tiempos.py` | Tiempo por paso del cardumen en el ambiente (decisión E4) | tabla en pantalla |

El diagrama de fases se guarda casilla por casilla: si se interrumpe, al volver a ejecutarlo continúa.
Para repetirlo desde cero hay que borrar `resultados/exp1/diagrama_fases.csv`.
