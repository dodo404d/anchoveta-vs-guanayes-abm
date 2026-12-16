# Autómatas de los agentes

Cada agente del modelo es un autómata finito con salida: en cada paso (0.1 s) lee lo que percibe y lo que recuerda, pasa a un estado y ese estado fija lo que hace (máquina de Moore). Hay tres diagramas, uno por especie:

- `figuras/automatas/anchoveta.png`
- `figuras/automatas/guanay.png`
- `figuras/automatas/piquero.png`

El guanay y el piquero tienen los mismos estados porque en el código son el mismo tipo de agente (la clase `Aves`, con un atributo de especie): los dos buscan, siguen a otras aves, se zambullen, vuelven y descansan. Lo que cambia entre ellos son tres cosas, y por eso se dibujan por separado: hasta dónde alcanzan a bucear (32 m contra 10 m), cuánto aguantan bajo el agua (40 s contra 10 s) y cómo eligen adónde ir al salir de la isla (la balsa de la colonia contra su propia memoria).

Los diagramas salen del código actual (`codigo/modelo/anchoveta.py`, `aves.py` y `simulacion.py`). Para regenerarlos y comprobarlos:

```
python codigo/automatas/dibujar_automatas.py
python codigo/automatas/verificar_automatas.py
```

## Notación

Se sigue el estilo del diagrama de estados del macrófago de Segovia-Juárez et al. (2004, Fig. 4), el modelo de agentes del profesor para la formación de granulomas: pocos estados y, en cada flecha, el nombre corto del proceso que la dispara.

| Símbolo | Significado |
|---|---|
| Círculo | Estado del agente. |
| Doble círculo | Estado final: el agente sale del modelo. |
| Flecha con rótulo | Transición, con el proceso que la dispara. |
| Flecha "inicio" | Estado inicial. |
| Recuadro punteado | Otro agente o el ambiente, unido con línea punteada a donde interviene. |

Si ninguna flecha se cumple, el agente sigue en su estado. Las condiciones exactas de cada rótulo, con su cálculo en el código, están en las tablas de cada sección.

## 1. Anchoveta-agente

Cada anchoveta-agente es un superindividuo de 1000 anchovetas que se mueven juntas (decisión C3). El modelo tiene 3 cardúmenes de 100 agentes.

![Autómata de la anchoveta](../figuras/automatas/anchoveta.png)

| Rótulo en el diagrama | Condición en el código |
|---|---|
| Plancton / Sin plancton | Plancton de su celda ≥ 0.2 o < 0.2 (entrada p). |
| Agua cálida / Agua fría | De día, agua de más de 19 °C o no (entrada c). |
| Ataque | Un ave bajo el agua a menos de 4 m, o una de sus 7 vecinas más cercanas en alarma (entrada a). |
| Olvida (1 s) | Pasaron 10 pasos sin ver la amenaza; en el mismo paso puede quedar en Comer o Profundizar según el plancton y el agua. |
| 12 h sin agua fría | Su contador de luz en agua de más de 20 °C pegada al piso llega a 12 h (entrada e). |
| Cruza la costa | Emigrando, cruza el borde x = 0 (entrada b). |
| Vuelve el agua fría | Hay una capa de al menos 10 m de agua apta y es el turno de su cardumen (entrada r). |
| 1000 capturas | Las aves se llevaron las 1000 anchovetas del superindividuo (n = 0); puede ocurrir desde cualquier estado dentro de la caja, aunque casi siempre ocurre huyendo. |

El diagrama muestra los caminos principales. Como el estado se elige de nuevo en cada paso por prioridad (tabla de la función de transición), también son posibles, aunque raros, Profundizar → Comer directo y el ataque durante Emigrar.

### Definición

M = (Q, Σ, δ, q0, F) con salida λ: Q → acciones.

- Q = {Nadar, Comer, Profundizar, Huir, Emigrar, Fuera de la caja, Capturada}.
- Σ: combinaciones de las entradas a, e, c, p, b, r y n = 0 (tabla siguiente).
- q0 = Nadar.
- F = {Capturada}.

