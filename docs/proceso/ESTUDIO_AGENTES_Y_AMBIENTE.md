# Estudio previo: agentes, realismo y ambiente

Fecha: 13/12/2026. Es el estudio con el que se diseñó el modelo; algunas cifras cambiaron después (por ejemplo, el fondo pasó de 250 m a 61 m, decisión A12). El modelo final está descrito en `../DESCRIPCION_MODELO.md`. Combina una revisión en línea (referencias completas en `../FUENTES.txt`) con pruebas internas en la laptop (`pruebas/`, salidas en `pruebas/salidas/`). Las cifras de las pruebas son de prototipos con parámetros de prueba: sirven para decidir el diseño, no son resultados del proyecto.

Marcadores de las tablas: ☑ ya decidido (con la decisión de `DECISIONES_PENDIENTES.md` que lo respalda), ☐ todavía abierto.

## 1. Preguntas

1. ¿Qué agentes conviene incluir, además de la anchoveta y el guanay?
2. ¿Cuánto realismo vale la pena, sabiendo que lo que se evalúa es la emergencia medida y no el detalle biológico?
3. ¿Qué ambiente y qué obstáculos necesita el modelo para que la emergencia aparezca?
4. ¿Qué cabe en la laptop?

## 2. Cuánto realismo: criterio

Se sigue el modelado orientado a patrones (Grimm et al. 2005, Science 310: 987-991): un modelo tiene el detalle justo cuando reproduce a la vez varios patrones observados a distintas escalas. Con un solo patrón queda demasiado libre; con todos los datos biológicos se vuelve inmanejable (la "zona de Medawar" del paper). Para este proyecto, los patrones que el modelo debe reproducir son:

| Patrón | Escala | Evidencia | Estado |
|---|---|---|---|
| P1. Estados del cardumen: enjambre, toro y grupo paralelo según Δro y Δra | individuo → grupo | Couzin et al. 2002, Fig. 3 | reproducido en la prueba 02 |
| P2. La huida contagiada reduce capturas y abre un hueco alrededor del depredador | grupo | Handegard et al. 2012; Couzin 2002 | experimento 2 (con la escala de la fase 4): significativo con ataque desde arriba y lateral |
| P3. Bandadas de caza sin líder por realce local, más grandes cuanto más aves hay | aves | Thiebault et al. 2014; Veit y Harrison 2017 | experimento 3 (fase 4): bandadas de 4, 16 y 48 aves de media con 10, 50 y 150 aves |
| P4. Cardúmenes someros en año normal (3-34 m) y profundos en El Niño (75-120 m de mayor abundancia; hasta 190 m) | columna de agua | Weimerskirch et al. 2012; Castillo et al. 2025 | emerge en el experimento 2 (fase 3): ~13 m en año normal, ~96 m de día y ~13 m de noche en El Niño fuerte |
| P5. La accesibilidad de la anchoveta (profundidad de la oxiclina) controla a las aves | población | Barbraud et al. 2018; Bertrand et al. 2010 | experimento 4 (fase 5): umbral entre 90 y 100 m de oxiclina; de ~34 capturas por ave a 0 |

Conclusión: el realismo se pone en lo que conecta esos patrones (profundidades en metros, alcance de buceo por especie, percepción y memoria limitadas, oxiclina por escenario) y se deja fuera todo lo demás.

| Vale la pena | No vale la pena (fuera del alcance) |
|---|---|
| Profundidades reales en metros: buceo (guanay 32 m, piquero 10 m), cardúmenes y oxiclina | Hidrodinámica, olas y ondas internas |
| Percepción limitada (pocos vecinos, volumen ciego) y memoria corta | Fisiología detallada (metabolismo, digestión) |
| Oxiclina que cambia con El Niño | Ciclo de vida, reproducción y dinámica de varios años |
| Escala horizontal comprimida, con la isla en el borde | Distancias reales de forrajeo (~20 km) |
| Cada anchoveta-agente representa una porción del cardumen | Millones de peces reales |
| Energía de las aves simple (gasto y ganancia), como supuesto para el LHS-PRCC | Balance energético calibrado |

