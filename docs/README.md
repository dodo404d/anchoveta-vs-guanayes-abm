# Documentación del proyecto

| Archivo | Contenido |
|---|---|
| `REQUISITOS.md` | Lo que evalúa el profesor y cómo lo cubre el proyecto |
| `PLAN.md` | Idea, agentes, ambiente, métricas y experimentos |
| `ESTUDIO_AGENTES_Y_AMBIENTE.md` | Estudio previo: qué agentes, cuánto realismo, qué ambiente, y pruebas internas |
| `fases/` | Un archivo por fase, en el orden de trabajo |
| `DECISIONES_PENDIENTES.md` | Avance de las fases y decisiones (☑ tomada, ☐ abierta), generales y por fase |
| `TECNOLOGIAS.md` | Herramientas, versiones y rendimiento medido en la laptop |
| `GUIA_GOOGLE_CLOUD.md` | Cómo correr los experimentos 3 y 4 y los LHS-PRCC en una VM de Google Cloud |
| `DESCRIPCION_MODELO.md` | Descripción del modelo con el protocolo ODD (Grimm et al. 2020) |
| `AUTOMATAS.md` | Autómatas de la anchoveta y de las aves, con sus diagramas y tablas de transición |
| `PARAMETROS.md` | Tabla final de parámetros con su origen y su rango en el LHS-PRCC (generada) |
| `AVANCE.md` | Registro de lo hecho y tabla de parámetros de la fase 0 |
| `FUENTES.txt` | Fuentes con su marca de verificación |

## Orden de las fases

| Fase | Archivo | Depende de |
|---|---|---|
| 0 | `fases/FASE_00_fuentes_y_parametros.md` (hecha) | — |
| 1 | `fases/FASE_01_ambiente_3d.md` (hecha) | 0 |
| 2 | `fases/FASE_02_cardumen.md` (hecha) | 1 |
| 3 | `fases/FASE_03_anchoveta_ambiente_y_huida.md` (hecha) | 2 |
| 4 | `fases/FASE_04_aves.md` (hecha) | 3 |
| 5 | `fases/FASE_05_escenarios_y_experimentos.md` (hecha) | 4 |
| 6 | `fases/FASE_06_sensibilidad_lhs_prcc.md` (hecha) | 5 |
| 7 | `fases/FASE_07_visor_3d.md` (hecha) | 4 (en paralelo con 5 y 6) |
| 8 | `fases/FASE_08_automatas_y_documentacion.md` (hecha) | 3 y 4 |
| 9 | `fases/FASE_09_entregables.md` (en curso) | 5, 6, 7 y 8 |

Cada archivo de fase indica su objetivo, de qué depende, sus tareas, los archivos que produce, el criterio de terminado y las decisiones que necesita.
