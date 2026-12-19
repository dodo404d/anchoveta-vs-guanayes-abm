# Plan: guanayes contra anchoveta durante El Niño (3D)

Proyecto final de Biología Computacional (UNI 2026-2), modelo basado en agentes. Los requisitos están en `../REQUISITOS.md`, las fuentes en `../FUENTES.txt`, el estudio previo en `ESTUDIO_AGENTES_Y_AMBIENTE.md`, las fases en `fases/` y las decisiones abiertas en `DECISIONES_PENDIENTES.md`.

> Actualización del 13/12/2026: el estudio previo mostró que la profundidad de la anchoveta la fija sobre todo la oxiclina (no solo la temperatura) y que la regla métrica de Couzin es la que reproduce los estados del cardumen. Donde este plan y las fases difieran, mandan las fases.

> Actualización del 16/12/2026: el modelo terminado está descrito en `../DESCRIPCION_MODELO.md` (protocolo ODD), sus autómatas en `../AUTOMATAS.md` y sus parámetros en `../PARAMETROS.md`. Este plan se conserva como la idea inicial.

## 1. Idea central

En años normales, el afloramiento frío frente a la costa peruana mantiene a la anchoveta cerca de la superficie, al alcance de las aves guaneras. Durante El Niño, el agua superficial se calienta, la anchoveta se hunde o se dispersa y las aves no la alcanzan. Hay mortandades masivas de aves, por ejemplo en El Niño 1997-98 y 2023 (cifras por verificar).

El modelo muestra cómo, a partir de agentes con reglas simples y memoria corta, emergen:

1. el cardumen (orden colectivo) desde peces dispersos;
2. la bola de cebo y los remolinos ante el ataque;
3. bandadas de caza sin líder, por realce local;
4. un umbral de colapso de la alimentación de las aves cuando la capa fría se hunde.

Ninguno de estos comportamientos está escrito en las reglas. Esa es la tesis que se demuestra con números.

Preguntas:

1. ¿Qué estados colectivos aparecen en el cardumen (enjambre, remolino, grupo paralelo) y de qué parámetros locales dependen?
2. ¿Cómo cambia el éxito de caza de las aves cuando se agrupan (realce local) frente a cuando cazan solas?
3. ¿A qué profundidad de la capa fría (intensidad de El Niño) colapsa la alimentación de las aves? ¿Es un cambio gradual o un umbral?

Las conclusiones son comparativas dentro del modelo, no predicciones.

## 2. Agentes

| Agente | Cantidad orientativa | Objetivo | Memoria limitada | Estados (autómata) |
|---|---|---|---|---|
| Anchoveta (*Engraulis ringens*) | 800-2 000 (final: 3 cardúmenes de 100 superindividuos de 1000 anchovetas) | Comer plancton, estar en agua fría, sobrevivir | Rumbo reciente y última amenaza vista (pocos pasos) | NADAR EN CARDUMEN, HUIR, PROFUNDIZAR, COMER |
| Guanay (*Leucocarbo bougainvillii*) | 60-150 (final: 40) | Comer y volver a la isla con energía | Última zona con peces y energía | BUSCAR, RECLUTAR, ZAMBULLIRSE, VOLVER A LA ISLA, MORIR |
| Piquero (*Sula variegata*) | 20-60 (final: 20) | Lo mismo; caza en picada desde el aire | Igual que el guanay | Igual, con PICADA en lugar de buceo de persecución |
| Bonito o lobo marino, opcional (no se incluyó) | 3-10 | Comer anchovetas desde abajo | Última posición del cardumen | PATRULLAR, PERSEGUIR, EMPUJAR HACIA ARRIBA |

Las cantidades son de simulación: cada anchoveta del modelo representa un grupo de peces reales (supuesto declarado).

Reglas base:

- **Anchoveta:** zonas de Couzin et al. (2002): repulsión, orientación y atracción. Percibe solo a sus k vecinas más cercanas o las que están dentro de un radio, con un ángulo ciego detrás. La huida se contagia a las vecinas. Prefiere su temperatura y sigue el gradiente de plancton.
- **Aves:** vuelan en bandada desde la isla. El realce local las atrae hacia las que se zambullen. Solo alcanzan peces hasta su profundidad máxima de buceo (por verificar según la especie). La energía baja con el vuelo y sube con las capturas; si llega a cero, el ave muere.
- Orden aleatorio de los agentes en cada paso, como en el modelo del granuloma del profesor (Segovia-Juárez et al. 2004).