| Entrada | Significado | Cómo se calcula (código) |
|---|---|---|
| a | Recuerda una amenaza. | `alerta > 0`. Se pone en 10 pasos si un ave bajo el agua está a menos de 4 m (`percibir_amenazas`) o si una de sus 7 vecinas más cercanas está en alarma; en ese caso copia la alarma con un paso menos (`contagiar`). Baja 1 por paso. |
| e | Ya decidió emigrar. | `emigrando`. Se activa cuando el contador `sin_refugio` llega a 12 h de luz (`contar_sin_refugio`) y no se borra. |
| c | Agua caliente de día. | De día y temperatura del lugar mayor que 19 °C (`temperatura_maxima` 20 °C menos `anticipacion_temperatura` 1 °C). |
| p | Hay plancton. | Plancton de su celda ≥ 0.2 (`umbral_comer`). |
| b | Cruzó el borde de la costa. | Emigrando y con x < 0 (`_respetar_limites`). |
| r | Puede volver. | Queda una capa de al menos 10 m de agua a 20 °C o menos sobre el piso (`Ambiente.hay_refugio`) y es el turno de su cardumen: entra uno cada 5 min (`Simulacion.regreso`). |
| n = 0 | Capturada. | Las aves le quitaron sus 1000 anchovetas, una por captura (`capturar_pez`). |

### Función de transición

Dentro de la caja, el estado no depende del estado anterior sino de las entradas, revisadas por prioridad: la primera condición que se cumple decide (`Cardumen.decidir_estados`, con `np.select`). Por eso todos los estados de la caja comparten la misma tabla:

| Prioridad | Condición | Estado siguiente |
|---|---|---|
| 1 | a | Huir |
| 2 | ¬a · e | Emigrar |
| 3 | ¬a · ¬e · c | Profundizar |
| 4 | ¬a · ¬e · ¬c · p | Comer |
| 5 | ¬a · ¬e · ¬c · ¬p | Nadar |

Transiciones fuera de esa tabla:

| Estado | Condición | Estado siguiente | Código |
|---|---|---|---|
| Emigrar | b | Fuera de la caja: el agente sale de la caja y su cardumen guarda cuántas anchovetas lleva. | `_respetar_limites` |
| Fuera de la caja | r | Nadar: el cardumen entra por la costa (x = 8 m), a la profundidad donde lo dejarían sus reglas y con rumbo mar adentro. | `Cardumen.regresar` |
| Fuera de la caja | ¬r | Fuera de la caja. | |
| cualquiera dentro de la caja | n = 0 | Capturada: el agente sale del modelo. | `capturar_pez`, `eliminar` |

La memoria no está en el estado sino en tres variables de cada agente, que son las que vuelven al autómata "con memoria limitada":

| Variable | Qué guarda | Cuánto dura |
|---|---|---|
| `alerta` y `amenaza` | Pasos de alarma que le quedan y posición de la amenaza recordada. | 10 pasos (1 s). |
| `sin_refugio` | Segundos de luz pegada al piso (a menos de 10 m de la oxiclina o del fondo) en agua de más de 20 °C. | Vuelve a 0 en agua de 20 °C o menos; de noche no cambia. |
| `emigrando` | Si ya decidió irse hacia la costa. | Hasta que sale de la caja. |

### Salida de cada estado (acción)

Todas siguen además las reglas sociales de Couzin et al. (2002): repulsión a menos de 1 m, orientación y atracción con las vecinas visibles (campo de 270°), giro máximo de 40°/s, 3 m/s y ruido de 0.05 rad. Todas reciben también el empuje hacia arriba cerca de la oxiclina (crece en los últimos 10 m) y rebotan en las paredes, la superficie y el fondo.

