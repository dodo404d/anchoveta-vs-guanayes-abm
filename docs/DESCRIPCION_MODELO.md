# Descripción del modelo (protocolo ODD)

Descripción del modelo de anchoveta, guanay y piquero durante El Niño con el protocolo ODD (Overview, Design concepts, Details) en su versión de Grimm et al. (2020), decisión E3. Los autómatas de los agentes están en `AUTOMATAS.md` y la tabla completa de parámetros con su origen en `PARAMETROS.md`. El código está en `codigo/modelo/`.

## 1. Propósito y patrones

### Propósito

Explicar cómo El Niño, al calentar la superficie y hundir la oxiclina, cambia el encuentro entre la anchoveta (*Engraulis ringens*) y dos aves guaneras que la cazan de forma distinta: el guanay (*Leucocarbo bougainvillii*), que bucea en persecución hasta 32 m, y el piquero (*Sula variegata*), que se lanza en picada y llega hasta 10 m (Weimerskirch et al. 2012). La pregunta es cuánto puede hundirse la anchoveta antes de que cada ave deje de alcanzarla, y qué comportamientos colectivos (cardumen, huida contagiada, bandadas, aprendizaje entre viajes) salen de reglas simples con percepción y memoria limitadas.

### Patrones que el modelo debe reproducir

| Patrón observado | Fuente | Cómo se revisa en el modelo |
|---|---|---|
| La anchoveta se mantiene sobre la oxiclina y baja con ella cuando se hunde. | Bertrand et al. 2010; Castillo et al. 2025 | Profundidad media del cardumen por escenario (experimento 2). |
| En El Niño la anchoveta sube de noche a los primeros 40 m. | Castillo et al. 2025 | Profundidad de noche (experimento 2). |
| El guanay bucea más hondo que el piquero (32 m contra 10 m como máximo). | Weimerskirch et al. 2012 | Capturas por especie según la intensidad de El Niño (experimento 4). |
| Las aves se reúnen en bandadas sobre los cardúmenes (realce local). | Thiebault et al. 2014 | Tamaño de las bandadas (experimento 3). |
| El guanay sale de la colonia con el rumbo de la balsa; el piquero usa su propia memoria. | Weimerskirch et al. 2010 | Registro de viajes y guía de cada salida (visor y `Aves.viajes`). |
| En El Niño la anchoveta se repliega hacia la costa. | IMARPE, crucero 9711 | Salida de la caja tras un día de luz sin agua apta (visor, botón "Migración a la costa"). |

## 2. Entidades, variables de estado y escalas

### Entidades

| Entidad | Número | Variables de estado |
|---|---|---|
| Anchoveta-agente (superindividuo de 1000 anchovetas; Scheffer et al. 1995) | 3 cardúmenes de 100 agentes | Posición y rumbo 3D, estado (Nadar, Comer, Profundizar, Huir, Emigrar), anchovetas que quedan, pasos de alarma y amenaza recordada, segundos de luz sin refugio, si decidió emigrar, plancton comido en el paso. Cada cardumen guarda además la lista de superindividuos que salieron de la caja. |
| Ave-agente | 60 (40 guanayes y 20 piqueros) | Especie, posición 3D, rumbo, estado (Buscar, Reclutar, Zambullirse, Volver, Descansar, Muerta), energía, buche, capturas, tiempo bajo el agua, descanso restante, zona recordada y segundos de recuerdo, sitio del último viaje con peces (piquero), registro de viajes. |
| Colonia (isla) | 1 | Posición (borde x = 0, y = 300 m), radio de llegada de 40 m y la balsa: rumbos de los guanayes que volvieron con peces en los últimos 30 min. |
| Ambiente | 1 | Reloj del día, intensidad de El Niño, perfil de temperatura, profundidad de la oxiclina, fondo marino y campo 3D de plancton. |

El plancton no es un agente: es un campo del ambiente en una rejilla 3D (decisión A1).

### Escalas

