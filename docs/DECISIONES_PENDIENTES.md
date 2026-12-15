# Decisiones pendientes y avance

Cada decisión lleva un código, la fase a la que bloquea, las opciones y una recomendación basada en `ESTUDIO_AGENTES_Y_AMBIENTE.md`. La casilla ☑ indica que ya se decidió o que la fase ya se terminó; ☐ indica que sigue abierta. Al decidir, se anota la respuesta y la fecha en la columna "Decidido".

## Avance de las fases

- [x] Fase 0: fuentes, parámetros y estudio previo (12-13/12/2026)
- [x] Fase 1: ambiente 3D (13/12/2026)
- [x] Fase 2: cardumen (13/12/2026)
- [x] Fase 3: anchoveta frente al ambiente y al peligro (13/12/2026)
- [x] Fase 4: aves (14/12/2026)
- [x] Fase 5: escenarios de El Niño y experimentos (14/12/2026)
- [x] Fase 6: sensibilidad LHS-PRCC (14/12/2026)
- [ ] Fase 7: visor 3D
- [ ] Fase 8: autómatas y descripción del modelo
- [ ] Fase 9: entregables y ensayo

## Generales del proyecto

| | Código | Decisión | Opciones | Recomendación | Bloquea | Decidido |
|---|---|---|---|---|---|---|
| ☑ | G1 | Dónde se sube a GitHub | (a) dentro del repo `BioComp` del curso; (b) un repo propio para el proyecto | (b) repo propio: Bianca puede colaborar sin acceso al resto del curso y el repo queda limpio, solo con el proyecto | antes del primer `push` | (b) repo propio, 13/12/2026 |
| ☐ | G2 | ¿El profesor pide artículo escrito además de la exposición? | sí / no | se espera la respuesta del delegado | fase 9 | se define al final; pregunta enviada al delegado (13/12/2026) |
| ☑ | G3 | Nombre del repo | `guanayes-anchoveta-nino-3d`, `anchoveta-vs-guanayes-abm`, `enjambre-humboldt-3d` y otros | — | antes del primer `push` | `anchoveta-vs-guanayes-abm` (https://github.com/dodo404d/anchoveta-vs-guanayes-abm), 13/12/2026 |
| ☐ | G4 | Paleta y flujo de la presentación en Canva | por elegir (cada tarea lleva paleta distinta) | — | fase 9 | se escoge al final (13/12/2026) |
| ☑ | — | Carpeta `NO-GITHUB/` (fuera de git) para el material de trabajo local que se comparte a mano | — | — | — | 13/12/2026 |
| ☑ | — | Equipo de 2: Hector Espinoza Benavente y Bianca Grazia Merchan Torres; las fases se reparten más adelante | — | — | — | 13/12/2026 |

## Por fase

### Fase 1: ambiente 3D

| | Código | Decisión | Opciones | Recomendación | Decidido |
|---|---|---|---|---|---|
| ☑ | D1 | Qué fija la profundidad de la anchoveta | (a) la oxiclina, con la temperatura como preferencia secundaria; (b) solo la temperatura | (a): es lo que muestran Bertrand 2010, Castillo 2025 y Barbraud 2018 | (a), 13/12/2026 |
| ☑ | D2 | Perfiles de temperatura | (a) descargar datos reales (World Ocean Atlas 2023 de NOAA para el año normal; datos de IMARPE para El Niño); (b) no usar temperatura | (a) | (a), descarga aprobada, 13/12/2026 |
| ☑ | D3 | Ciclo día-noche | sí / no | sí: en El Niño la anchoveta sube de noche, cuando las aves no cazan (Castillo 2025) | sí, 13/12/2026 |
| ☑ | D4 | Escala y bordes | vertical real (0 a ≥ 200 m de agua) y horizontal comprimida; bordes reflejantes o periódicos | vertical real, horizontal comprimida, bordes reflejantes | como se recomienda, 13/12/2026 |
| ☑ | D6 | Isla de referencia | Isla Pescadores (Weimerskirch 2012) o Guañape Norte (Movebank) | Isla Pescadores | Isla Pescadores, 13/12/2026 |
| ☑ | A3 | Plancton | (a) campo de parches simple que la anchoveta consume; (b) sin plancton | (a): crea puntos calientes donde se juntan peces y aves (Bertrand 2014) | (a), 13/12/2026 |

### Fase 2: cardumen

| | Código | Decisión | Opciones | Recomendación | Decidido |
|---|---|---|---|---|---|
| ☑ | C1 | Regla de vecinos | (a) métrica de Couzin (reproduce los 4 estados; lenta con N grande); (b) topológica pura (rápida, pero fragmenta y no forma toro, pruebas 02 y 05); (c) híbrida | (a) con 200-300 anchovetas-agente; (c) solo si falta velocidad | (a) métrica de Couzin, según la recomendación de este documento, 13/12/2026 |
| ☑ | C2 | Número de anchovetas-agente | 100-300 (regla métrica) o hasta ~1 500 (topológica) | 300 en experimentos y en el visor | 300 en el modelo y 100 en el diagrama de fases (como la Fig. 3), 13/12/2026; supuesto de trabajo, revisable |
| ☑ | C3 | Longitud corporal que fija la unidad de Couzin | buscar fuente (FishBase) o dejarla como supuesto | buscar fuente al empezar la fase 2 | Revisada el 14/12/2026: cada agente es un superindividuo (Scheffer et al. 1995) de 1000 anchovetas [supuesto] y 1 unidad = 1 m [supuesto]. Con 14 cm el cardumen medía 2-3 m y las aves lo agotaban en minutos |

### Fase 3: anchoveta frente al ambiente y al peligro

| | Código | Decisión | Opciones | Recomendación | Decidido |
|---|---|---|---|---|---|
| ☑ | C4 | Contagio de la huida | copiar la última amenaza de una vecina alarmada, con memoria de pocos pasos (prueba 03) / otra regla | la de la prueba 03: es simple y redujo las capturas a la mitad | regla de la prueba 03 (k = 7 vecinas, memoria de 10 pasos, copia en el mismo paso y orden aleatorio), 13/12/2026 |
| ☑ | A6 | Temperatura máxima que tolera la anchoveta (lo que la empuja hacia abajo en El Niño) | (a) parámetro [supuesto] con rango amplio en el LHS-PRCC; (b) buscar el valor en Castillo et al. 2022 (zona óptima y de estrés) antes de fijarlo | (b) y, si no se consigue, (a). Es clave: en el ambiente el plancton sigue arriba en El Niño, así que lo único que baja a la anchoveta es el agua cálida | Castillo et al. 2022 no da umbral (solo rangos de TSM con cardúmenes: 14.5-24.0 °C en la zona óptima). Valor base 20 °C [supuesto], rango 17-24 °C para el LHS-PRCC, 13/12/2026 |
| ☑ | A5 | Menos plancton en El Niño | (a) factor de productividad menor en El Niño, como [supuesto] para el LHS; (b) igual plancton en todos los escenarios | (b) hasta tener una fuente; El Niño hunde la termoclina y reduce la producción primaria frente al Perú según un estudio de 2016 en Ocean Science (por verificar) | (b) igual plancton en todos los escenarios, 13/12/2026 |
| ☑ | C5 | Bola de cebo | (a) buscarla con ataques desde abajo (requiere el depredador submarino, A1); (b) no prometerla y mostrar expansión y hueco | (b) si no se incluye el depredador submarino | (b) no se promete; se miden expansión, hueco y fragmentación, 13/12/2026 |

### Fase 4: aves

| | Código | Decisión | Opciones | Recomendación | Decidido |
|---|---|---|---|---|---|
| ☑ | A1 | Especies y agentes extra | guanay (obligatorio); piquero; depredador submarino (lobo marino o bonito) | guanay y piquero; el depredador submarino solo si sobra tiempo tras la fase 5 | anchoveta, guanay y piquero, 13/12/2026. Los demás candidatos quedan descritos en `ESTUDIO_AGENTES_Y_AMBIENTE.md` (sección 3) por si se revisan más adelante |
| ☑ | A2 | Modelo de energía de las aves | gasto por vuelo y buceo, ganancia por presa, muerte en cero; todos supuestos | sí, simple, y todo al LHS-PRCC | sí, simple: gasto por vuelo, buceo y reposo, ganancia por presa, muerte en cero; todo [supuesto] → LHS-PRCC, 14/12/2026 |
| ☑ | A4 | Memoria de las aves | recordar la última zona con peces durante pocos minutos / sin memoria | recordar la última zona: es la "memoria limitada" que pide el profesor | recuerdan la última zona con peces durante 300 s [supuesto] → LHS-PRCC, 14/12/2026 |
| ☑ | A7 | Número de cardúmenes en el volumen | uno de 300 agentes; varios más pequeños | varios, para que las aves tengan entre qué elegir (la prueba 04 usaba 4 parches) | 3 cardúmenes de 100 agentes, 14/12/2026 (consultado: no estaba en las fases). Los agentes de cardúmenes distintos no se ven entre sí [supuesto] |

### Fase 5: escenarios y experimentos

| | Código | Decisión | Opciones | Recomendación | Decidido |
|---|---|---|---|---|---|
| ☑ | E4 | Escala de tiempo | El cardumen usa pasos de 0.1 s (Couzin 2002): una hora simulada son 36 000 pasos (~27 min con 300 peces). Opciones: (a) corridas cortas (10-30 min simulados) solo de día; (b) paso mayor (0.5 s) con velocidades escaladas; (c) ciclo día-noche comprimido con `factor_tiempo` | medir en la fase 2 y decidir antes de la fase 5; probablemente (a) + (c) para mostrar la subida nocturna | (a): corridas de 30 min solo de día; la subida nocturna ya se mostró en el experimento 2. Con 60 aves cada corrida tarda ~1-2 min en 2 núcleos, 14/12/2026 Tiempo en la laptop de la presentación (i5-13420H), medido el 15/12/2026: ~12 ms por paso con 60 aves y 3 cardúmenes de 100 (una corrida de 30 min simulados tarda ~3.5 min; en el entorno de 2 núcleos de la nube eran ~5 ms). |
| ☑ | E1 | Réplicas y duración | por ejemplo, 30 réplicas como Couzin 2002 y 1-2 horas simuladas | 30 réplicas; ajustar la duración tras medir el tiempo real de una corrida | 20 réplicas y 30 min simulados por nivel, 14/12/2026 |
| ☑ | E5 | Qué varía el barrido de El Niño | solo la oxiclina; oxiclina y temperatura juntas | juntas: en el modelo la anchoveta baja por el agua cálida y la oxiclina es solo el piso | intensidad de 0 a 1: oxiclina de 50 a 120 m y temperatura interpolada entre normal y fuerte (moderado = 0.5), 14/12/2026 |

### Fase 6: LHS-PRCC

| | Código | Decisión | Opciones | Recomendación | Decidido |
|---|---|---|---|---|---|
| ☑ | E2 | Parámetros, rangos y salidas | todos los [supuesto] de `AVANCE.md`; rango ±50 %; distribución uniforme o triangular | como en la PC3 (triangular ±50 %), salidas: capturas por ave, aves vivas y polarización | triangular ±50 % (temperatura máxima 17-24 °C), 26 parámetros con uno ficticio de control, 100 muestras LHS en El Niño moderado, 30 min. Salidas: capturas por ave, energía media (en vez de aves vivas: nadie muere en 30 min) y polarización, 14/12/2026 |

### Fase 7: visor 3D

| | Código | Decisión | Opciones | Recomendación | Decidido |
|---|---|---|---|---|---|
| ☑ | V1 | Nivel gráfico | puntos y flechas / modelos low-poly | puntos y flechas: lo que se evalúa es la emergencia, no lo gráfico | puntos y flechas (15/12/2026) |

### Fase 8: documentación

| | Código | Decisión | Opciones | Recomendación | Decidido |
|---|---|---|---|---|---|
| ☑ | E3 | Formato de la descripción del modelo | protocolo ODD (Grimm et al. 2020) / descripción libre | ODD | ODD (15/12/2026) |

### Tecnología

| | Código | Decisión | Opciones | Recomendación | Decidido |
|---|---|---|---|---|---|
| ☑ | T1 | Instalar numba | sí / no | no por ahora; solo si la fase 5 resulta lenta | no: las corridas largas van a Google Cloud (15/12/2026) |
