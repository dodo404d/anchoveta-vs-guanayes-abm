# Fase 6: sensibilidad LHS-PRCC

**Estado:** hecha (14/12/2026). Resultados en `docs/proceso/AVANCE.md`. Los parámetros que más pesan son la temperatura máxima de la anchoveta (A6) y la escala del cardumen (C3).

## Objetivo

Medir qué parámetros supuestos controlan los resultados, como en la PC3 (Marino et al. 2008).

## Depende de

- Fase 5.
- Decisión E2 (salidas y parámetros que entran).

## Tareas

1. Lista de parámetros [supuesto] de `docs/proceso/AVANCE.md` con su rango (por defecto ±50 %, distribución por decidir en E2).
2. Muestreo LHS (`scipy.stats.qmc.LatinHypercube`) y corridas en paralelo.
3. PRCC por salida y en varios tiempos, con su significancia.
4. Figuras: PRCC en el tiempo y barras en el tiempo final.

## Salidas

- `codigo/sensibilidad/lhs_prcc.py`, `resultados/lhs_prcc/*.csv`, `figuras/f06_*.png`.

## Criterio de terminado

- Tabla de PRCC con p-valores para las salidas principales (capturas por ave, aves vivas, polarización).

## Estado

Terminada el 14/12/2026. Repetida con el modelo final en Google Cloud el 15/12/2026 (31 parámetros, en El Niño moderado y en año normal; ver `docs/proceso/AVANCE.md`).