| Escala | Valor | Origen |
|---|---|---|
| Área horizontal | 600 m × 600 m | supuesto: el forrajeo real llega a ~20 km de la colonia (Weimerskirch et al. 2012) y se comprime a cientos de metros. |
| Profundidad | 61 m (fondo real) | derivado: mediana de ETOPO 2022 dentro de 20 km de Isla Pescadores. |
| Aire | 60 m sobre el agua; las aves vuelan a 10 m | supuesto |
| Paso de tiempo | 0.1 s | Couzin et al. 2002 |
| Duración de una corrida | 30 min de día (18 000 pasos) en los experimentos; el visor corre sin límite y puede saltar horas | supuesto (decisión E4) |
| Escala del cardumen | 1 unidad de Couzin = 1 m; el cardumen de 100 agentes mide 10-20 m | supuesto (decisión C3), en el LHS-PRCC |

## 3. Procesos y orden de ejecución

En cada paso de 0.1 s (`Simulacion.paso`):

1. Se leen las posiciones de las aves que están bajo el agua: son las únicas amenazas que perciben las anchovetas.
2. Cada cardumen, con todas sus anchovetas a la vez:
   1. percibe las amenazas a menos de 4 m;
   2. contagia la alarma entre vecinas, revisando a las anchovetas en orden aleatorio;
   3. decide el estado de cada anchoveta por prioridad (Huir, Emigrar, Profundizar, Comer, Nadar);
   4. actualiza el contador de luz sin refugio;
   5. calcula el rumbo deseado (reglas de Couzin más la acción del estado y el empuje de la oxiclina), gira y avanza;
   6. rebota en los límites; las que emigran y cruzan la costa salen de la caja;
   7. las que están en Comer consumen plancton;
   8. la alarma baja un paso.
3. Las aves se mueven una por una en orden aleatorio: gastan energía, aplican su autómata, vuelan o bucean y anotan sus capturas.
4. Se aplican las capturas: cada una resta una anchoveta a su superindividuo, que sale del modelo si llega a 0.
5. Regreso: si en la columna hay agua apta, entra un cardumen de los que salieron (uno cada 5 min).
6. El ambiente avanza el reloj y el plancton se recupera hacia su capacidad.

Las anchovetas de un cardumen se actualizan de forma sincrónica (todas con el estado del paso anterior), salvo el contagio, que es secuencial en orden aleatorio como en Segovia-Juárez et al. (2004). Las aves se actualizan de forma asincrónica.

## 4. Conceptos de diseño