| Estado | Acción |
|---|---|
| Nadar | Reglas de Couzin más el gradiente de plancton con peso 0.2. |
| Comer | Reglas de Couzin; consume plancton de su celda (1·10⁻⁴ por paso). |
| Profundizar | Mezcla su rumbo con "hacia abajo"; el peso crece de 0 a 1 entre 19 °C y 21 °C. |
| Huir | Se aleja de la amenaza recordada sin atender al cardumen, a 1.5 veces la velocidad y con el doble de giro. |
| Emigrar | 20 % reglas de Couzin y 80 % rumbo hacia la costa (borde x = 0, el de la isla). |
| Fuera de la caja | Nada: el superindividuo está fuera de la caja y no se dibuja ni interactúa. |
| Capturada | Nada. |

## 2. Guanay y piquero

El modelo tiene 60 aves-agente: 40 guanayes y 20 piqueros. Las dos especies comparten estados y reglas; cambian el alcance de buceo, el tiempo bajo el agua y la regla de salida (tabla "Diferencias entre las especies").

![Autómata del guanay](../figuras/automatas/guanay.png)

![Autómata del piquero](../figuras/automatas/piquero.png)

| Rótulo en el diagrama | Condición en el código |
|---|---|
| Ve peces a ≤ 32 m (guanay) o ≤ 10 m (piquero) | Una anchoveta a menos de 40 m en el plano, no más honda que su buceo máximo, y ya está a menos de 5 m de ella (entradas v y z). |
| Ve a otra zambullirse | Otra ave en Zambullirse a menos de 150 m y ella no ve peces (entrada s). |
| La pierde | Ya no ve a ninguna ave zambulléndose ni peces. |
| Ve peces | Igual que "Ve peces a ≤ ... m", desde Reclutar. |
| Sale (≤ 40 s o ≤ 10 s) | Vuelve a la altura de vuelo tras capturar, agotar su tiempo bajo el agua o perder a los peces (entrada f). |
| Buche lleno | 20 anchovetas en el viaje (entrada ll). |
| Anochece | Son las 18:00 o más (¬d); también vuelve con el buche lleno. Desde Reclutar, al anochecer pasa por Buscar y Volver en el mismo paso. |
| Llega a la isla | A menos de 40 m de la isla (entrada i). Al llegar aprende del viaje: el guanay con peces deja su rumbo en la balsa; el piquero guarda o borra su sitio. |
| Sigue la balsa (guanay) / Vuelve a su sitio (piquero) | Terminó su descanso de 600 s y es de día (entrada r · d); sale con la regla de su especie. |
| Sin energía | La energía llega a 0; puede ocurrir en cualquier estado, sobre todo buscando en El Niño. |

### Definición

M = (Q, Σ, δ, q0, F) con salida λ: Q → acciones.

- Q = {Buscar, Reclutar, Zambullirse, Volver, Descansar, Muerta}.
- Σ: combinaciones de las entradas d, ll, v, z, s, f, i, r y E = 0.
- q0 = Buscar: todas salen de la isla a las 7:00.
- F = {Muerta}.

| Entrada | Significado | Cómo se calcula (código) |
|---|---|---|
| d | Es de día. | Entre las 6:00 y las 18:00 (`Ambiente.es_de_dia`). |
| ll | Buche lleno. | 20 anchovetas desde que salió de la isla (`capacidad_buche`). |
| v | Ve anchovetas. | Alguna anchoveta-agente está a menos de 40 m en el plano y no más honda que su buceo máximo: 32 m el guanay y 10 m el piquero. |
| z | Está encima. | La anchoveta visible más cercana está a menos de 5 m en el plano (`radio_inicio_buceo`). |
| s | Ve a otra ave zambulléndose. | Hay otra ave en Zambullirse a menos de 150 m (`radio_social`, realce local). |
| f | Salió del agua. | Volvió a la altura de vuelo (10 m) después de capturar, de agotar su tiempo bajo el agua (40 s el guanay y 10 s el piquero) o de perder de vista a los peces. |
| i | Llegó a la isla. | A menos de 40 m de la isla. |
| r | Terminó su descanso. | Pasaron 600 s en la isla. |
| E = 0 | Sin energía. | La energía llega a 0. |

