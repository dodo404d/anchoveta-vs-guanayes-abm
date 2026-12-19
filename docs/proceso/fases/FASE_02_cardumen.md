# Fase 2: cardumen 3D (anchoveta social)

**Estado:** hecha (13/12/2026). Resultados en `docs/proceso/AVANCE.md`. Queda pendiente comparar a la vista las figuras con las Fig. 3 y 4 del paper.

## Objetivo

Programar la anchoveta con las reglas de zonas de Couzin et al. (2002) y demostrar con números que el orden colectivo emerge: enjambre, toro (remolino) y grupo paralelo.

## Depende de

- Fase 1 (ambiente).
- Decisión C1 (regla de vecinos) y C2 (número de anchovetas).

## Tareas

1. `codigo/modelo/anchoveta.py`: reglas de repulsión, orientación y atracción, volumen ciego, ruido y giro máximo. Partir de `pruebas/prototipo_couzin.py`, pero respetando los límites del ambiente.
2. Regla de vecinos según C1 (la prueba 02 mostró que k = 7 puro fragmenta el cardumen; ver la prueba 05).
3. `codigo/modelo/metricas.py`: polarización, momento angular (Couzin 2002, ec. 4-5), distancia al vecino más cercano, número de grupos y profundidad media.
4. Experimento 1, diagrama de fases: barrer Δro y Δra (0-15) sin depredadores, con réplicas, en paralelo con `multiprocessing`. Incluir la prueba de memoria colectiva (histéresis) si hay tiempo.
5. Figuras: p y m en el tiempo (con bandas de réplicas) y mapas de p y m sobre (Δro, Δra), como la Fig. 3 del paper.

## Salidas

- `codigo/modelo/anchoveta.py`, `codigo/modelo/metricas.py`, `codigo/experimentos/exp1_diagrama_fases.py`.
- `resultados/exp1/*.csv`, `figuras/f02_*.png`.

## Criterio de terminado

- Se reproducen los cuatro estados de Couzin con valores de p y m comparables a la Fig. 3 del paper (la prueba 02 ya lo logró con 100 peces y la regla métrica).
- El cardumen respeta superficie, fondo y oxiclina.

## Decisiones de esta fase

C1, C2, C3 (ver `docs/proceso/DECISIONES_PENDIENTES.md`).

## Estado

Terminada el 13/12/2026 (ver `docs/proceso/AVANCE.md`).