| Concepto | En este modelo |
|---|---|
| Principios básicos | Modelo de zonas de Couzin et al. (2002) para el cardumen; la oxiclina como límite inferior del hábitat (Bertrand et al. 2010); depredadores que buscan con percepción local, realce local y memoria (Weimerskirch et al. 2010 y 2012). |
| Emergencia | La forma y la polarización del cardumen, la huida colectiva (la alarma se propaga más rápido que el depredador), la profundidad del cardumen (balance entre la regla térmica, la oxiclina y el fondo), las bandadas de aves sobre los cardúmenes, la diferencia de capturas entre especies y el umbral de El Niño en que la alimentación colapsa. Nada de esto está programado como regla. |
| Adaptación | La anchoveta cambia de estado según su entorno (calor, plancton, amenaza) y decide emigrar tras 12 h de luz sin refugio. Las aves eligen entre buscar, seguir a otras, bucear y volver según lo que ven, su buche y la hora. |
| Objetivos | No hay una función objetivo explícita: las reglas son heurísticas (evitar el agua caliente, comer, huir, llenar el buche). |
| Aprendizaje | Entre viajes (decisión A10): el guanay que vuelve con peces deja su rumbo en la balsa y los que salen lo siguen; el piquero vuelve al sitio de su último viaje con peces y lo olvida tras un viaje sin peces ("gana-se-queda, pierde-cambia"). En El Niño fuerte no hay viajes con peces y por eso no hay aprendizaje (A11). |
| Predicción | Ninguna. La anticipación térmica (la anchoveta evita el agua desde 19 °C, 1 °C antes de su máximo) es una reacción al gradiente, no una predicción. |
| Percepción | Anchoveta: vecinas dentro de su zona de atracción y de su campo de 270°, amenazas a menos de 4 m, 7 vecinas más cercanas para el contagio, temperatura y plancton de su lugar. Ave: anchovetas a menos de 40 m en el plano y a su alcance de buceo, aves zambulléndose a menos de 150 m, la isla y la hora. Ningún agente ve todo el volumen. |
| Memoria | Limitada: la anchoveta recuerda la amenaza 1 s (10 pasos) y cuenta las horas de luz sin refugio; el ave recuerda la última zona con peces 300 s; la balsa guarda los rumbos 30 min; el piquero, el sitio de su último viaje con peces. |
| Interacción | Directa entre anchovetas (reglas de Couzin y contagio), indirecta entre aves (realce local y balsa), depredación ave-anchoveta y consumo de plancton por la anchoveta. |
| Estocasticidad | Ruido del rumbo de la anchoveta (0.05 rad), posiciones y rumbos iniciales, centros de los cardúmenes y de los parches de plancton, orden de actualización de las aves y del contagio, caminata aleatoria de búsqueda de las aves y desvío del rumbo de la balsa. Cada corrida usa una semilla. |
| Colectivos | Cardúmenes (3, definidos al inicio; los grupos se separan y se vuelven a unir dentro de cada cardumen, decisión A7) y bandadas de aves (emergentes; se miden como grupos de aves zambulléndose a menos de 20 m entre sí). |
| Observación | Capturas por ave de cada especie, tamaño de las bandadas, polarización de los cardúmenes, profundidad media de las anchovetas, anchovetas dentro y fuera de la caja, estados de los agentes y registro de viajes (`Simulacion` y `codigo/experimentos/corridas.py`). |

## 5. Inicialización

- Ambiente: escenario (normal, El Niño moderado o fuerte) o intensidad de 0 a 1; 4 parches de plancton con centros al azar (lejos de la isla) y el plancton a su capacidad. El reloj empieza a las 7:00.
- Cardúmenes: 3 centros al azar en x de 150 a 550 m y en y de 50 a 550 m, a 7 m de profundidad (mediana del año normal, Weimerskirch et al. 2012). En el visor aparecen donde los dejarían sus reglas (`profundidad_habitable`). Cada cardumen nace en una esfera de 6 m de radio para 100 agentes, con rumbos al azar; cada agente lleva 1000 anchovetas.
- Aves: todas en la isla a 10 m de altura, en Buscar, con energía 1 y rumbo al azar mar adentro; las dos terceras partes son guanayes. La balsa está vacía y los piqueros no tienen sitio guardado.

## 6. Datos de entrada

| Dato | Uso | Fuente |
|---|---|---|
| Perfil de temperatura del año normal | Temperatura por profundidad | Botella IMARPE frente a Callao, 23/07/1996 (PANGAEA, doi 10.1594/PANGAEA.327954) |
| Perfil de temperatura de El Niño fuerte | Temperatura por profundidad | Botella IMARPE frente a Callao, 20/06/1997 (doi 10.1594/PANGAEA.388839) |
| Climatología | Control de la temperatura y la oxiclina del año normal | World Ocean Atlas 2023, celda 12.5° S, 77.5° O |
| Oxiclina | 50 m (normal), 85 m (moderado), 120 m (fuerte) | Bertrand et al. 2010; Castillo et al. 2025; el moderado es el punto medio |
| Fondo marino | 61 m | ETOPO 2022 alrededor de Isla Pescadores |

Los perfiles procesados están en `datos/procesados/perfiles_escenarios.csv` (`codigo/datos/procesar_perfiles.py`). Una intensidad I entre 0 y 1 interpola la oxiclina (50 + 70·I m) y la temperatura ((1 − I)·normal + I·fuerte); el escenario moderado es I = 0.5. No hay series de tiempo externas: el ambiente cambia solo con el reloj del día y, en el visor, con la intensidad que elige el usuario.