### Función de transición

Las aves se revisan una por una en orden aleatorio en cada paso (`Aves.paso`). Primero se descuenta la energía según el estado (vuelo 1/(4 h), buceo el triple, reposo 1/(24 h)); si llega a 0, el ave pasa a Muerta desde cualquier estado.

| Estado | Condición | Estado siguiente | Acción en la flecha |
|---|---|---|---|
| Buscar o Reclutar | ¬d + ll | Volver | |
| Buscar o Reclutar | d · ¬ll · v · z | Zambullirse | |
| Buscar o Reclutar | d · ¬ll · v · ¬z | se queda en su estado y vuela hacia esa anchoveta | guarda la zona en su memoria |
| Buscar o Reclutar | d · ¬ll · ¬v · s | Reclutar | |
| Buscar o Reclutar | d · ¬ll · ¬v · ¬s | Buscar | |
| Zambullirse | ¬f | Zambullirse | |
| Zambullirse | f · ¬ll | Buscar | |
| Zambullirse | f · ll | Volver | |
| Volver | ¬i | Volver | |
| Volver | i | Descansar | aprende del viaje (ver abajo) |
| Descansar | r · d | Buscar | sale con la regla de su especie |
| Descansar | ¬r + ¬d | Descansar | |
| cualquiera | E = 0 | Muerta | |

En un mismo paso un ave puede cruzar dos flechas seguidas: si decide volver y ya está junto a la isla, pasa de Buscar a Descansar (por Volver) sin quedarse en Volver.

Memoria de cada ave:

| Variable | Qué guarda | Cuánto dura |
|---|---|---|
| `zona_recordada` y `recuerdo` | Último lugar donde vio o capturó peces. | 300 s; se borra antes si llega y no hay nada. |
| `energia`, `buche` | Energía y anchovetas del viaje. | `buche` vuelve a 0 al llegar a la isla. |
| `descanso` | Segundos que le faltan en la isla. | 600 s por llegada. |
| `sitio_exito` (piquero) | Sitio de su último viaje con peces. | Hasta un viaje sin peces. |
| `balsa` (colonia de guanayes) | Rumbos de los guanayes que volvieron con peces. | 1800 s cada rumbo. |

### Salida de cada estado (acción)

| Estado | Acción |
|---|---|
| Buscar | Vuela a 10 m de altura y 10 m/s hacia su zona recordada; si no recuerda ninguna, hace una caminata aleatoria correlacionada (giro de hasta 0.5 rad/s) con rebote en los bordes. |
| Reclutar | Vuela hacia la otra ave que se zambulle más cerca. |
| Zambullirse | Baja hacia la anchoveta más cercana a su velocidad de buceo (5 m/s el guanay, 8 m/s el piquero) sin pasar su buceo máximo; a menos de 1 m captura una anchoveta del superindividuo (+0.02 de energía) y sube en vertical. Bajo el agua es la amenaza que perciben las anchovetas. |
| Volver | Vuela en línea recta a la isla. |
| Descansar | Se queda en la isla gastando la energía de reposo. |
| Muerta | Nada. |

### Diferencias entre las especies

| | Guanay | Piquero | Origen |
|---|---|---|---|
| Buceo máximo | 32 m | 10 m | Weimerskirch et al. 2012 |
| Velocidad de buceo | 5 m/s | 8 m/s | supuesto |
| Tiempo máximo bajo el agua | 40 s | 10 s | supuesto |
| Regla al salir de la isla (`_salir`) | Toma el rumbo de la balsa (el de un guanay que volvió con peces, con un desvío de hasta 20°) y vuela en esa dirección. | Vuelve al sitio de su último viaje con peces. | Weimerskirch et al. 2010 |
| Qué aprende al llegar (`_llegar`) | Si trajo peces, deja su rumbo en la balsa. | Si trajo peces guarda el sitio; si no, lo borra. | Weimerskirch et al. 2010 |