## 3. Agentes candidatos

| | Candidato | Papel ecológico | A favor | En contra | Recomendación | Decidido |
|---|---|---|---|---|---|---|
| ☑ | Anchoveta (*Engraulis ringens*) | presa central | todo el sistema depende de ella | — | **sí** (obligatorio) | sí, agente (A1) |
| ☑ | Guanay (*Leucocarbo bougainvillii*) | ave buceadora de persecución, hasta 32 m | ave guanera más abundante; datos de buceo verificados | — | **sí** (obligatorio) | sí, agente (A1) |
| ☑ | Piquero (*Sula variegata*) | ave de picada, hasta ~10 m | da el contraste de alcance (10 m frente a 32 m): el umbral de El Niño debería llegar antes para el piquero | otra especie que programar, aunque comparte casi todo con el guanay | **sí**, recomendado | sí, agente (A1) |
| ☑ | Pelícano peruano | ave de picada | ave guanera | papel casi igual al del piquero; no agrega un patrón nuevo | no | no por ahora; queda descrito para revisión (A1) |
| ☑ | Pingüino de Humboldt | buceador | consume anchoveta | no es ave guanera; no agrega un patrón nuevo | no | no por ahora; queda descrito para revisión (A1) |
| ☑ | Lobo marino o bonito (depredador submarino) | empuja el cardumen hacia la superficie | la facilitación entre depredadores es un fenómeno conocido (Veit y Harrison 2017); los ataques sucesivos suben la captura de las aves de 0.16 a ~0.4 (Thiebault et al. 2016, alcatraz del Cabo); sin ataque desde abajo no se forma bola de cebo (prueba 03) | más trabajo; sus parámetros serían casi todos supuestos | opcional | no por ahora; queda descrito para revisión (A1). Afecta a C5 (bola de cebo) |
| ☑ | Flota pesquera de cerco | compite con las aves | sus trayectorias siguen vuelos de Lévy (Bertrand et al. 2007) y la pesca explica parte de la dinámica de las aves (Barbraud et al. 2018) | cambia la pregunta del proyecto hacia el manejo pesquero | no; posible trabajo futuro | no por ahora; queda descrito para revisión (A1) |
| ☑ | Plancton | alimento de la anchoveta | crea parches (puntos calientes de menos de 10 km; Bertrand et al. 2014) que concentran peces y aves | — | como campo del ambiente, no como agente | campo del ambiente (A3); ver la nota de abajo |

**¿Por qué el plancton no es agente?** En este modelo un agente es un individuo con estado propio, que percibe su entorno y decide con reglas (la anchoveta elige rumbo; el ave elige buscar, reclutar o bucear). El plancton no decide nada: es pasivo, lo arrastra el agua y hay miles de millones de organismos por metro cúbico. Por eso se representa como un campo de concentración en una rejilla 3D, que se consume y se recupera: un recurso del ambiente, igual que el pasto en el modelo clásico de lobos y ovejas. Convertirlo en agentes no agregaría ningún patrón emergente y costaría mucho cálculo.

Requisito del profesor: al menos dos grupos con objetivos opuestos. Se cumple con anchoveta contra aves; el depredador submarino es un aliado de las aves, no un tercer bando.

## 4. Ambiente y obstáculos

