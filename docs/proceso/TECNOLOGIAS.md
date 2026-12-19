# Tecnologías

El modelo y el visor corren en local, en una laptop con i5-13420H (8 núcleos, 12 hilos), 32 GB de RAM y Windows 11. Las corridas largas (experimentos 2-4 y LHS-PRCC) se hicieron en una VM de Google Cloud con 32 núcleos (`../GUIA_GOOGLE_CLOUD.md`). No hace falta GPU.

## Base

| Uso | Herramienta | Versión probada | Estado |
|---|---|---|---|
| Lenguaje | Python | 3.14.3 | instalado |
| Cálculo vectorial | numpy | 2.4.4 | instalado |
| Vecinos y grafos | scipy (`cKDTree`, `connected_components`) | 1.17.1 | instalado |
| Figuras y curvas en el tiempo | matplotlib | 3.10.8 | instalado |
| Ventana, teclado y ratón del visor | pygame-ce | 2.5.8 | instalado |
| Dibujo 3D del visor | PyOpenGL | 3.1.10 | instalado |
| Paneles del visor (botones, gráficas, leyenda) | imgui-bundle (Dear ImGui + ImPlot) | 1.93.101 | instalado (decisión V2) |
| Réplicas en paralelo | `multiprocessing` (biblioteca estándar) | — | incluido en Python |
| Sensibilidad | LHS-PRCC en Python (`scipy.stats.qmc.LatinHypercube` y correlación de rangos parcial), como en la PC3 | — | hecho (`codigo/sensibilidad/lhs_prcc.py`) |
| Notebook final | Jupyter | — | no instalado todavía (fase 9) |
| Control de versiones | Git y GitHub | — | repositorio propio (G1) |

Instalación: `pip install -r requirements.txt`.

## Opcional

| Uso | Herramienta | Cuándo |
|---|---|---|
| Acelerar el paso del cardumen | numba 0.68.1 (tiene rueda para Python 3.14 en Windows; no está instalado) | Solo si el modelo integrado no llega a la velocidad necesaria. Ver la decisión T1. |
| Paquete LHS-PRCC del curso (crun + prcc en WSL) | el de la PC3 | Solo si se quiere repetir el flujo de clase para la presentación. |

## Lo que dicen las pruebas internas (`pruebas/`)

Tiempo por paso del cardumen en esta laptop (prueba 01, cardumen ya formado):

| Anchovetas | Regla métrica de Couzin (todos los vecinos dentro de ra) | Regla topológica, k = 7 | Bucle por pez (estilo del curso) |
|---|---|---|---|
| 100 | 5.6 ms | 2.0 ms | 164 ms |
| 250 | 34.7 ms | 3.0 ms | 878 ms |
| 500 | 96.9 ms | 5.7 ms | — |
| 1 000 | 324 ms | 10.1 ms | — |
| 2 000 | 1 087 ms | 22.0 ms | — |

Consecuencias:

1. La regla métrica original crece con el cuadrado de N, porque en un cardumen compacto cada pez tiene cientos de vecinos dentro de ra. Con más de ~300 peces ya no sirve ni para el visor ni para las réplicas.
2. La variante topológica (cada pez atiende solo a sus k vecinos más cercanos; Ballerini et al. 2008) es entre 15 y 50 veces más rápida y además es la forma natural de la "memoria y percepción limitadas" que pide el profesor.
3. Un bucle por pez en Python puro es 30-80 veces más lento que la versión con numpy. El núcleo del paso irá vectorizado y explicado línea por línea; las reglas de decisión de cada agente (autómatas de las aves y estados de la anchoveta) sí pueden ir con bucles explícitos.
4. Presupuesto del visor: a 30 cuadros por segundo hay ~33 ms por cuadro. Caben ~1 000-1 500 anchovetas con la regla topológica y unas 100 aves.

Decisión final (C1 y C3): se usa la regla métrica de Couzin con 3 cardúmenes de 100 superindividuos; cada cardumen calcula sus vecinas por separado, así que el costo queda en el rango de 100 peces. El modelo completo con 60 aves tarda ~4.9 ms por paso y el visor corre a 54-57 cuadros por segundo.

## Reutilizado como referencia (solo lectura)

- `../Drones-bomberos-incendios-3D/codigo/visor_basico.py`: estructura del visor con pygame + PyOpenGL.
- El esquema de experimentos con `multiprocessing` del mismo proyecto.
