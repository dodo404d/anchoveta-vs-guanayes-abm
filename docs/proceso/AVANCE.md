# Avance: guanayes contra anchoveta durante El Niño (3D)

Registro de lo hecho y de las decisiones. Fuentes completas en `../FUENTES.txt`.

## Fase 0: fuentes y parámetros (12/12/2026)

### Hecho

- `../FUENTES.txt` revisado: cada fuente lleva la marca [VERIFICADO], [CITA VERIFICADA] o [POR VERIFICAR].
- Verificados con el texto: Couzin et al. (2002, PDF completo), Bertrand et al. (2010), Castillo et al. (2025, El Niño 2023) y el resumen de Weimerskirch et al. (2012).
- No se pudieron leer hoy: el texto completo de Weimerskirch et al. (2012) y Zavalaga et al. (2010), porque int-res.com bloqueó las descargas (error 429). Se reintenta en la fase 1.

### Hallazgo que cambia el plan

El plan suponía que la anchoveta se hunde por la temperatura. Las fuentes muestran que su techo de hábitat lo fija sobre todo el **oxígeno**: vive por encima de la oxiclina (límite de la zona de mínimo oxígeno).

- **Año normal:** la oxiclina costera está a menos de 25 m, con un promedio de unos 50 m entre 8°S y 16°S (Bertrand et al. 2010). Los cardúmenes quedan someros: mediana de 7 m y rango de 3 a 34 m (Weimerskirch et al. 2012).
- **El Niño 2023:** la zona de mínimo oxígeno se hundió hasta 120-230 m. La anchoveta bajó con ella, con cardúmenes hasta 190 m y las mayores abundancias entre 75 y 120 m. De noche subía a los primeros 40 m (Castillo et al. 2025).

Ver la decisión D1.

### Tabla de parámetros

Esta es la tabla de la fase 0. La tabla final, con los valores del modelo terminado, está en `../PARAMETROS.md`.

Origen: [fuente] valor tomado de una fuente leída; [derivado] calculado a partir de fuentes; [supuesto] sin fuente, entra al LHS-PRCC; [por verificar] visto en buscador, no se usa hasta leerlo.

#### Cardumen (anchoveta, modelo de Couzin)

| Parámetro | Valor base | Rango | Origen |
|---|---|---|---|
| Radio de repulsión rr | 1 unidad | fijo | [fuente] Couzin 2002, Tabla 1 |
| Ancho de la zona de orientación Δro | 5 (clase `Cardumen`) | 0-15 unidades | [fuente] Couzin 2002, Tabla 1 (barrido en el experimento 1) |
| Ancho de la zona de atracción Δra | 10 (clase `Cardumen`) | 0-15 unidades | [fuente] Couzin 2002, Tabla 1 (barrido en el experimento 1) |
| Campo de percepción α | 270° | 200-360° | [fuente] Couzin 2002, Fig. 3 y Tabla 1 |
| Tasa máxima de giro θ | 40 °/s | 10-100 °/s | [fuente] Couzin 2002, Fig. 3 y Tabla 1 |
| Velocidad s | 3 unidades/s | 1-5 unidades/s | [fuente] Couzin 2002, Fig. 3 y Tabla 1 |
| Ruido de dirección σ | 0.05 rad | 0-0.2 rad | [fuente] Couzin 2002, Fig. 3 y Tabla 1 |
| Paso de tiempo τ | 0.1 s | fijo | [fuente] Couzin 2002 (latencia de respuesta del pez) |
| Equivalencia de 1 unidad | 1 m; cada agente es un superindividuo de 1000 anchovetas | — | [supuesto] decisión C3 revisada en la fase 4 (Scheffer et al. 1995) → LHS |
| Número de anchovetas-agente | 300: 3 cardúmenes de 100 (un cardumen de 300 en el experimento 2; 100 en el experimento 1) | — | [supuesto] decisiones C2 y A7 |
| Vecinos percibidos | todas las visibles dentro de ra | — | [fuente] Couzin 2002 (decisión C1) |
| Memoria de amenaza (pasos) | 10 | — | [supuesto] prueba 03 → LHS |
| Radio de detección del depredador | 4 unidades (0.56 m) | — | [supuesto] prueba 03 → LHS |
| Velocidad de huida | 1.5 × la normal; giro 2 × | — | [supuesto] prueba 03 → LHS |
| Réplicas por combinación | 30 | — | [fuente] Couzin 2002, Fig. 3 |
| Pasos hasta el estado estable | ≤ 5 000 | — | [fuente] Couzin 2002, p. 4 |

Métricas (Couzin 2002, ec. 4-5): polarización p = \|Σ v_i\| / N y momento angular m = \|Σ (c_i − c_grupo) × v_i\| / N.

#### Ambiente (columna de agua)

| Parámetro | Normal | El Niño fuerte | Origen |
|---|---|---|---|
| Profundidad de la oxiclina (techo de la ZMO) | < 25 m en la costa; ~50 m promedio (8-16°S) | 120-230 m (ZMO a 0.5 mL/L, 2023) | [fuente] Bertrand 2010; Castillo 2025 |
| Profundidad de los cardúmenes de día | mediana 7 m, rango 3-34 m | hasta 190 m; mayor abundancia 75-120 m | [fuente] Weimerskirch 2012 (primavera 2008); Castillo 2025 |
| Profundidad de los cardúmenes de noche | sin dato | primeros 40 m | [fuente] Castillo 2025 |
| El Niño moderado | — | valores intermedios | [derivado] interpolación entre normal y fuerte |
| Perfil de temperatura (°C por profundidad) | 16.1 °C en superficie, 14.2 °C a 100 m | 23.6 °C en superficie, 19.6 °C a 100 m | [fuente] botellas IMARPE de julio de 1996 y junio de 1997 (PANGAEA); debajo de 100 m, forma de WOA23 [supuesto] |
| Temperatura máxima tolerada por la anchoveta | 20 °C | 17-24 °C | [supuesto] decisión A6; tope de 24 °C [derivado] de Castillo et al. 2022 |
| Profundidad total del volumen | ≥ 200 m | — | [derivado] para que quepa la anchoveta de 2023 |
| Campo de plancton (difusión, consumo) | por decidir | — | [supuesto] → LHS |

#### Aves

| Parámetro | Guanay | Piquero | Origen |
|---|---|---|---|
| Profundidad de buceo (mediana) | 4 m | 2 m | [fuente] Weimerskirch 2012 (resumen) |
| Profundidad de buceo (máxima) | 32 m | 10 m (ocasional) | [fuente] Weimerskirch 2012 (resumen) |
| Máximo registrado | 74 m | 8.8 m | [por verificar] Zavalaga y Paredes 1999; Zavalaga 2010 |
| Tipo de buceo | persecución bajo el agua | picada desde el aire | [fuente] Weimerskirch 2012 |
| Distancia media de forrajeo a la colonia | 19-20 km | 19-20 km | [fuente] Weimerskirch 2012 |
| Recorrido por viaje | 50.5 km | 69.7 km | [por verificar] Movebank, Guañape Norte |
| Duración del viaje | 1.97-2.63 h | — | [por verificar] Movebank, Guañape Norte |
| Buceos por hora | — | mediana 11, máx. 37 | [por verificar] Zavalaga 2010 |
| Fracción del tiempo volando | — | 92 % | [por verificar] Zavalaga 2010 |
| Distancia de reacción a otras aves (realce local) | < 10 km con < 50 aves; hasta ~40 km con 100-150. En el modelo, 150 m (desde el 15/12/2026; antes 1000 m, que cubría todo el volumen) | igual | [supuesto] a partir de Thiebault 2014, en alcatraz del Cabo (otra especie) → LHS |
| Velocidad de vuelo | 10 m/s | igual | [supuesto] → LHS |
| Energía (A2) | inicial 1; vuelo 1/(4 h); buceo 3/(4 h); reposo 1/(24 h); 0.02 por presa; buche de 20 anchovetas | igual | [supuesto] → LHS |
| Número de aves-agente | 60-150 | 20-60 | [supuesto] del plan |
| Detección de cardúmenes desde el aire | 40 m en el plano, si el cardumen está a menos del buceo máximo | igual | [supuesto] → LHS |
| Velocidad bajo el agua | 5 m/s | 8 m/s (picada) | [supuesto]: en la escala del cardumen (huye a 4.5 m/s), prueba 03 → LHS |
| Tiempo máximo bajo el agua | 40 s | 10 s | [supuesto] → LHS |
| Memoria de la zona con peces (A4) | 300 s | igual | [supuesto] → LHS |
| Proporción de especies | 2/3 de guanayes | 1/3 de piqueros | [supuesto] |
| Masa corporal | 2 150 g | — | [por verificar] Weimerskirch 2012 |

#### Escala de la simulación

| Parámetro | Valor | Origen |
|---|---|---|
| Escala horizontal | comprimida: el forrajeo real es de ~20 km | [supuesto] decisión D4 |
| Escala vertical | real en metros (buceo y oxiclina se comparan directamente) | [supuesto] decisión D4 |
| Orden de los agentes en cada paso | aleatorio | [fuente] Segovia-Juárez et al. 2004 |

### Advertencias de las fuentes

- La mortandad de aves de 2023 se mezcla con la influenza aviar H5N1; no sirve como evidencia del efecto de El Niño. Para 1997-98 hay registros de mortandad y de colonias que no criaron (San Juan de Marcona, Punta San Juan), pero las cifras están por verificar.
- No se encontró una fuente leída para el rango térmico "14-23 °C" de la anchoveta.

### Decisiones pendientes

Pasaron a `DECISIONES_PENDIENTES.md` (D5 se renombró como A1).

## Estudio previo y reorganización (13/12/2026)

### Hecho

