# Autómatas y parámetros

Documentación del modelo (fase 8). Se ejecuta desde la raíz del proyecto.

| Archivo | Contenido | Salidas |
|---|---|---|
| `dibujar_automatas.py` | Diagramas en blanco y negro de los autómatas de la anchoveta, el guanay y el piquero, con el estilo de Segovia-Juárez et al. (2004) | `figuras/automatas/anchoveta.png`, `guanay.png`, `piquero.png` |
| `verificar_automatas.py` | Corre el modelo (año normal, El Niño fuerte con salida y regreso, ventana del guanay) y comprueba que cada cambio de estado sea una flecha de los diagramas. Unos 5 min | tabla en pantalla |
| `tabla_parametros.py` | Lee `codigo/modelo/parametros.py` y arma la tabla de parámetros con su origen y su rango en el LHS-PRCC | `docs/PARAMETROS.md` |

Las explicaciones están en `docs/AUTOMATAS.md` y `docs/DESCRIPCION_MODELO.md`.