## 3. Ambiente (no son agentes)

- Volumen 3D: aire sobre el mar y columna de agua de algunas decenas de metros. Las dimensiones se fijan en la fase 1.
- Temperatura por profundidad, con una termoclina que se hunde con El Niño. Escenarios: normal, El Niño moderado y El Niño fuerte, con perfiles tomados de datos reales (IMARPE, NOAA o Copernicus Marine; por verificar).
- Plancton como campo que se difunde y que consumen las anchovetas.
- Islas guaneras como base de las aves. Se puede usar una isla real (por ejemplo, del sistema de islas guaneras del Perú; por elegir).

## 4. Métricas (estadísticas en el tiempo, con réplicas)

| Nivel | Métrica | Qué muestra |
|---|---|---|
| Cardumen | Polarización (alineación media) | Orden colectivo emergente |
| Cardumen | Índice de giro (momento angular) | Remolino o bola de cebo emergente |
| Cardumen | Distancia media al vecino más cercano y número de grupos | Compactación ante el ataque y fragmentación |
| Aves | Tamaño de las bandadas de caza y tiempo hasta reclutar | Agrupamiento emergente sin líder |
| Global | Capturas por ave, aves vivas y anchovetas vivas | Resultado de la interacción |
| Global | Profundidad media de la anchoveta frente a la de la termoclina | Efecto de El Niño |

Experimentos:

1. **Diagrama de fases del cardumen:** variar los radios de orientación y atracción; aparecen enjambre, remolino y grupo paralelo, como en Couzin 2002.
2. **Con ataque y sin ataque:** la bola de cebo aparece solo con depredadores.
3. **Aves con realce local y sin él:** caza en grupo frente a caza individual.
4. **Barrido de El Niño:** profundidad de la termoclina frente a capturas y mortandad, para buscar el umbral.
5. **LHS-PRCC** sobre los parámetros supuestos (paquete del curso, como en la PC3).

## 5. Tecnologías

| Uso | Herramienta |
|---|---|
| Lenguaje | Python 3.14 (local) |
| Cálculo | numpy y scipy (`cKDTree` para vecinos); numba solo si hace falta |
| Figuras | matplotlib |
| Visor 3D | PyOpenGL con pygame y paneles con Dear ImGui (imgui-bundle) |
| Sensibilidad | LHS-PRCC (como en la PC3) |
| Entregables | Notebook, Markdown y, si se pide, LaTeX |

El modelo y el visor corren en la laptop el día de la presentación; las corridas largas (experimentos y LHS-PRCC) se hicieron en Google Cloud (`../GUIA_GOOGLE_CLOUD.md`).

## 6. Fases

El detalle de cada fase (objetivo, dependencias, tareas, salidas y criterio de terminado) está en `fases/`. Orden:

| Fase | Archivo | Resultado |
|---|---|---|
| 0 | `FASE_00_fuentes_y_parametros.md` | Fuentes, parámetros y estudio previo (hecha) |
| 1 | `FASE_01_ambiente_3d.md` | Volumen, límites, oxiclina por escenario, isla y plancton (hecha) |
| 2 | `FASE_02_cardumen.md` | Cardumen de Couzin, métricas y diagrama de fases (experimento 1) (hecha) |
| 3 | `FASE_03_anchoveta_ambiente_y_huida.md` | Preferencia de profundidad, huida con memoria y contagio (experimento 2) (hecha) |
| 4 | `FASE_04_aves.md` | Guanay y piquero, realce local, energía e isla (experimento 3) (hecha) |
| 5 | `FASE_05_escenarios_y_experimentos.md` | Barrido de El Niño con réplicas (experimento 4) (hecha) |
| 6 | `FASE_06_sensibilidad_lhs_prcc.md` | LHS-PRCC (hecha) |
| 7 | `FASE_07_visor_3d.md` | Visor para la demo (hecha) |
| 8 | `FASE_08_automatas_y_documentacion.md` | Autómatas y descripción ODD (hecha) |
| 9 | `FASE_09_entregables.md` | Notebook, README, presentación y ensayo |

Fecha de presentación: sábado 19/12/2026.

## 7. Pendientes

Ver `DECISIONES_PENDIENTES.md`.