Sin información (la balsa está vacía o el piquero no tiene sitio guardado), las dos salen con rumbo al azar mar adentro.

## 3. Cómo se conectan los autómatas

Las salidas de un autómata son entradas del otro, y de ahí sale lo que el modelo no programa directamente:

- Un ave en Zambullirse bajo el agua es la entrada `a` de las anchovetas a menos de 4 m; el contagio lleva la alarma por el cardumen (huida colectiva).
- La posición de las anchovetas da las entradas `v` y `z` de las aves; Profundizar y Emigrar las sacan del alcance de buceo, que es lo que separa al guanay del piquero en El Niño.
- Cada captura resta una anchoveta del superindividuo (entrada `n`).
- Un ave en Zambullirse es la entrada `s` de las aves cercanas (realce local): de ahí salen las bandadas.
- El ambiente (temperatura, oxiclina, fondo, plancton y hora) da las entradas `c`, `p`, `r` y `d`.

## 4. Comprobación

`codigo/automatas/verificar_automatas.py` corre el modelo, anota cada cambio de estado de cada agente y revisa que sea una flecha del diagrama o dos flechas seguidas en el mismo paso. Corridas: año normal con 60 aves (15 min de día y luego el atardecer), El Niño fuerte con un salto hasta 10 s antes de la salida hacia la costa y el regreso al año normal.

Resultado (16/12/2026, con los diagramas simplificados): todos los cambios de estado observados son una flecha de los diagramas o dos seguidas en el mismo paso.

| Anchoveta | Veces | Aves | Veces |
|---|---|---|---|
| Nadar → Comer | 35 500 | Buscar → Zambullirse | 2 589 |
| Comer → Nadar | 35 211 | Zambullirse → Buscar | 3 010 |
| Huir → Nadar | 23 197 | Buscar → Reclutar | 612 |
| Nadar → Huir | 22 931 | Reclutar → Zambullirse | 560 |
| Comer → Huir | 10 408 | Zambullirse → Volver | 100 |
| Huir → Comer (por Nadar) | 10 368 | Volver → Descansar | 96 |
| Profundizar → Huir | 5 918 | Reclutar → Buscar | 21 |
| Huir → Profundizar (por Nadar) | 5 653 | Buscar → Volver | 3 |
| Nadar → Profundizar | 2 952 | Reclutar → Volver (por Buscar) | 2 |
| Profundizar → Nadar | 2 103 | | |
| Profundizar → Emigrar | 300 | | |
| Emigrar → Fuera de la caja | 300 | | |
| Fuera de la caja → Nadar | 300 | | |

Flechas dibujadas que no aparecieron en estas corridas: Comer → Profundizar en la anchoveta (en la ventana del guanay el cardumen ya empieza bajo el agua cálida) y Descansar → Buscar en las aves, porque en estas corridas llegan a la isla de noche (en una corrida de 30 min de día sí aparece: 115 veces).

## Referencias

- Couzin, I. D., Krause, J., James, R., Ruxton, G. D. y Franks, N. R. (2002). Collective memory and spatial sorting in animal groups. Journal of Theoretical Biology, 218, 1-11.
- Segovia-Juárez, J. L., Ganguli, S. y Kirschner, D. (2004). Identifying control mechanisms of granuloma formation during M. tuberculosis infection using an agent-based model. Journal of Theoretical Biology.
- Weimerskirch, H., Bertrand, S., Silva, J., Marques, J. C. y Goya, E. (2010). Use of social information in seabirds: compass rafts indicate the heading of food patches. PLoS ONE, 5(3), e9928.
- Weimerskirch, H., Bertrand, S., Silva, J., Bost, C. y Peraltilla, S. (2012). Foraging in Guanay cormorant and Peruvian booby, the major guano-producing seabirds in the Humboldt Current System. Marine Ecology Progress Series, 458, 231-245.