| | Elemento | Función en la emergencia | Recomendación | Decidido |
|---|---|---|---|---|
| ☑ | Superficie del mar | techo para los peces; las aves la cruzan solo al bucear. Es la pared contra la que se puede formar la bola de cebo | sí | sí (13/12/2026); en `ambiente.py` |
| ☑ | Oxiclina | barrera blanda bajo la cual la anchoveta no baja (Bertrand et al. 2010). Es el "obstáculo" que El Niño mueve y la variable del experimento 4 | sí, como eje de los escenarios | sí (D1); 50 / 85 / 120 m |
| ☑ | Fondo o plataforma | límite inferior del volumen | sí, a ≥ 200 m para que quepa El Niño 2023 | sí (D4); 250 m |
| ☑ | Isla guanera | base y punto de regreso de las aves; fija la distancia de vuelo | sí, una | sí, Isla Pescadores (D6) |
| ☑ | Bordes laterales | evitan que el cardumen se escape del volumen | reflejantes o periódicos | reflejantes (D4); volumen de 600 × 600 m |
| ☑ | Parches de plancton | atraen al cardumen a puntos concretos y generan puntos calientes | sí, simple | sí, campo del ambiente (A3) |
| ☑ | Ciclo día-noche | en El Niño la anchoveta sube de noche a los primeros 40 m, cuando las aves no cazan (Castillo et al. 2025) | opcional | sí (D3); la escala de tiempo sigue abierta (E4) |
| ☑ | Temperatura por profundidad | preferencia secundaria; refuerza el realismo de los escenarios | opcional | sí, datos reales de WOA23 e IMARPE (D2); la temperatura que tolera la anchoveta sigue abierta (A6) |
| ☑ | Barcos, rocas u otros obstáculos físicos | no aportan un patrón nuevo | no | no (13/12/2026) |

## 5. Pruebas internas

### Prueba 01: rendimiento (`p01_rendimiento.py`)

Tiempo por paso con un cardumen formado:

| N | Regla métrica (Couzin 2002) | Pares de vecinos por pez | Topológica, k = 7 | Bucle por pez |
|---|---|---|---|---|
| 100 | 5.6 ms | 78 | 2.0 ms | 164 ms |
| 250 | 34.7 ms | 181 | 3.0 ms | 878 ms |
| 500 | 96.9 ms | 284 | 5.7 ms | — |
| 1 000 | 324 ms | 473 | 10.1 ms | — |
| 2 000 | 1 087 ms | 814 | 22.0 ms | — |

La regla métrica crece con el cuadrado de N. El bucle por pez en Python puro no sirve para el núcleo numérico.

### Prueba 02: estados colectivos (`p02_estados_colectivos.py`)

N = 100, 2 000 pasos, 3 réplicas; p y m medios en el último 25 %:

| Estado esperado (Δro, Δra) | Regla métrica: p / m / grupos | Topológica k = 7: p / m / grupos |
|---|---|---|
| Enjambre (0, 10) | 0.15-0.20 / 0.17-0.27 / 1 | 0.30-0.47 / 0.26-0.56 / 28-52 |
| Toro (1.5, 14) | 0.08-0.13 / 0.89-0.90 / 1 | 1.00 / 0.04-0.07 / 5-8 |
| Paralelo dinámico (5, 10) | 0.89-0.91 / 0.03-0.04 / 1 | 1.00 / 0.05-0.09 / 3-5 |
| Muy paralelo (12, 10) | 1.00 / 0.02-0.04 / 1 | 1.00 / 0.03-0.10 / 3-5 |

La regla métrica reproduce los cuatro estados del paper, incluido el toro (m ≈ 0.9). La topológica pura con k = 7 fragmenta el cardumen y no forma toro.

### Prueba 03: depredador y huida (`p03_depredador.py`)

N = 300 (topológica k = 7), un depredador que persigue al pez más cercano, 1 500 pasos, 5 réplicas:

| Condición | Capturas (media y rango) | Hueco medio alrededor del depredador | Distancia al vecino más cercano |
|---|---|---|---|
| Huida individual | 10.8 (10-12) | 8.9-15.4 unidades | 2.05-2.52 |
| Huida contagiada (memoria de 10 pasos) | 5.2 (3-8) | 25.4-60.9 unidades | 2.20-3.09 |

El contagio con memoria corta reduce las capturas a la mitad y abre un hueco grande: evasión colectiva emergente. No apareció bola de cebo: el cardumen se expande y huye, porque el ataque viene de un solo lado y no hay techo cercano.

### Prueba 04: realce local (`p04_realce_local.py`)