## 7. Submodelos

### 7.1 Movimiento del cardumen (Couzin et al. 2002)

Cada anchoveta mira a sus vecinas en tres zonas: repulsión (1 m), orientación y atracción (anchos de 5 y 10 m). Si hay vecinas en la zona de repulsión se aleja de ellas; si no, promedia la dirección de las vecinas en orientación y el rumbo hacia las de atracción. No ve detrás de sí (campo de 270°). Gira como máximo 40°/s, suma un ruido de 0.05 rad y avanza a 3 m/s (`direccion_deseada`, `nuevo_rumbo`). El rumbo no se inclina más de 30° respecto a la horizontal (`limitar_inclinacion`, supuesto del 17/12/2026): los peces nadan casi en horizontal, y sin este límite el cardumen subía y bajaba unos 20 m cada ~45 s entre la superficie y la oxiclina. El experimento 1, en espacio abierto, no lo usa.

### 7.2 Estados de la anchoveta

Prioridad Huir, Emigrar, Profundizar, Comer y Nadar, con la acción de cada estado (ver `AUTOMATAS.md`). Profundizar mezcla el rumbo con "hacia abajo" con un peso que crece de 0 a 1 entre 19 °C y 21 °C (anticipación de 1 °C y margen de 1 °C sobre el máximo de 20 °C, decisiones A6 y A9). De noche no evita el agua caliente (decisión D3).

### 7.3 Oxiclina y fondo

En los últimos 10 m sobre la oxiclina el rumbo se mezcla con "hacia arriba", con un peso que llega a 1 en la oxiclina; además las anchovetas rebotan en ella, en la superficie, en el fondo y en las paredes. El piso del hábitat es la oxiclina o, si está más honda que el fondo (El Niño), el fondo; en ese caso la caja no tiene agua sin oxígeno (decisión A12).

### 7.4 Huida y contagio

Una anchoveta con un ave bajo el agua a menos de 4 m la recuerda durante 10 pasos y huye de ella a 1.5 veces su velocidad y con el doble de giro. Una anchoveta tranquila que tiene entre sus 7 vecinas más cercanas (dentro de su zona de atracción) a una con más de 1 paso de alarma copia esa alarma con un paso menos (decisión C4).

### 7.5 Salida y regreso (decisión A13)

De día, la anchoveta que está en agua de más de 20 °C pegada al piso suma el tiempo a su contador; en agua de 20 °C o menos el contador vuelve a 0. A las 12 h de luz decide emigrar: nada hacia la costa (80 % del rumbo) y sale de la caja al cruzar x = 0. Cuando vuelve a haber una capa de al menos 10 m de agua apta sobre el piso, los cardúmenes que salieron entran por la costa uno cada 5 min, con las anchovetas que tenían.

### 7.6 Plancton

Rejilla de celdas de 20 m × 20 m × 5 m. La capacidad de cada celda es la suma de 4 parches gaussianos de 60 m de radio sobre un fondo de 0.05, multiplicada por exp(z/20 m) (más plancton arriba) y nula bajo la oxiclina. Cada anchoveta en Comer consume 1·10⁻⁴ por paso de su celda; el campo se recupera con dP/dt = r (K − P), r = 1/600 s⁻¹. En Nadar las anchovetas siguen el gradiente del plancton (peso 0.2).

### 7.7 Búsqueda, buceo y captura de las aves

Ver el autómata de las aves en `AUTOMATAS.md`. Las aves vuelan a 10 m de altura y 10 m/s. Ven anchovetas a menos de 40 m en el plano si están a su alcance de buceo, empiezan a zambullirse a menos de 5 m y bajan hacia la anchoveta más cercana a su velocidad de buceo sin pasar su buceo máximo. A menos de 1 m capturan una anchoveta y suben. Sin peces a la vista siguen a otra ave que se zambulle a menos de 150 m o vuelven a su zona recordada; si no, hacen una caminata aleatoria correlacionada.

### 7.8 Energía de las aves (decisión A2)

