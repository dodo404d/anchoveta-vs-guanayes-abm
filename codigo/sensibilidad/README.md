# Sensibilidad

Análisis LHS-PRCC (fase 6), como en la PC3 (Marino et al. 2008). Se ejecuta desde la raíz del proyecto.

| Archivo | Contenido | Salidas |
|---|---|---|
| `lhs_prcc.py` | 31 parámetros (30 [supuesto] y uno ficticio de control) con distribución triangular, 100 muestras LHS, PRCC cada 5 min con su p-valor. Se corre en El Niño moderado (por defecto) y en año normal (`--escenario normal`). En la laptop, con 10 procesos, ~1 h por escenario; la versión final se corrió en Google Cloud (`nube/`) | `resultados/lhs_prcc/` y `figuras/f06_*.png` (moderado); `resultados/lhs_prcc_normal/` y `figuras/f06_*_normal.png` (normal) |

Las corridas se guardan una por una en `corridas.csv`: si se interrumpe, al volver a ejecutarlo continúa. Si cambian los parámetros, hay que borrar ese archivo antes.
Para recalcular solo el PRCC: `python codigo/sensibilidad/lhs_prcc.py prcc`.
