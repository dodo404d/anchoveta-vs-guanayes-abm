# Sensibilidad

Análisis LHS-PRCC (fase 6), como en la PC3 (Marino et al. 2008). Se ejecuta desde la raíz del proyecto.

| Archivo | Contenido | Salidas |
|---|---|---|
| `lhs_prcc.py` | 26 parámetros [supuesto] con distribución triangular, 100 muestras LHS en El Niño moderado, PRCC cada 5 min con su p-valor. En 2 núcleos tarda ~1.5 h | `resultados/lhs_prcc/`, `figuras/f06_*.png` |

Las corridas se guardan una por una en `resultados/lhs_prcc/corridas.csv`: si se interrumpe, al volver a ejecutarlo continúa.
Para recalcular solo el PRCC: `python codigo/sensibilidad/lhs_prcc.py prcc`.