Aves en el plano de la superficie, parches que aparecen y desaparecen, 1 hora simulada, 3 réplicas:

| Aves | Realce local | Fracción del tiempo comiendo | Minuto del primer hallazgo | Aves que comieron | Aves por parche ocupado |
|---|---|---|---|---|---|
| 10 | no | 0.215 | 22.1 | 0.87 | 1.3 |
| 10 | sí | 0.490 | 11.1 | 1.00 | 5.2 |
| 50 | no | 0.167 | 28.1 | 0.76 | 3.3 |
| 50 | sí | 0.520 | 8.7 | 1.00 | 15.0 |
| 150 | no | 0.137 | 26.7 | 0.70 | 6.8 |
| 150 | sí | 0.598 | 5.0 | 1.00 | 51.6 |
| 50 en El Niño fuerte | sí | 0.000 | — | 0.00 | 0.0 |

Con realce local las aves comen más del doble y forman bandadas que crecen con el número de aves; sin él, más aves comen menos (competencia). El resultado de El Niño es trivial en este prototipo: todos los parches quedaron por debajo de los 32 m por construcción. En el modelo final la profundidad de los peces debe ser dinámica (distribución, subida nocturna, empuje desde abajo) para que el umbral sea un resultado y no un dato de entrada.

### Prueba 05: número de vecinos topológicos (`p05_numero_vecinos.py`)

N = 300, 2 000 pasos, 2 réplicas:

| Estado (Δro, Δra) | k | Grupos | Fracción en el grupo mayor | p / m | ms por paso |
|---|---|---|---|---|---|
| Toro (1.5, 14) | 7 | 18-20 | 0.09-0.12 | 1.00 / 0.03-0.08 | 4 |
| Toro (1.5, 14) | 15 | 8-12 | 0.15-0.22 | 1.00 / 0.02-0.03 | 5-6 |
| Toro (1.5, 14) | 30 | 4-5 | 0.42-0.48 | 0.93-0.94 / 0.05-0.10 | 8-9 |
| Paralelo dinámico (5, 10) | 7 | 12-14 | 0.13-0.24 | 1.00 / 0.03-0.06 | 4 |
| Paralelo dinámico (5, 10) | 15 | 4-6 | 0.23-0.50 | 1.00 / 0.03 | 5 |
| Paralelo dinámico (5, 10) | 30 | 2-3 | 0.58-0.84 | 1.00 / 0.02 | 9 |

Con más vecinos el cardumen se fragmenta menos, pero ni con 30 la regla topológica pura mantiene un solo cardumen ni forma el toro: la atracción de largo alcance de Couzin se pierde si cada pez solo mira a sus vecinos más cercanos.

## 6. Conclusiones y recomendaciones

1. ☑ **Agentes:** anchoveta, guanay y piquero (A1). Los demás candidatos quedan descritos en la sección 3; el depredador submarino sería lo único que permitiría ver la bola de cebo.
2. ☑ **Regla del cardumen (C1):** usar la regla métrica de Couzin, que es la que reproduce los estados del paper, con 200-300 anchovetas-agente (35-45 ms por paso). Si hace falta más velocidad, una regla híbrida (orientación con los k más cercanos y atracción hacia el centro de los visibles dentro de ra) o numba (T1).
3. ☑ **Profundidad dinámica (fase 3; depende de A6):** la anchoveta no debe tener una profundidad fija por escenario, sino una preferencia sobre la oxiclina más las fuerzas sociales y de huida. Así el umbral de El Niño puede emerger o no, y eso se mide.
4. ☐ **Realce local (fase 4):** ya muestra un efecto grande en el prototipo; en el modelo final se debe medir con el cardumen 3D real.
5. ☑ **Ambiente:** superficie, oxiclina, fondo a 250 m, isla, parches de plancton, ciclo día-noche y temperatura. Sin obstáculos físicos adicionales (D1, D2, D3, D4, D6, A3; hecho en la fase 1).
6. ☑ **Escala:** vertical real en metros y horizontal comprimida (D4).