- Estudio en línea de agentes, realismo y ambiente, y cinco pruebas internas con prototipos: `ESTUDIO_AGENTES_Y_AMBIENTE.md` y `../../pruebas/`.
- Carpetas reorganizadas para subir a GitHub: `docs/` (con `fases/`), `codigo/` (modelo, experimentos, sensibilidad, visor), `pruebas/`, `datos/`, `resultados/`, `figuras/` y `notebook/`. Se agregaron `.gitignore` y `requirements.txt`.
- Un archivo por fase en `fases/` (fases 0 a 9, solo en orden; el reparto del trabajo se decide aparte).
- Nuevos documentos: `TECNOLOGIAS.md` y `DECISIONES_PENDIENTES.md`.
- `NO-GITHUB/` (ignorada por git) guarda el material de trabajo local que se comparte a mano.

### Resultados de las pruebas que cambian el diseño

- La regla métrica de Couzin reproduce los cuatro estados del paper con 100 peces (toro con m ≈ 0.9), pero tarda 324 ms por paso con 1 000 peces. La topológica (k vecinos) es 15-50 veces más rápida, pero fragmenta el cardumen y no forma toro ni con k = 30. Recomendación: regla métrica con 200-300 anchovetas-agente (decisión C1).
- La huida contagiada con memoria de 10 pasos reduce las capturas de 10.8 a 5.2 de media (5 réplicas). No aparece bola de cebo con un solo atacante lateral (decisión C5).
- El realce local sube la fracción del tiempo comiendo de 0.14-0.22 a 0.49-0.60 y forma bandadas de 5 a 52 aves por parche según el número de aves.
- Si la profundidad de los peces es un dato fijo, el colapso de El Niño es trivial. En el modelo final la profundidad debe ser dinámica para que el umbral sea un resultado.
- Un bucle por pez en Python puro es 30-80 veces más lento que numpy: el núcleo del cardumen va vectorizado.

## Fase 1: ambiente 3D (13/12/2026)

### Hecho

- Decisiones D1, D2, D3, D4, D6 y A3 tomadas según las recomendaciones; G1 (repo propio) también. G2 y G4 se definen al final.
- Datos reales descargados: climatología WOA23 (celda 12.5°S, 77.5°W) y cinco botellas de IMARPE frente a Callao (1996 y 1997) en PANGAEA. Perfiles por escenario en `datos/procesados/perfiles_escenarios.csv`.
- `codigo/modelo/parametros.py` y `codigo/modelo/ambiente.py`, verificados con 28 comprobaciones que pasan (`verificar_ambiente.py`).
- Figuras `figuras/f01_perfiles_escenarios.png` y `figuras/f01_plancton.png`.
- `DECISIONES_PENDIENTES.md` tiene ahora casillas (☑/☐) para decisiones y fases.

### Parámetros nuevos

| Parámetro | Valor | Origen |
|---|---|---|
| Oxiclina normal / moderado / fuerte | 50 / 85 / 120 m | [fuente] Bertrand 2010 y Castillo 2025; moderado [derivado] |
| Rango del barrido de oxiclina (fase 5) | 25-230 m | [fuente] Bertrand 2010 y Castillo 2025 |
| Volumen | 600 × 600 m, 250 m de agua, 60 m de aire | horizontal y aire [supuesto]; fondo [derivado] |
| Isla | borde x = 0, y = 300 m, radio 40 m | [supuesto] |
| Franja de la oxiclina que los peces empiezan a evitar | 10 m | [supuesto] |
| Horas de luz | 12 h, amanecer a las 6 h | [derivado] latitud 12°S |
| Plancton: celda, parches, radio, profundidad característica, recuperación | 20 × 20 × 5 m, 4 parches, 60 m, 20 m, 1/600 s⁻¹ | [supuesto] |

### Decisiones nuevas

A5 (menos plancton en El Niño), A6 (temperatura máxima de la anchoveta) y E4 (escala de tiempo), en `DECISIONES_PENDIENTES.md`.

## Decisiones del 13/12/2026 (tarde)

