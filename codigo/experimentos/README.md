# Experimentos

Experimentos 1 a 4 con réplicas en paralelo (fases 2 a 5). Se ejecutan desde la raíz del proyecto.

| Archivo | Contenido | Salidas |
|---|---|---|
| `exp1_diagrama_fases.py` | Estados del cardumen: series, diagrama de fases e histéresis (fase 2). En 2 núcleos tarda cerca de una hora y media | `resultados/exp1/`, `figuras/f02_*.png` |
| `exp2_ataque.py` | Ataque de un depredador de prueba (huida individual frente a contagiada) y profundidad por escenario, de día y de noche (fase 3). En 2 núcleos tarda unos 25 minutos | `resultados/exp2/`, `figuras/f03_*.png` |
| `medir_tiempos.py` | Tiempo por paso del cardumen en el ambiente (decisión E4) | tabla en pantalla |

El diagrama de fases se guarda casilla por casilla: si se interrumpe, al volver a ejecutarlo continúa.
Para repetirlo desde cero hay que borrar `resultados/exp1/diagrama_fases.csv`.
