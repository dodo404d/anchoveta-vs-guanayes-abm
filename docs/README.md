# Documentación del proyecto

| Archivo | Contenido |
|---|---|
| `DESCRIPCION_MODELO.md` | Descripción del modelo con el protocolo ODD (Grimm et al. 2020) |
| `AUTOMATAS.md` | Autómatas de la anchoveta, el guanay y el piquero, con sus diagramas y tablas de transición |
| `PARAMETROS.md` | Tabla final de parámetros con su origen y su rango en el LHS-PRCC (generada) |
| `REQUISITOS.md` | Lo que evalúa el profesor y cómo lo cubre el proyecto |
| `FUENTES.txt` | Fuentes con su marca de verificación |
| `GUIA_GOOGLE_CLOUD.md` | Cómo correr los experimentos y los LHS-PRCC en una VM de Google Cloud |
| `presentacion/` | Guion de la exposición (`GUION.md`) y detalle de cada diapositiva (`DETALLE_PRESENTACION.md`) |
| `proceso/` | Registro de trabajo (ver abajo) |

## Registro de trabajo (`proceso/`)

| Archivo | Contenido |
|---|---|
| `PLAN.md` | Idea, agentes, ambiente, métricas y experimentos |
| `ESTUDIO_AGENTES_Y_AMBIENTE.md` | Estudio previo: qué agentes, cuánto realismo, qué ambiente, y pruebas internas |
| `fases/` | Un archivo por fase (0 a 9, todas hechas), con su objetivo, tareas, salidas y criterio de terminado |
| `DECISIONES_PENDIENTES.md` | Decisiones tomadas en cada fase (☑), con sus opciones |
| `AVANCE.md` | Registro de lo hecho y tabla de parámetros de la fase 0 |
| `TECNOLOGIAS.md` | Herramientas, versiones y rendimiento medido en la laptop |
| `GUIA_BLENDER.md` | Cómo se hicieron los modelos 3D de las aves |

## Fases

| Fase | Archivo | Depende de |
|---|---|---|
| 0 | `proceso/fases/FASE_00_fuentes_y_parametros.md` | — |
| 1 | `proceso/fases/FASE_01_ambiente_3d.md` | 0 |
| 2 | `proceso/fases/FASE_02_cardumen.md` | 1 |
| 3 | `proceso/fases/FASE_03_anchoveta_ambiente_y_huida.md` | 2 |
| 4 | `proceso/fases/FASE_04_aves.md` | 3 |
| 5 | `proceso/fases/FASE_05_escenarios_y_experimentos.md` | 4 |
| 6 | `proceso/fases/FASE_06_sensibilidad_lhs_prcc.md` | 5 |
| 7 | `proceso/fases/FASE_07_visor_3d.md` | 4 (en paralelo con 5 y 6) |
| 8 | `proceso/fases/FASE_08_automatas_y_documentacion.md` | 3 y 4 |
| 9 | `proceso/fases/FASE_09_entregables.md` | 5, 6, 7 y 8 |