- G3: el repo es `anchoveta-vs-guanayes-abm` (https://github.com/dodo404d/anchoveta-vs-guanayes-abm).
- A1: los agentes son anchoveta, guanay y piquero. Pelícano, pingüino, depredador submarino y flota pesquera quedan descritos en `ESTUDIO_AGENTES_Y_AMBIENTE.md` por si se revisan.
- Ambiente y obstáculos aprobados tal como se recomendaron; sin barcos ni otros obstáculos físicos.
- El plancton se mantiene como campo del ambiente, no como agente (explicación en la sección 3 del estudio).
- `ESTUDIO_AGENTES_Y_AMBIENTE.md` tiene ahora marcadores ☑/☐ enlazados a las decisiones.

## Autómatas pospuestos (13/12/2026)

Se hizo un borrador de los diagramas de estados, pero se pospone a la fase 8, después de programar a los agentes (fases 3 y 4). El borrador queda fuera del repositorio.

## Fase 2: cardumen (13/12/2026)

### Decisiones

- C1: regla métrica de Couzin, según la recomendación de `DECISIONES_PENDIENTES.md`.
- C2 (supuesto de trabajo): 300 anchovetas-agente en el modelo y 100 en el diagrama de fases, como la Fig. 3 del paper.
- C3 (supuesto de trabajo): 1 unidad = 14 cm. Con esto el cardumen de 300 peces mide solo 1.8-3.4 m de diámetro en un volumen de 600 m. Hay que revisarlo antes de la fase 4.
- Se corrigió `../REQUISITOS.md`: con la regla métrica cada pez no ve a "unas pocas" vecinas, sino a todas las que están dentro de su radio y su campo de visión.

### Hecho

- `codigo/modelo/anchoveta.py` (reglas de zonas y clase `Cardumen`) y `metricas.py`. El cálculo admite lotes de réplicas.
- `verificar_cardumen.py`: 19 comprobaciones que pasan, incluida la comparación con la regla escrita pez por pez.
- `codigo/experimentos/exp1_diagrama_fases.py` (series, diagrama de 16 × 16 con 30 réplicas e histéresis) y `medir_tiempos.py`.
- Resultados en `resultados/exp1/` y figuras `f02_series_estados.png`, `f02_diagrama_fases.png` y `f02_histeresis.png`.

### Resultados del experimento 1 (N = 100, espacio abierto)

| Estado (Δro, Δra) | p | m | Réplicas fragmentadas |
|---|---|---|---|
| Enjambre (0, 10) | 0.18 | 0.19 | 1 de 30 |
| Toro (1.5, 14) | 0.09 | 0.90 | 0 de 30 |
| Paralelo dinámico (5, 10) | 0.90 | 0.03 | 0 de 30 |
| Muy paralelo (12, 10) | 1.00 | 0.03 | 0 de 30 |

Valores medios a los 500 s.

- En el diagrama, el toro aparece con Δro de 1 a 2 y Δra de 11 a 15 (m de 0.81 a 0.89). En 40 de las 256 casillas el grupo se fragmenta en más de la mitad de las réplicas, todas con Δro o Δra bajos.
- Memoria colectiva: con ro entre 1.75 y 3.5 y los mismos parámetros, el cardumen forma un toro si ro viene subiendo (m ≈ 0.9) y sigue paralelo si viene bajando (p ≈ 0.9, m ≤ 0.12). Ningún pez guarda esa historia: la conserva la disposición del grupo.

### Diferencias y supuestos frente al paper

- m se calcula con r_ic unitario (la ec. 5 impresa no lo normaliza); así va de 0 a 1 como en la Fig. 3.
- El propio rumbo entra en la suma de orientación, como en el prototipo.
- El paper no indica el paso de la rejilla ni la ventana de promedio: se usó paso 1 y los últimos 1000 de 5000 pasos [supuesto].
- El cardumen se actualiza de forma síncrona (todos deciden con el estado anterior); el orden aleatorio queda para las aves.
- Pendiente: comparar a la vista las figuras f02 con las Fig. 3 y 4 del PDF. Los valores de ro donde cambia el estado en la histéresis no se han cotejado con la Fig. 4.

### Escala de tiempo (para la decisión E4)

Tiempo por paso del cardumen dentro del ambiente, en un entorno de 2 núcleos en la nube (falta medirlo en la laptop con `medir_tiempos.py`):

| Peces | ms por paso | Minutos por hora simulada |
|---|---|---|
| 100 | 0.34 | 0.2 |
| 200 | 0.81 | 0.5 |
| 300 | 1.63 | 1.0 |
| 500 | 4.71 | 2.8 |

El diagrama de fases completo tardó cerca de hora y media con 2 procesos.

## Fase 3: anchoveta frente al ambiente y al peligro (13/12/2026)

### Decisiones

- C4: regla de la prueba 03. Una anchoveta que ve la amenaza la recuerda 10 pasos; una tranquila que tiene entre sus 7 vecinas más cercanas a una alarmada copia su recuerdo con un paso menos. La copia vale en el mismo paso, como en la prueba 03, y los peces se revisan en orden aleatorio. Antes se probó una variante síncrona (el aviso avanza una vecina por paso): casi no cambiaba las capturas, y no era la regla aprobada.
- A6: Castillo et al. (2022) no dan un umbral, así que la temperatura máxima queda en 20 °C [supuesto], con rango de 17 a 24 °C para el LHS-PRCC.
- A5: igual plancton en los tres escenarios.
- C5: no se promete bola de cebo.

### Hecho

- `anchoveta.py`: autómata con cuatro estados por prioridad (HUIR, PROFUNDIZAR, COMER, NADAR), memoria de la amenaza, contagio, búsqueda y consumo de plancton, y eliminación de capturadas. De noche no evita el agua cálida [supuesto, decisión D3].
- `parametros.py`: bloques `ANCHOVETA`, `HUIDA` y `DEPREDADOR_PRUEBA`, todos con su origen.
- `verificar_cardumen.py`: 10 comprobaciones nuevas (28 en total, recontadas el 15/12/2026), todas pasan.
- `codigo/experimentos/exp2_ataque.py`: depredador de prueba que ataca una y otra vez desde arriba o desde un lado (20 s de persecución y 5 s de pausa). Resultados en `resultados/exp2/` y figuras `f03_capturas.png`, `f03_ataque_series.png` y `f03_profundidad.png`.

### Resultados: ataque (escenario normal, de día, 300 anchovetas, 150 s, 30 réplicas)

| Condición | Capturas (media ± DE) | Hueco medio [long. corporales] | Vecino más cercano | Grupos (media / máximo) |
|---|---|---|---|---|
| Sin ataque | 0 | — | 0.87 | 1.0 / 1.0 |
| Lateral, huida individual | 11.2 ± 1.3 | 5.4 | 1.01 | 1.3 / 2.6 |
| Lateral, huida contagiada | 10.9 ± 1.6 | 6.2 | 1.26 | 4.2 / 9.8 |
| Desde arriba, huida individual | 14.1 ± 3.2 | 4.4 | 1.06 | 1.2 / 2.5 |
| Desde arriba, huida contagiada | 10.8 ± 1.4 | 5.5 | 1.23 | 4.8 / 10.2 |

- Prueba de Mann-Whitney (unilateral, ¿el contagio reduce las capturas?): desde arriba sí (p = 2.6 × 10⁻⁶); lateral no (p = 0.33).
- Con contagio, el cardumen se expande (vecino más cercano de 1.0 a 1.2-1.3), abre un hueco mayor alrededor del depredador y se fragmenta en 4-5 grupos de media, cuando sin contagio queda casi entero. Ninguna regla habla de grupos: la fragmentación emerge, y coincide con lo que Handegard et al. (2012) observaron con sonar.
- El efecto del contagio es menor que en la prueba 03 (de 10.8 a 5.2 capturas). Diferencias: regla métrica en vez de topológica y ataques repetidos que empiezan a 25 unidades. No se ajustaron parámetros para acercarse a la prueba.
- No apareció bola de cebo (C5).

### Resultados: profundidad (sin depredador, 300 anchovetas, 10 min, 30 réplicas)

| Escenario | De día [m] | De noche [m] |
|---|---|---|
| Normal | 13.2 ± 6.4 | 12.0 ± 6.0 |
| El Niño moderado | 11.3 ± 4.6 | 13.4 ± 6.0 |
| El Niño fuerte | 95.9 ± 0.3 | 13.0 ± 4.3 |

Profundidad media del cardumen en los últimos 2 minutos.

- La profundidad no se programó: sale de evitar el agua más cálida que 20 °C, de buscar plancton y de no bajar de la oxiclina.
- Coincide con las fuentes, que no se usaron para ajustar: en año normal, cardúmenes de 3 a 34 m (Weimerskirch et al. 2012); en El Niño 2023, mayor abundancia entre 75 y 120 m de día y primeros 40 m de noche (Castillo et al. 2025).
- En El Niño fuerte, de día, el cardumen queda a ~96 m, muy por debajo del buceo máximo del guanay (32 m). De noche vuelve a ~13 m, pero las aves no cazan de noche. Eso es lo que la fase 5 debe medir con las aves.
- El escenario moderado se comporta igual que el normal: su superficie está a 19.9 °C, por debajo del umbral de 20 °C. Es un efecto de umbral que depende del supuesto A6; el LHS-PRCC y el barrido de la fase 5 deben explorarlo.

### Criterio de terminado

- La profundidad media cambia con el escenario: cumplido (El Niño fuerte frente a normal y moderado).
- El contagio reduce las capturas de forma significativa: cumplido solo con el ataque desde arriba. Con el ataque lateral no hay diferencia; queda por entender.

### Tiempos

Con los estados, el cardumen de 300 anchovetas tarda ~2 ms por paso en el entorno de 2 núcleos. El experimento 2 completo tardó ~25 minutos.

## Fase 4: aves guaneras (14/12/2026)

### Decisiones

- C3 revisada: cada anchoveta-agente es un superindividuo de 1000 anchovetas (Scheffer et al. 1995) y 1 unidad = 1 m. Con 14 cm el cardumen medía 2-3 m y ~100 aves lo agotaban en minutos. Ahora un cardumen de 100 agentes mide 10-20 m y se ve desde el aire. Consecuencia: la anchoveta nada a 3 m/s (huye a 4.5 m/s), más rápido que una anchoveta real; las velocidades de buceo de las aves se fijaron en esa misma escala.
- A7 (nueva, consultada): 3 cardúmenes de 100 agentes en vez de uno de 300. Los agentes de cardúmenes distintos no se ven entre sí.
- A2: energía simple (vuelo, buceo, reposo, presa, muerte en cero), todo supuesto.
- A4: el ave recuerda la última zona con peces durante 300 s.

### Hecho

- `codigo/modelo/aves.py`: guanay (persecución, hasta 32 m) y piquero (picada, hasta 10 m). Autómata BUSCAR → RECLUTAR → ZAMBULLIRSE → VOLVER → DESCANSAR → MUERTA, con bucle explícito por ave en orden aleatorio. El ave bajo el agua es la amenaza que ven las anchovetas (fase 3).
- `codigo/modelo/simulacion.py`: bucle principal. Las capturas se aplican al final del paso.
- `anchoveta.py`: superindividuos (`peces`, `capturar_pez`).
- `verificar_aves.py`: 18 comprobaciones; pasan todas. `verificar_cardumen.py` sigue pasando sus 28.
- `codigo/experimentos/exp3_realce_local.py`. Resultados en `resultados/exp3/` y figuras `f04_realce_local.png` y `f04_escenarios.png`.
- Se repitió el experimento 2 con la escala nueva (resultados más abajo).

### Resultados: realce local (escenario normal, de día, 10 min, 30 réplicas)

| Aves | Realce | Fracción del tiempo zambulléndose | Minutos hasta el primer hallazgo | Aves por bandada (media / máximo) | Capturas por ave |
|---|---|---|---|---|---|
| 10 | no | 0.51 | 2.0 | 2.5 / 6 | 18.3 |
| 10 | sí | 0.59 | 1.0 | 4.2 / 9 | 19.6 |
| 50 | no | 0.56 | 1.8 | 10.1 / 24 | 18.6 |
| 50 | sí | 0.61 | 0.8 | 16.2 / 42 | 19.4 |
| 150 | no | 0.59 | 1.8 | 31.7 / 65 | 18.0 |
| 150 | sí | 0.62 | 0.9 | 48.0 / 125 | 19.0 |

- Las cuatro medidas mejoran con realce en los tres tamaños (Mann-Whitney unilateral, p entre 3.6 × 10⁻³ y 1.8 × 10⁻¹¹; detalle en `resultados/exp3/realce_pruebas.csv`).
- Las aves encuentran peces en la mitad del tiempo y las bandadas son ~1.5-1.7 veces más grandes, sin líder ni regla de bandada. Con 150 aves, una bandada llega a reunir 125.
- El efecto en la fracción del tiempo comiendo es menor que en la prueba 04 (de ~0.2 a ~0.5). El volumen de 600 m es pequeño frente a los 3 km de la prueba, así que incluso sin realce las aves encuentran los cardúmenes en ~2 minutos.
- Las capturas por ave (~18-20 en 10 min) topan con el buche de 20 anchovetas: es un techo del supuesto `capacidad_buche`, no un resultado.

### Resultados: simulación completa por escenario (60 aves con realce, 10 min, 10 réplicas)

| Escenario | Capturas por ave | Fracción del tiempo zambulléndose | Profundidad del cardumen |
|---|---|---|---|
| Normal | 19.1 | 0.61 | 12.9 m |
| El Niño moderado | 18.7 | 0.61 | 11.9 m |
| El Niño fuerte | 0 | 0 | 95.9 m |

- Corre sin errores en los tres escenarios (criterio de terminado).
- En El Niño fuerte el cardumen baja a ~96 m en menos de 1 minuto y ninguna ave lo encuentra: queda fuera de su vista y de su buceo. Es el mecanismo que la fase 5 debe medir en corridas largas, con energía y mortalidad.
- El escenario moderado sigue igual al normal (umbral de 20 °C, decisión A6).

### Experimento 2 repetido con la escala nueva (1 unidad = 1 m)

| Ataque | Huida individual | Huida contagiada | p (Mann-Whitney unilateral) |
|---|---|---|---|
| Desde arriba | 18.5 ± 2.2 | 12.7 ± 1.7 | 1.0 × 10⁻¹¹ |
| Lateral | 12.1 ± 1.1 | 11.3 ± 1.3 | 0.014 |

- Ahora el contagio reduce las capturas de forma significativa con los dos ataques, y el criterio de la fase 3 se cumple completo.
- Profundidad (sin depredador): normal ~17 m de día y de noche; moderado ~18 m de día y ~17 m de noche; El Niño fuerte 96.0 m de día y 15.7 m de noche. Sigue coincidiendo con Weimerskirch et al. (2012) y Castillo et al. (2025).

### Criterio de terminado

- Con realce local las aves forman bandadas y comen más que sin él: cumplido (significativo en todas las medidas y tamaños).
- Una simulación completa con los dos grupos corre sin errores en los tres escenarios: cumplido.

### Limitaciones a mencionar

- Superindividuos: con más de ~10 individuos por agente pueden cambiar la dinámica (Parry y Evans 2008).
- Velocidades en la escala de Couzin (anchoveta a 3 m/s).
- El volumen de 600 m reduce el beneficio del realce frente al mar abierto.

### Tiempos

3 cardúmenes de 100 agentes y 150 aves: ~5 ms por paso en el entorno de 2 núcleos (10 min simulados en ~30 s). Experimento 3: ~45 min.

## Fase 5: escenarios de El Niño y experimento 4 (14/12/2026)

### Decisiones

- E1: 20 réplicas por nivel y 30 min simulados.
- E4: corridas cortas, solo de día. La subida nocturna ya está medida en el experimento 2.
- E5 (nueva, consultada): el barrido mueve la intensidad de El Niño de 0 a 1. Con ella bajan juntas la oxiclina (de 50 a 120 m) y la temperatura, interpolada entre normal y fuerte; el moderado es 0.5. Solo con la oxiclina el cardumen no se movería, porque lo que lo hunde es el agua cálida.

### Hecho

- `ambiente.py`: parámetro `intensidad` (oxiclina y temperatura interpoladas).
- `simulacion.py`: argumento `cambios` para reemplazar parámetros (lo usa la fase 6) y métricas de polarización y anchovetas que quedan.
- `codigo/experimentos/corridas.py` y `exp4_barrido_nino.py`: 9 niveles × 20 réplicas, 60 aves y 3 cardúmenes. Resultados en `resultados/exp4/` y figuras `f05_umbral.png` y `f05_series_escenarios.png`.

### Resultados (60 aves, 30 min de día, 20 réplicas por nivel)

| Oxiclina [m] | Capturas por ave | Profundidad del cardumen [m] | Energía media | Réplicas sin capturas |
|---|---|---|---|---|
| 50 (normal) | 38.4 ± 3.2 | 14.6 | 1.58 | 0 de 20 |
| 60 | 38.7 ± 2.0 | 14.3 | 1.59 | 0 de 20 |
| 70 | 38.6 ± 2.1 | 14.6 | 1.59 | 0 de 20 |
| 80 | 38.8 ± 1.9 | 14.4 | 1.59 | 0 de 20 |
| 85 (moderado) | 39.5 ± 0.7 | 14.9 | 1.61 | 0 de 20 |
| 90 | 34.1 ± 2.4 | 16.8 | 1.48 | 0 de 20 |
| 100 | 0 | 74.5 | 0.875 | 20 de 20 |
| 110 | 0 | 86.9 | 0.875 | 20 de 20 |
| 120 (fuerte) | 0 | 95.9 | 0.875 | 20 de 20 |

- Respuesta a la pregunta central: dentro del modelo, la alimentación de las aves no baja de forma gradual. Se mantiene casi igual hasta 85-90 m de oxiclina y cae a cero entre 90 y 100 m. Es un umbral.
- Mecanismo: la anchoveta evita el agua de más de 20 °C (supuesto A6). Las capas de arriba tienen casi la misma temperatura, así que la isoterma de 20 °C pasa de 14 m (oxiclina de 90 m) a 58 m (95 m) y a 76 m (100 m). El cardumen la sigue y sale del alcance del guanay (32 m) y del piquero (10 m).
- Ninguna regla dice "abandonar la caza en El Niño": el colapso sale de la profundidad del cardumen, la vista de las aves y su límite de buceo.
- Tabla comparativa (`resultados/exp4/tabla_escenarios.csv`): normal y moderado son iguales (38-39 capturas por ave); en El Niño fuerte, 0 capturas, la energía baja de 1 a 0.875 en 30 min y el cardumen no se fragmenta (polarización 0.89 contra 0.64).
- Ninguna ave muere en 30 min. Al ritmo de gasto supuesto, sin comer aguantarían ~4 h de vuelo. No se afirma mortalidad: es una comparación dentro del modelo.
- Las capturas suben en dos escalones (~20 y ~40) porque las aves llenan el buche (20 anchovetas), vuelven juntas a la isla, descansan 10 min y salen de nuevo. Es un efecto de los supuestos del buche y del descanso.

### Limitaciones

- La posición del umbral (90-100 m) depende de la temperatura máxima de 20 °C (supuesto A6) y del perfil interpolado. La fase 6 mide cuánto pesa.
- Corridas de 30 min: no hay mortalidad ni ciclo día-noche.

### Criterio de terminado

- Cada nivel tiene 20 réplicas (E1): cumplido.
- Las conclusiones están escritas como comparaciones dentro del modelo: cumplido.

## Fase 6: sensibilidad LHS-PRCC (14/12/2026)

### Decisión

- E2: distribución triangular de ±50 % en torno al valor base (la temperatura máxima usa su rango de 17 a 24 °C, decisión A6). Son 26 parámetros: 25 [supuesto] más uno ficticio que no entra al modelo, como control (Marino et al. 2008). 100 muestras LHS (se pensaron 150 y se bajaron por tiempo; el mínimo para 26 parámetros es ~35). Cada muestra se corre una vez en El Niño moderado (intensidad 0.5, donde el umbral de temperatura está en juego), con 60 aves y 30 min. Salidas: capturas por ave, energía media de las aves (reemplaza a "aves vivas", porque en 30 min no muere ninguna) y polarización del cardumen.

### Hecho

- `codigo/sensibilidad/lhs_prcc.py`: muestreo con `scipy.stats.qmc.LatinHypercube`, distribución triangular por transformada inversa y PRCC propio (rangos, residuos de regresión lineal y correlación de los residuos; p-valor con t de Student). Se comprobó con datos inventados: recupera +0.93 y −0.87 en los parámetros que influyen y ~0 en los que no.
- Resultados en `resultados/lhs_prcc/` (muestras, distribuciones, corridas y `prcc.csv`) y figuras `f06_prcc_final.png` y `f06_prcc_tiempo.png`.
- El entorno se reinició a mitad del análisis. Como las corridas se guardan una por una, se retomó desde la 43 sin repetir nada.

### Resultados (PRCC a los 30 min; significativo con p < 0.01)

| Salida | Parámetros significativos (PRCC) |
|---|---|
| Capturas por ave | temperatura máxima +0.60; escala del cardumen −0.49; velocidad de huida −0.33 |
| Energía media de las aves | escala −0.56; temperatura máxima +0.52; velocidad de huida −0.38; ganancia por presa +0.33; velocidad de buceo del piquero +0.31 |
| Polarización del cardumen | temperatura máxima −0.41; escala −0.40; velocidad de huida −0.30 |

- Control: el parámetro ficticio no es significativo en ninguna salida (PRCC entre −0.15 y −0.03; p > 0.2).
- Los PRCC son estables en el tiempo (de 5 a 30 min), así que el resultado no depende del momento en que se mide.
- La temperatura máxima de la anchoveta (A6) es lo que más controla la alimentación de las aves: con más tolerancia al calor, el cardumen se queda arriba y las aves comen más. Es el mismo mecanismo del umbral de la fase 5, y confirma que la posición de ese umbral depende de este supuesto. Es el parámetro que más conviene buscar en la literatura.
- La escala del cardumen (C3) pesa en contra de las aves: con unidades más grandes la anchoveta nada más rápido en metros por segundo y el cardumen es más grande. La velocidad de huida también protege a la anchoveta. Las dos son las limitaciones de escala anotadas en la fase 4.
- Los parámetros de energía, buche, memoria y detección de las aves no son significativos para las capturas en este escenario.
- 15 de las 100 muestras terminaron sin capturas: son las de temperatura máxima baja, donde incluso el moderado hunde el cardumen.

### Criterio de terminado

- Tabla de PRCC con p-valores para las salidas principales: cumplido (`resultados/lhs_prcc/prcc.csv`, 3 salidas × 26 parámetros × 6 tiempos). La salida "aves vivas" se reemplazó por la energía media (decisión E2).

## Revisión del 15/12/2026 (después de la fase 6)

Ajustes que salieron de revisar las fases 3 a 6. Los experimentos que cambian se corrieron en Google Cloud el 15/12/2026 (`docs/GUIA_GOOGLE_CLOUD.md`; VM `c2d-highcpu-32`, 40 min). Las tablas de las fases 4 a 6 de arriba quedan como registro de la versión anterior; los resultados nuevos están al final de esta sección.

### Cambios en el modelo y en las mediciones

- **Percepción social limitada.** El radio en que un ave ve a otra zambulléndose bajó de 1000 m a 150 m [supuesto]. Con 1000 m, en un volumen de 600 m, cada ave veía todas las zambullidas (información global), lo que contradice la regla de percepción limitada. El radio social entra ahora al LHS-PRCC (27 parámetros con el ficticio).
- **Bandadas medidas por cercanía.** Antes una bandada eran las aves zambulléndose sobre un mismo cardumen, así que su tamaño dependía de que hubiera 3 cardúmenes. Ahora es un grupo de aves que se zambullen a menos de 20 m unas de otras (componentes conexas); un ave sola cuenta como bandada de 1. Es solo una medición: ningún ave la usa para decidir.
- **Capturas por especie.** El experimento 4 guarda las capturas del guanay y del piquero por separado, y `f05_umbral.png` las dibuja; es el contraste de alcance de buceo (32 m frente a 10 m) que estaba en el plan.
- **LHS-PRCC también en año normal** (`--escenario normal`, resultados en `resultados/lhs_prcc_normal/`). En El Niño moderado la superficie está a 19.9 °C, justo en el umbral de 20 °C, así que era de esperar que la temperatura máxima dominara; en año normal se ve qué pesa lejos del umbral.
- Comprobaciones: `verificar_aves.py` tiene 2 nuevas (radio social y bandadas por cercanía), 20 en total; `verificar_cardumen.py` tiene 28 (antes se anotaron 29 por error).
- Menores: se borró la copia vieja `docs/FASE_03_anchoveta_ambiente_y_huida.md` (la vigente está en `docs/proceso/fases/`) y se corrigió el título cortado de `f02_diagrama_fases.png`.

### Qué corre de nuevo

Experimento 3, experimento 4 y los dos LHS-PRCC. Los experimentos 1 y 2 no usan aves y no cambian.

### Cómo presentar el resultado de El Niño

- El colapso de la alimentación entre 90 y 100 m de oxiclina (fase 5) es una comparación dentro del modelo, no una predicción. Su posición la fija el supuesto de 20 °C (decisión A6), que el LHS-PRCC identifica como el parámetro de mayor peso: hay que decirlo así.
- Lo que sí emerge de reglas locales, y conviene destacar ante el profesor: los estados del cardumen y su histéresis (fase 2), la expansión y fragmentación con la huida contagiada (fase 3) y la agregación de aves por realce local (fase 4). Ninguna de esas reglas menciona cardúmenes, huecos ni bandadas.
- La profundidad del cardumen sí es un resultado: sale de evitar el agua cálida, buscar plancton y no cruzar la oxiclina, y coincide con fuentes que no se usaron para ajustar (Weimerskirch et al. 2012; Castillo et al. 2025).

### Defensa de la escala

- **Superindividuos:** cada anchoveta-agente representa 1000 anchovetas (Scheffer et al. 1995). Es la técnica estándar cuando no se pueden simular millones de peces; con muchos individuos por agente la dinámica puede cambiar (Parry y Evans 2008), y se reconoce como limitación.
- **1 unidad de Couzin = 1 m:** la regla de Couzin no tiene unidades. Con 14 cm por unidad el cardumen medía 2-3 m y las aves lo agotaban en minutos; con 1 m mide 10-20 m y se ve desde el aire.
- **Velocidad:** por esa misma escala la anchoveta nada a 3 m/s (huye a 4.5 m/s), más rápido que una real. Lo que importa para el modelo es la relación entre velocidades (las aves bucean a 5-8 m/s, más rápido que la huida), no el valor absoluto. El LHS-PRCC incluye la escala y la velocidad de huida, y las dos salen significativas: el resultado depende de ellas y así se dice.
- **Volumen comprimido:** 600 m en horizontal en lugar de los ~20 km reales de forrajeo. Por eso las aves encuentran cardúmenes en ~2 minutos incluso sin realce, y el beneficio del realce es menor que en el mar abierto.

### Resultados nuevos (Google Cloud, 15/12/2026)

**Experimento 3, realce local** (30 réplicas por caso; Mann-Whitney unilateral). Con radio social de 150 m el realce sigue ayudando en todos los tamaños, aunque menos que con 1000 m:

| Aves | Minuto del primer hallazgo (sin → con realce) | Bandada media (sin → con) | Capturas por ave (sin → con) |
|---|---|---|---|
| 10 | 1.99 → 1.28 (p = 4e-05) | 1.15 → 1.35 (p = 1e-07) | 18.1 → 19.5 (p = 8e-04) |
| 50 | 1.76 → 0.94 (p = 1e-10) | 1.77 → 2.29 (p = 8e-10) | 18.7 → 19.2 (p = 2e-03) |
| 150 | 1.84 → 1.07 (p = 8e-10) | 3.21 → 4.41 (p = 2e-09) | 17.9 → 18.8 (p = 3e-06) |

Las bandadas se miden ahora por cercanía (aves a menos de 20 m), así que son mucho más chicas que las de antes (48 aves con 150 aves), que contaban todas las aves sobre un mismo cardumen: las dos cifras no se comparan entre sí. La agregación sigue siendo emergente y significativa.

**Experimento 4, barrido de El Niño** (20 réplicas por nivel). El umbral no se mueve: las capturas se mantienen en ~39 por ave hasta 85 m de oxiclina, bajan a 34 a 90 m y caen a 0 desde 100 m, cuando el cardumen baja a 75-96 m. Por especie, a 90 m el piquero cae primero (29.4 capturas frente a 36.8 del guanay): el cardumen baja a 17 m, fuera de los 10 m de buceo del piquero en parte del tiempo, pero dentro de los 32 m del guanay. Es el contraste de alcance de buceo esperado, aunque la ventana es estrecha (un solo nivel).

**LHS-PRCC** (100 muestras, 27 parámetros, a los 30 min; significativo con p < 0.01; el ficticio queda en |PRCC| ≤ 0.21):

| Salida | El Niño moderado | Año normal |
|---|---|---|
| Capturas por ave | temperatura máxima +0.71, escala −0.43, velocidad de huida −0.36 | velocidad de buceo del guanay +0.64, escala −0.61, velocidad de huida −0.56, capacidad del buche +0.43 |
| Energía media | temperatura máxima +0.62, escala −0.44, velocidad de huida −0.38, gasto de buceo −0.31, memoria del ave −0.30 | escala −0.59, velocidad de buceo del guanay +0.58, velocidad de huida −0.54, ganancia por pez +0.47 |
| Polarización | velocidad de huida −0.48, escala −0.43, velocidad de buceo del guanay +0.40, temperatura máxima −0.30 | escala −0.57, velocidad de buceo del guanay +0.50, memoria de amenaza −0.34, velocidad de huida −0.32, radio de captura +0.30 |

- En El Niño moderado manda la temperatura máxima (supuesto A6), como antes (+0.60 → +0.71). En año normal deja de ser significativa: lejos del umbral, lo que pesa es la carrera entre el buceo del ave y la huida del pez, y la escala del cardumen. Es el resultado que justifica correr los dos escenarios.
- El radio social no es significativo en ninguna salida ni escenario (|PRCC| ≤ 0.21): con 150 m, los resultados no dependen de su valor exacto dentro de ±50 %.
- La escala y la velocidad de huida son significativas en los dos escenarios; se reconoce en la defensa de la escala.

Figuras: `f04_realce_local`, `f04_escenarios`, `f05_umbral` (con guanay y piquero), `f05_series_escenarios`, `f06_prcc_final`, `f06_prcc_tiempo` y las nuevas `f06_prcc_final_normal` y `f06_prcc_tiempo_normal`.

## Fase 7: visor 3D (15/12/2026)

### Decisiones

- G2: el profesor sí pide artículo, con figuras. Antes de escribirlo, el equipo prueba el modelo en el visor.
- G4: la paleta y el flujo de Canva quedan para el final.
- El criterio de la fase 7 se ajustó al modelo final: 3 cardúmenes de 100 anchovetas-agente (regla métrica) y 60 aves, en lugar de las 1 000-1 500 anchovetas de la prueba 01 con la regla topológica.
- V2: botones dibujados con pygame. Se hizo una previa con Dear ImGui (imgui-bundle) solo para comparar; queda fuera del repositorio.
- V3: para la velocidad, primero se optimiza el código sin cambiar resultados. El modo reproducción (corrida larga calculada en la nube y reproducida en el visor) y la mezcla de los dos quedan anotados en `DECISIONES_PENDIENTES.md`, sin hacerse.
- V4: el mismo color para todos los cardúmenes; el color indica el estado de cada anchoveta.

### Hecho

- `codigo/visor/visor.py`:
  - zonas del agua como bloques: agua más caliente que 20 °C (naranja, solo cuando existe) y agua sin oxígeno bajo la oxiclina (rojo); entre los dos queda la franja habitable;
  - isla con regla de buceo (10 m del piquero y 32 m del guanay) y etiquetas de los límites;
  - anchovetas como flechas y aves como puntos, con color por estado; halo alrededor de cada grupo de anchovetas, con una línea vertical que marca su profundidad;
  - estela de las aves (sus últimos ~10 s) y una línea de cada ave que recluta hacia el ave zambulléndose que sigue (la regla de realce local, solo dibujada);
  - color del cielo según la hora;
  - panel lateral con botones (pausa, reinicio, +5 min, velocidad x1-x64, escenario, deslizador de intensidad de El Niño de 0 a 1, hora de inicio 07:00 o 17:45, realce local, contagio, cámara, capas y captura) y cuatro gráficas en el tiempo (profundidad del cardumen con los límites de buceo, la isoterma y la oxiclina; capturas por especie; energía media; polarización);
  - ventana que se maximiza, se estira y pasa a pantalla completa (F11); `--pantalla` elige el monitor.
- La hora de inicio se cambia solo dentro del proceso del visor; el modelo no cambia.
- Optimización del modelo sin cambiar resultados: la percepción de amenazas y la elección de estados de la anchoveta van vectorizadas, el contagio recorre listas de Python y algunas normas y recortes usan operaciones equivalentes con menos costo por llamada. El estado final de tres corridas de prueba (3000 pasos, dos escenarios, 60 y 150 aves) es idéntico bit a bit antes y después, y las tres verificaciones pasan. Tiempo por paso con 60 aves: de 6.8 a 4.9 ms; con 150 aves, de 10.7 a 7.9 ms.
- Capturas en `figuras/visor/` (semilla 1): `f07_normal_volumen.png` y `f07_normal_grupo.png` (5 min), `f07_nino_fuerte_lateral.png` (5 min) y `f07_nino_fuerte_anochecer.png` (inicio a las 17:45, 25 min). Eran del panel de pygame y no se subieron; las capturas finales del visor se toman en la fase 9.

### Criterio de terminado

- 32-42 cuadros por segundo en la laptop (i5-13420H, segundo monitor) con 60 aves y 3 cardúmenes de 100, a 1 paso por cuadro, en el escenario normal y en El Niño fuerte: cumplido (≥ 25). A x16 avanza ~15 veces más rápido que el tiempo real.

### Lo que se ve

- Año normal: el cardumen está a ~13 m, dentro del alcance de las dos aves; la mayoría de las aves se zambulle y aparecen bandadas.
- El Niño, intensidad 0.70: el agua está a más de 20 °C hasta los 72 m y el cardumen se queda justo debajo; las aves no capturan nada.
- El Niño fuerte desde las 17:45: de día el cardumen está a ~96 m; a las 18:00 las aves vuelven a la isla y el cardumen sube a ~14 m (Castillo et al. 2025 describen la subida nocturna).

### Observación sobre la energía de las aves

- No se encontró cuánto aguantan sin comer el guanay ni el piquero. Para el cormorán grande en el Ártico se estimó que sus reservas alcanzaban para unos 3 días al final del invierno (Grémillet et al. 2005, J. Exp. Biol., doi:10.1242/jeb.01884) [por verificar en el texto completo]. El gasto supuesto del modelo (muerte tras ~4 h de vuelo sin comer, decisión A2) es mucho más rápido que eso. Como las corridas duran 30 min y no se afirma mortalidad, no cambia los resultados, pero hay que decirlo así.

## Visor: segunda ronda (15/12/2026)

### Decisiones

- A8: las aves se evalúan con corridas de 30 min y la energía como indicador; no se usa un modelo en dos escalas, porque en El Niño fuerte el día de muerte saldría solo de las reservas y el gasto supuestos.
- V5: El Niño se cambia en vivo, sin reiniciar, de forma gradual (0.005 de intensidad por paso; de normal a fuerte en 20 s simulados). El Niño real se instala en meses: el cambio en vivo es solo para la demostración, y los experimentos siguen con escenarios fijos.
- V6: clic sobre un halo o un ave para seguirlo con la cámara; el botón "Vista general" vuelve a la vista del inicio.

### Hecho

- `ambiente.py`: método `cambiar_intensidad`, que mueve la oxiclina, interpola la temperatura y recorta el plancton al nuevo hábitat (las celdas nuevas vuelven a crecer con la recuperación normal). Con intensidad 0, 0.5 y 1 da la misma oxiclina, temperatura (diferencia < 4·10⁻¹⁵ °C) y plancton que los escenarios fijos. Las corridas que no lo llaman no cambian: las tres corridas de referencia siguen idénticas bit a bit y las tres verificaciones pasan.
- `visor.py`:
  - bloque celeste de agua apta (fría y con oxígeno), entre el agua caliente (o la superficie) y la oxiclina;
  - reloj de agujas arriba al centro, con la hora y si es de día o de noche;
  - escenario y deslizador de El Niño en vivo; cada cambio queda marcado con una línea vertical morada en las gráficas;
  - seguimiento por clic de un grupo de anchovetas (se busca en cada cuadro el halo más cercano a su centro anterior, porque el grupo se divide y se junta) o de un ave; anillo amarillo sobre lo que se sigue y cámara que se mueve sin saltos;
  - gráficas con números en el eje vertical; al pasar el mouse muestran una lectura con el minuto, la hora, el valor y qué significa; la lectura queda fija aunque la gráfica siga avanzando, y cambia cuando el mouse se mueve;
  - ayuda breve al pasar el mouse por los botones (realce local, contagio, horas de inicio, capas, vista general y +5 min).
- La previa con Dear ImGui tiene los mismos cambios (fuera del repositorio).

### Grupos de anchovetas: ¿es realista que se dividan y se junten?

- Los halos unen anchovetas-agente a menos de 5 m; no son los 3 cardúmenes del modelo. Los grupos se dividen con los ataques (huida contagiada) y se vuelven a juntar por la atracción de Couzin. Nada en las reglas habla de grupos: es emergente.
- Es coherente con lo observado. En la anchoveta, los cardúmenes miden de metros a decenas de metros y se agrupan en conjuntos de cardúmenes de escala kilométrica (Bertrand et al. 2008, Prog. Oceanogr. 79: 264-277) [resumen verificado]. Handegard et al. (2012) vieron con sonar que los ataques en grupo fragmentan el cardumen, y Weber et al. (2014) observaron con ecosonda multihaz un grupo de peces que se dividió y se volvió a unir [resumen verificado].
- Escala: un cardumen de 100 agentes representa 100 000 anchovetas (superindividuos de 1000, decisión C3) y mide 10-20 m, dentro del rango de un cardumen real. Los 3 cardúmenes juntos (300 000 anchovetas en 600 × 600 m) equivalen a un pequeño conjunto de cardúmenes.
- Limitación (supuesto de A7): los agentes de cardúmenes distintos no se ven entre sí, así que dos grupos de cardúmenes distintos se cruzan sin unirse. Dentro de un mismo cardumen sí se unen.

## Visor: tercera ronda (15/12/2026)

### Decisiones

- V7: botones para saltar en el tiempo (+30 min, +1 h, +3 h, +6 h) en un apartado propio, separado de "+5 min", porque hacen cosas distintas: "+5 min" simula cada paso y el salto no simula.
- V8: al reiniciar el visor, el cardumen aparece donde lo dejarían las reglas y no siempre a 7 m.

### Hecho

- `ambiente.py`:
  - `profundidad_isoterma`: la función pasó del visor al ambiente;
  - `desfase` del reloj y `saltar(segundos)`: adelanta la hora y recupera el plancton con la solución exacta de dP/dt = r (K - P).
- `simulacion.py`:
  - `profundidad_habitable`: de día con agua más caliente que 20 °C arriba, 5 m bajo la isoterma, sin bajar de 12 m sobre la oxiclina; de noche o sin agua caliente, 7 m (Weimerskirch et al. 2012) [derivado de las reglas]. En El Niño fuerte de día da 101 m, y el cardumen queda cerca de 99 m al minuto, sin el descenso inicial desde 7 m;
  - opción `inicio_habitable` (falsa por defecto);
  - `Simulacion.saltar`: además del ambiente, vence las memorias (huida de la anchoveta, recuerdo y descanso de las aves). Posiciones, energía y capturas no cambian.
- Las tres corridas de referencia siguen idénticas bit a bit y las tres verificaciones pasan: los experimentos no usan nada de esto.
- `visor.py`:
  - de noche, el agua más caliente que 20 °C se marca solo con su borde, y la columna sobre la oxiclina se ve apta; la leyenda y las etiquetas dicen "de noche no lo evita";
  - los saltos quedan marcados en las gráficas con una línea blanca; el eje sigue en minutos simulados y el estado muestra las horas saltadas;
  - el reloj baja debajo del texto de estado cuando la ventana es angosta.
- Prueba: El Niño fuerte desde las 07:00, salto de +12 h a las 19:00. En 2 min simulados las 60 aves vuelven a la isla y el cardumen sube de ~100 a 13 m.

### Agua caliente de noche

- En el modelo, el perfil de temperatura no cambia entre el día y la noche: es el de las botellas IMARPE de un día y la climatología. Lo que cambia de noche es la conducta: la anchoveta no evita el agua caliente (Castillo et al. 2025; parámetro `evita_calor_de_noche`). El ciclo diario de temperatura del mar afecta sobre todo a los primeros metros [por verificar].

## Visor: paneles con Dear ImGui (15/12/2026)

### Decisión

- V2 cambia: tras probar los dos paneles, el equipo eligió Dear ImGui (imgui-bundle 1.93.101, con ImPlot para las gráficas). Entra a `requirements.txt`; el panel de pygame se retira.

### Hecho

- `visor.py`: la escena 3D sigue con pygame y PyOpenGL; todos los textos y paneles pasan a ImGui:
  - tema oscuro con acento celeste y letra Roboto (incluida en imgui-bundle);
  - panel de estado arriba a la izquierda, sin repetir lo que ya está en los controles (oxiclina, reglas, velocidad);
  - reloj arriba al centro con los saltos en el tiempo;
  - leyenda plegable abajo a la izquierda, con barras que cambian durante la simulación: fracción de anchovetas y de aves en cada estado, y fracción de anchovetas en cada zona del agua, con su profundidad, temperatura y oxígeno;
  - panel derecho con botones agrupados, el estado activo resaltado y las gráficas en pestañas (todas juntas o una sola más grande).
- El oxígeno de la leyenda es el del modelo: sobre la oxiclina, al menos 0.8 mL/L; debajo, menos (umbral de Bertrand et al. 2010). No se muestra un perfil de oxígeno medido, porque las botellas IMARPE ponen el umbral a 84 m en 1996 y el modelo usa 50 m (decisión D1).
- 54-57 cuadros por segundo en el segundo monitor, a x1 (antes 32-37): ya no se copia una imagen del panel en cada cuadro.
- Rediseño (15/12/2026): el estado y la leyenda pasan a una columna fija a la izquierda, que se puede ocultar, y la escena 3D se dibuja entre la columna y el panel derecho, así ningún panel la tapa. Secciones plegables en los dos lados, íconos de Font Awesome (incluidos en imgui-bundle) y las cuatro gráficas una debajo de otra con barra de desplazamiento. ~36 cuadros por segundo a 1600 × 900 en la pantalla principal.
- Revisado a pedido del equipo: con El Niño de día el cardumen oscila en el borde de los 20 °C (supuesto A6) y no baja a la zona sin oxígeno. Es lo que dicen las reglas: la anchoveta solo baja mientras el agua pasa de 20 °C y la oxiclina la empuja hacia arriba. Medido a intensidad 0.75 y 1: 57 % del tiempo en PROFUNDIZAR y 43 % en NADAR, profundidad media a 0.3 m de la isoterma, y el pez más hondo 16-23 m sobre la oxiclina.

## Margen térmico y aprendizaje entre viajes (15/12/2026)

### Decisiones

- A9: la anchoveta empieza a evitar el agua 1 °C antes de su máximo (`anticipacion_temperatura`, [supuesto], rango 0-2 °C en el LHS-PRCC). El peso hacia abajo crece de 0 en 19 °C a 1 en 21 °C. Con 0 se recupera la regla anterior.
- A10: cada especie elige el rumbo de salida con su propia regla (Weimerskirch et al. 2010, PLoS ONE 5: e9928):
  - guanay: la balsa de la colonia guarda el rumbo de cada guanay que volvió con peces durante `memoria_balsa` = 30 min [supuesto]; al salir toma el promedio circular de esos rumbos, con un desvío de hasta ±0.35 rad [supuesto], y vuela en esa dirección hasta ver peces o llegar al borde;
  - piquero: guarda el sitio de su último viaje con peces y vuelve a él al salir; lo olvida tras un viaje sin peces ("gana-se-queda, pierde-cambia", [supuesto]).
  - Con `aprendizaje=False` las aves salen al azar, como antes. Cada viaje queda registrado en `Aves.viajes` (salida, llegada, capturas, segundos hasta la primera zambullida y regla usada).
- A11 (abierta): en El Niño las aves no llenan el buche y no vuelven a la isla en el día, así que no hay viajes de los que aprender.

### Pruebas cortas (2 h simuladas, 60 aves, una corrida por caso, en la laptop)

| Caso | Capturas por guanay (sin / con) | Capturas por piquero (sin / con) | Viajes terminados (sin / con) |
|---|---|---|---|
| Año normal, semilla 1 | 128.8 / 137.8 | 131.2 / 159.4 | 374 / 426 |
| Año normal, semilla 2 | 131.3 / 126.1 | 153.2 / 153.5 | 390 / 388 |
| El Niño moderado, semilla 1 | 4.9 / 4.9 | 1.8 / 1.8 | 0 / 0 |

- En año normal no hay un efecto claro: todas las salidas encuentran peces en ~20-45 s, así que aprender el rumbo casi no ahorra búsqueda. Con dos semillas, la diferencia cambia de signo.
- En El Niño moderado ningún ave terminó un viaje, por A11.
- Margen térmico (10 min simulados, después de 2 min): con intensidad 0.75, la fracción de anchovetas sobre 20 °C bajó de 0.57 a 0.00 y la profundidad media pasó de 78.6 a 89.8 m (isoterma de 20 °C a 78.7 m, oxiclina a 102 m). Con intensidad 1, de 95.9 a 108.2 m (oxiclina a 120 m). El vaivén de ±2 m de la profundidad media sigue: es el movimiento del propio cardumen.
- Estos cambios alteran los resultados: los experimentos 3 y 4 y los dos LHS-PRCC de la nube se hicieron con el modelo anterior y deben repetirse (en Google Cloud, consultando antes).
- Visor: botón "Aprendizaje" en Reglas, línea azul con el rumbo de la balsa y puntos verdes en los sitios que recuerdan los piqueros, con su leyenda.

## Visor: formas por especie y preparación de los modelos de Blender (15/12/2026)

- Cada especie tiene su forma (`codigo/visor/formas.py`): guanay como esfera (80 caras) y piquero como octaedro alargado hacia su rumbo. Las dos van sombreadas y con el color del estado, dibujadas 8 veces más grandes que en la realidad (`ESCALA_AVE`). Al zambullirse se inclinan hacia abajo.
- Panel "Nuestros agentes" en la columna izquierda: la anchoveta, el guanay y el piquero girando, con su nombre científico, cuántos agentes hay y su regla principal.
- Lector de `.obj` de Blender, con colores del `.mtl` y poses opcionales de buceo y posado. Si hay un modelo, reemplaza a la forma simple en la escena y en el panel, y el estado se marca con un punto sobre el ave. Probado con un `.obj` de prueba. Guía en `docs/proceso/GUIA_BLENDER.md`, con tres opciones por especie; se recomienda la de vuelo y buceo.
- Los nombres de la regla de buceo y de los límites del agua ya no se encuentran entre sí (por ejemplo "guanay 32 m" y "20 °C a 38 m").
- ~33 cuadros por segundo a 1600 × 900.
- Paneles más limpios: sin el contador de cuadros por segundo en la columna izquierda, el detalle de cada zona del agua aparece al pasar el mouse, y Simulación, Reglas y Vista empiezan plegadas en el panel derecho.
- Previas de los modelos para elegir: 3 estilos (facetado, suave, origami) × 3 poses (vuelo, buceo, posado) por especie, armadas por código y renderizadas en Blender 5.3. Quedan como material de trabajo, fuera del repositorio.
- Elegido el estilo facetado para las aves (15/12/2026). `codigo/visor/modelos/generar_modelos.py` arma los 6 modelos (guanay y piquero en vuelo, buceo y posado, ~280 triángulos cada uno), que se pueden abrir y retocar en Blender. En el visor se dibujan 12 veces más grandes que en la realidad y un poco más claros, porque el plumaje del guanay es casi negro. Su estado va en un punto de color sobre cada ave. ~30 cuadros por segundo a 1600 × 900.

### Visor: reloj, cámara y ventana del guanay (15/12/2026)

- El reloj se pliega con el botón de su esquina y deja solo la hora. La cámara se desplaza con clic derecho arrastrando o con las flechas; Inicio la devuelve al centro.
- El deslizador de El Niño muestra el número fuera de la barra y avanza de a 0.025 (antes de a 0.05, que no dejaba llegar a la ventana del guanay).
- Ventana del guanay. Se buscó la intensidad en que el guanay come y el piquero no. Depende de dónde queda el agua de 19 °C (la que el cardumen evita por el margen térmico, A9), que baja de golpe entre 0.40 (2 m) y 0.50 (52 m). Corridas de 30 min de día, 60 aves, semillas 1 a 4 (capturas medias por ave):

| Intensidad | Profundidad media del cardumen | Guanay | Piquero |
|---|---|---|---|
| 0 (normal) | 14-15 m | 38 | 38-40 |
| 0.45 | 16 m | 32-39 | 32-35 |
| 0.465 | 24-26 m | 24-26 | 8-13 |
| 0.47 | 27-30 m | 20-22 | 7-13 |
| 0.475 | 30-35 m | 18-20 | 2-7 |
| 0.48 | 36-39 m | 7-8 | 3-4 |

  Se eligió 0.475 para el botón "Ventana del guanay": el cardumen queda a ~32 m, el límite de buceo del guanay (32 m), fuera del alcance del piquero (10 m). Weimerskirch et al. (2012) ya advierte que la diferencia entre especies crece cuando la anchoveta es poco accesible, en especial en años El Niño. La ventana es estrecha por cómo está armado el perfil de temperatura interpolado: es un resultado del modelo, no una medición.
- Mapa del área de estudio: recorte de ETOPO 2022 (NOAA) en datos/crudos/etopo2022 y coordenada de la isla de UNESCO (ver FUENTES). Hallazgo: el fondo real alrededor de Pescadores está a ~50 m y casi todo el radio de 20 km tiene menos de 100 m, mientras que la caja del modelo tiene 250 m de agua (para contener la ZMO de 2023). Previas del mapa en estudio (2D regional, 3D regional y escena local), por elegir.

### Fondo real y salida de la anchoveta (15/12/2026; decisiones A12 y A13)

- Revisión del área de estudio con ETOPO 2022: dentro del radio de forrajeo de 20 km de Isla Pescadores el fondo tiene una mediana de 61 m (percentiles 10, 25, 75 y 90: 30, 45, 87 y 100 m). Cerca de la isla ETOPO repite valores exactos (-30, -50, -100 m), señal de que interpola isóbatas de cartas náuticas: sirve como orden de magnitud. El fondo de la caja pasa de 250 m a 61 m.
- Piso del cardumen: la oxiclina o, si está más honda que el fondo (desde una intensidad de ~0.3), el fondo. En El Niño la caja no tiene agua sin oxígeno (Levin et al. 2002; Arntz et al. 2006).
- Regla nueva de la anchoveta (estado EMIGRAR): cuenta las horas de luz en agua sobre 20 °C pegada al piso; a las 12 h nada hacia la costa y sale por el borde de la isla. Vuelve cuando hay una capa apta de al menos 10 m, un cardumen cada 5 min. Los saltos en el tiempo aplican la misma regla. Pruebas nuevas en verificar_ambiente.py (piso y plancton hasta el fondo) y verificar_cardumen.py (salida y regreso); todas pasan.
- Resultados en 30 min de día, 60 aves (capturas medias por ave):

| Intensidad | Profundidad media del cardumen | Guanay | Piquero |
|---|---|---|---|
| 0 (normal) | 14-15 m | 38 | 38-40 (igual que con 250 m) |
| 0.475 (ventana del guanay) | 32-33 m | 19.5-19.6 | 4.7-11 |
| 0.5 (moderado) | 47-48 m | 1.0-1.2 | 0.2 |
| 0.7 | 60 m (en el fondo) | 0 | 0 |
| 1 (fuerte) | 59 m (en el fondo) | 0 | 0 |

- Con El Niño fuerte y saltos en el tiempo, los 300 000 peces salen hacia la costa tras ~1 día; al volver a año normal entran los tres cardúmenes en 10 min.
- El fondo entra al LHS-PRCC (30-100 m). La tolerancia y el regreso no, porque en 30 min no se alcanza un día de luz.
- Quedan desactualizados: experimentos 3 y 4 (moderado y fuerte), barrido de la fase 5 y los dos LHS-PRCC. Hay que repetirlos en Google Cloud (consultar antes).
- Visor: el fondo marino se dibuja, la zona sin oxígeno solo aparece si la oxiclina queda sobre el fondo, color violeta para EMIGRAR y "Se fueron a la costa" en el estado.

### Visor: migración a la costa, agua evitada y arena (15/12/2026)

- Botón "Migración a la costa" en la sección de El Niño: pasa a El Niño fuerte si queda agua apta y salta en el tiempo, sin simular, hasta que a la primera anchoveta le faltan 10 s de luz en el fondo para irse (`Simulacion.segundos_hasta_la_salida`, búsqueda por bisección). Las horas de luz de un salto ahora se calculan exactas (`Ambiente.segundos_de_luz`), sin muestrear por minuto. Desde las 7:00 el salto es de ~24 h; la primera anchoveta emigra ~23 s después (los 10 s más el descenso al fondo).
- El bloque naranja marca el agua que la anchoveta evita de día: 19 °C o más (20 °C menos 1 °C de anticipación, A9). Antes marcaba 20 °C y no se veía en la ventana del guanay (0.475), donde el agua de 19 °C baja a ~34 m y la de 20 °C no existe.
- Bloque sin oxígeno más opaco (se perdía sobre el fondo) y granos de arena en el fondo, solo como textura.
- Revisión de un caso visto en el visor (año normal, semilla 1, minuto 13-15): un ave sigue zambulléndose sobre una sola anchoveta-agente. Es un superindividuo de ~960 peces que quedó a ~200 m de su cardumen, a 36-43 m; cada captura se lleva un pez de los 1000, así que el agente sigue ahí. El guanay lo alcanza solo cuando sube de 32 m. Los piqueros siguen a los guanayes que se zambullen (realce local) pero no ven al pez (bucean hasta 10 m) y se quedan en RECLUTAR varios minutos. Sin cambios en el modelo: queda para decidir si un agente que pierde a su cardumen debe volver a él y si el reclutamiento tiene un límite de tiempo.
- En la ventana del guanay parte del cardumen sube sobre los 34 m: la columna está casi pareja (19.66 °C en la superficie, 19.00 °C a 34 m) y el empuje hacia abajo crece con los grados sobre 19 °C, así que es débil. En 15 min, 45 % está bajo 34 m y los que están arriba quedan en promedio a 19.14 °C (máximo 19.64 °C), siempre bajo los 20 °C que tolera. Con el empuje completo ya a 20 °C (margen_temperatura = 0) casi no cambia (66 % contra 67 % sobre el borde). Se deja así.

### Segunda ronda en Google Cloud (15/12/2026)

Repetidos en la VM `guanayes` (c2d-highcpu-32 spot, 35 min) los experimentos que dependen del ambiente y de las aves, con el modelo actual: fondo real de 61 m (A12), salida hacia la costa (A13), margen térmico (A9) y aprendizaje entre viajes (A10). Se agregó el experimento 2 a `nube/correr_todo.sh`. El experimento 1 (espacio abierto) no cambia. La primera ronda queda como evidencia en `NO-GITHUB/nube_ronda1/` y en `~/ronda1/` de la VM; el registro de las dos rondas está en `resultados/corridas_nube.log`. La VM quedó apagada, no borrada.

Barrido de El Niño (experimento 4; 60 aves, 30 min de día, 20 réplicas; capturas medias por ave):

| Intensidad | Ronda 1 | Ronda 2 | Profundidad media ronda 2 |
|---|---|---|---|
| 0 (normal) | 39.0 | 39.3 | 14 m |
| 0.429 | 38.7 | 38.6 | 15 m |
| 0.5 (moderado) | 38.9 | 1.1 | 48 m |
| 0.571 | 34.3 | 0 | 60 m |
| 0.714 a 1 | 0 | 0 | 59-60 m (en el fondo; antes 74-96 m) |

- El colapso de la alimentación sigue siendo un umbral, pero se adelantó: ahora ocurre entre 0.43 y 0.5 (antes entre 0.57 y 0.71). La causa es la anticipación de 1 °C (A9): en 0.5 el agua de 19 °C ya baja a ~52 m, aunque no haya agua de 20 °C. Con el fondo de 61 m el cardumen de El Niño fuerte queda pegado al fondo (59 m) en lugar de bajar a 96 m.
- Experimento 2, profundidad sin depredador (30 réplicas): de día, normal 16.9 m, moderado 47.2 m (antes 18.2) y fuerte 59.1 m (antes 96.0); de noche los tres suben a 16-18 m.
- Experimento 2, ataque de prueba (año normal): desde arriba, la huida contagiada sigue reduciendo las capturas (18.2 contra 12.4, p = 1e-11); en el ataque lateral la diferencia (11.8 contra 11.3) ya no es significativa (p = 0.12; antes 0.014).
- Experimento 3, año normal: idéntico a la ronda 1 (18.75 capturas por ave). El Niño moderado: 0.7 capturas por ave (antes 19.3) y bandadas medias de 6.4 aves.
- LHS-PRCC en El Niño moderado (100 muestras, 31 parámetros, a los 30 min): capturas por ave con temperatura máxima +0.89, anticipación −0.59, velocidad de huida −0.40, capacidad del buche +0.38 y velocidad de buceo del guanay +0.36. El fondo (30-100 m) no es significativo.
- LHS-PRCC en año normal: capturas por ave con escala −0.61, velocidad de huida −0.50, velocidad de buceo del guanay +0.48, capacidad del buche +0.36 y descanso en la isla −0.31. El fondo tampoco es significativo.
- Figuras regeneradas: f03, f04, f05 y f06.

## Fase 8: autómatas y descripción del modelo (16/12/2026)

### Hecho

- Diagramas en blanco y negro de los autómatas de la anchoveta y de las aves (guanay y piquero comparten el autómata), con la notación de Segovia-Juárez et al. (2004, Fig. 4): estados en círculos, estado final con doble círculo, flechas con la condición, entidades del ambiente en rectángulos punteados y grupos de estados en rectángulos de trazos. Salen del código actual (`codigo/automatas/dibujar_automatas.py` → `figuras/automatas/`); el borrador del 13/12/2026 no se usó.
- `docs/AUTOMATAS.md`: definición M = (Q, Σ, δ, q0, F) de cada autómata, entradas con su cálculo en el código, tablas de transición, variables de memoria, acción de cada estado (Moore), diferencias entre especies y cómo se conectan los dos autómatas.
- Comprobación contra el modelo (`codigo/automatas/verificar_automatas.py`, ~5 min): corre año normal, El Niño fuerte con salida hacia la costa y regreso, y la ventana del guanay; los 22 tipos de cambio de estado observados son flechas de los diagramas.
- `docs/DESCRIPCION_MODELO.md`: descripción con el protocolo ODD (Grimm et al. 2020): propósito y patrones, entidades y escalas, orden de ejecución, conceptos de diseño, inicialización, datos de entrada y submodelos.
- `docs/PARAMETROS.md`: tabla final de 81 parámetros con su origen (17 de fuente, 4 derivados y 60 supuestos; 30 entran al LHS-PRCC con su rango), generada desde `parametros.py` con `codigo/automatas/tabla_parametros.py`. Para que cada parámetro tenga su marca, en `parametros.py` se agregaron marcas en los comentarios de la oxiclina de cada escenario y de la energía de las aves (no cambia ningún valor; las tres comprobaciones del modelo pasan).

### Autómatas más simples, uno por especie (16/12/2026)

- Los diagramas se rehicieron al estilo de la Fig. 4 de Segovia-Juárez et al. (2004): en cada flecha va el nombre corto del proceso ("Ataque", "Agua cálida", "Ve peces a ≤ 32 m", "Sigue la balsa") en vez de la fórmula lógica, sin bucles, sin recuadro de leyenda y con pocos recuadros de entidades. Las condiciones exactas quedan en las tablas de `../AUTOMATAS.md`.
- Ahora son tres: anchoveta, guanay y piquero. El guanay y el piquero tienen los mismos estados porque en el código son la misma clase (`Aves`); sus diagramas cambian en el alcance de buceo, el tiempo bajo el agua y la regla de salida.
- La comprobación acepta una flecha o dos seguidas en el mismo paso (por ejemplo, Huir → Nadar → Comer al olvidar la amenaza).

## Fase 9: notebooks, capturas, artículo y README (16/12/2026)

- Notebooks en `notebook/`: el completo recorre el ambiente, los tres autómatas, la regla de la anchoveta escrita con un `if` por condición (coincide con la del modelo en las 300 anchovetas), tres simulaciones en vivo de 5 minutos y los resultados de los experimentos 1-4 y del LHS-PRCC; el práctico deja solo los autómatas, las tres simulaciones, el barrido y el PRCC. Cada uno tarda alrededor de un minuto.
- Simulaciones en vivo (semilla 1, 60 aves, 5 min desde las 7:00):

| Caso | Profundidad media | Capturas por guanay | Capturas por piquero |
|---|---|---|---|
| Año normal | 12.6 m | 7.97 | 14.75 |
| Ventana del guanay (0.475) | 33.8 m | 3.00 | 0.55 |
| El Niño fuerte | 58.9 m | 0.00 | 0.00 |

- Capturas `figuras/visor/f07_*` con el panel actual. Se agregó la opción `--migracion` al visor (hace lo mismo que el botón) para poder capturar la salida hacia la costa.
- Artículo en `articulo/` (elsarticle, 11 páginas): introducción, métodos (ambiente, agentes, experimentos), resultados, discusión y conclusiones. No usa las fuentes de mortandad de aves de `../FUENTES.txt` porque siguen POR VERIFICAR; la mortandad se menciona solo como limitación, sin cifras.
- README con la sección de resultados principales.


## Revisión del modelo y tercera ronda en la nube (17/12/2026)

Revisión a partir de las observaciones de Bianca:

- Vaivén vertical: sin límite de inclinación, el cardumen subía y bajaba unos 20 m cada ~45 s entre la superficie y la oxiclina, incluso sin aves. Se agregó `inclinacion_maxima` = 30° [supuesto] en `CARDUMEN` y la función `limitar_inclinacion` en `anchoveta.py` (solo en el modelo con ambiente; el experimento 1 en espacio abierto no la usa). El parámetro entra al LHS-PRCC con rango 10-45°. Ahora son 82 parámetros: 17 de fuente, 4 derivados y 61 supuestos, de los cuales 31 entran al LHS-PRCC.
- El barrido del experimento 4 incluye la intensidad 0.475 (oxiclina 83.25 m, "Ventana del guanay"), para dar esa cifra con réplicas en lugar de una sola corrida de 5 minutos.
- `f05_umbral`: etiqueta del eje x completa y línea del fondo marino (61 m).
- `verificar_ambiente.py` funciona sin la climatología WOA23: avisa cómo descargarla y omite esa curva.
- Artículo: la discusión pone la emergencia como resultado principal y el umbral como resultado cualitativo cuya posición depende del supuesto de 20 °C; nueva lista de limitaciones (superindividuos, escala 1 unidad = 1 m y 3 m/s, inclinación máxima, escalas de espacio y tiempo, modelo caótico).
- Notebooks: nota de que las corridas cortas varían algo entre computadoras; conclusiones con las cifras de réplicas.

Tercera ronda en Google Cloud (18/12/2026 00:37-01:15 hora de la VM, 38 min; experimentos 2, 3, 4 y los dos LHS-PRCC). La ronda 2 quedó en `~/ronda2/` de la VM y en `NO-GITHUB/nube_ronda2/`. La VM queda apagada, no borrada.

| Resultado | Ronda 2 | Ronda 3 (30°) |
|---|---|---|
| Ataque desde arriba, individual → contagiada | 18.23 → 12.43 | 20.30 → 9.00 (−56 %, p = 7.3·10⁻¹¹) |
| Ataque lateral | sin diferencia | 13.07 → 11.50 (p = 1.5·10⁻³) |
| Realce local, 150 aves: primer hallazgo | 1.84 → 1.07 min | 1.45 → 0.99 min |
| Realce local, 150 aves: bandada media | 3.21 → 4.41 | 2.15 → 3.17 |
| Profundidad de día: normal / moderado / fuerte | 16.9 / 47.2 / 59.1 m | 6.1 / 50.1 / 60.7 m |
| Capturas por ave en 0.429 (guanay / piquero) | 38.09 / 39.50 | 39.84 / 41.92 |
| Ventana 0.475 (guanay / piquero, profundidad) | 3.00 / 0.55, 33.8 m (1 corrida de 5 min) | 8.93 / 0.80, 32.4 m (20 réplicas de 30 min) |
| Capturas por ave en 0.5 | 1.28 / 0.69 | 0.05 / 0 |
| PRCC moderado, primero | temperatura máxima +0.89 | temperatura máxima +0.86; luego velocidad de huida −0.49 |
| PRCC normal, primeros | escala −0.61, huida −0.50 | huida −0.61, escala −0.59, buche +0.56, buceo del guanay +0.56 |
| PRCC de la inclinación máxima | — | −0.01 (moderado), +0.13 (normal), no significativo |

La profundidad de 6 m en año normal queda cerca de la mediana de 7 m observada frente a la zona (Weimerskirch et al. 2012). El umbral se mantiene entre 0.43 y 0.5.