Energía en unidades arbitrarias que empieza en 1. Gasto por segundo: vuelo 1/(4 h), buceo el triple y reposo 1/(24 h). Cada anchoveta da 0.02. Con el buche lleno (20 anchovetas) o al anochecer vuelven a la isla y descansan 600 s. Con energía 0 mueren. La energía es un indicador del estado del ave, no un modelo fisiológico (decisión A8).

### 7.9 Aprendizaje entre viajes (decisión A10)

Al llegar a la isla con peces, el guanay deja en la balsa el rumbo de la zona donde comió; los guanayes que salen toman un rumbo de la balsa de los últimos 30 min con un desvío de hasta 20° y vuelan en esa dirección. El piquero guarda el sitio de su último viaje con peces, vuelve a él al salir y lo borra tras un viaje sin peces (Weimerskirch et al. 2010; las cifras de duración y desvío son supuestos).

## 8. Análisis de sensibilidad

Los 31 parámetros supuestos que más pueden cambiar el resultado, más uno ficticio de control, entran a un LHS-PRCC (Marino et al. 2008) con distribuciones triangulares (decisión E2): ±50 % del valor base, salvo la temperatura máxima (17-24 °C), la anticipación (0-2 °C), la inclinación máxima (10-45°) y el fondo (30-100 m). Los rangos están en `PARAMETROS.md` y el método en `codigo/sensibilidad/lhs_prcc.py`; los resultados de la tercera ronda están en `AVANCE.md`.

## Referencias

- Bertrand, A., Ballón, M. y Chaigneau, A. (2010). Acoustic observation of living organisms reveals the upper limit of the oxygen minimum zone. PLoS ONE 5(4): e10330.
- Castillo, P. R. et al. (2025). Behaviour and size distribution of anchoveta (Engraulis ringens) under El Niño 2023 in the Northern Humboldt Current System. Scientia Marina 89(1): e097.
- Couzin, I. D., Krause, J., James, R., Ruxton, G. D. y Franks, N. R. (2002). Collective memory and spatial sorting in animal groups. Journal of Theoretical Biology 218: 1-11.
- Grimm, V. et al. (2020). The ODD protocol for describing agent-based and other simulation models: a second update to improve clarity, replication, and structural realism. JASSS 23(2): 7.
- Marino, S., Hogue, I. B., Ray, C. J. y Kirschner, D. E. (2008). A methodology for performing global uncertainty and sensitivity analysis in systems biology. Journal of Theoretical Biology 254(1): 178-196.
- NOAA NCEI (2022). ETOPO 2022 15 Arc-Second Global Relief Model. doi 10.25921/fd45-gt74.
- Reagan, J. R. et al. (2024). World Ocean Atlas 2023. NOAA NCEI.
- Scheffer, M., Baveco, J. M., DeAngelis, D. L., Rose, K. A. y van Nes, E. H. (1995). Super-individuals a simple solution for modelling large populations on an individual basis. Ecological Modelling 80(2): 161-170.
- Segovia-Juárez, J. L., Ganguli, S. y Kirschner, D. (2004). Identifying control mechanisms of granuloma formation during M. tuberculosis infection using an agent-based model. Journal of Theoretical Biology.
- Thiebault, A. et al. (2014). From colonial to group foraging: the role of social cues in foraging decisions of Cape gannets. Behavioral Ecology 25(6): 1302-1310.
- Weimerskirch, H., Bertrand, S., Silva, J., Marques, J. C. y Goya, E. (2010). Use of social information in seabirds: compass rafts indicate the heading of food patches. PLoS ONE 5(3): e9928.
- Weimerskirch, H., Bertrand, S., Silva, J., Bost, C. y Peraltilla, S. (2012). Foraging in Guanay cormorant and Peruvian booby, the major guano-producing seabirds in the Humboldt Current System. Marine Ecology Progress Series 458: 231-245.
- IMARPE, Morón, O. y colaboradores. Botellas Niskin frente a Callao (proyecto CENSOR), en PANGAEA.
