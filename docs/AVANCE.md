# Avance: guanayes contra anchoveta durante El Niño (3D)

Registro de lo hecho y de las decisiones. Fuentes completas en `FUENTES.txt`.

## Fase 0: fuentes y parámetros (12/12/2026)

### Hecho

- `FUENTES.txt` revisado: cada fuente lleva la marca [VERIFICADO], [CITA VERIFICADA] o [POR VERIFICAR].
- Verificados con el texto: Couzin et al. (2002, PDF completo), Bertrand et al. (2010), Castillo et al. (2025, El Niño 2023) y el resumen de Weimerskirch et al. (2012).
- No se pudieron leer hoy: el texto completo de Weimerskirch et al. (2012) y Zavalaga et al. (2010), porque int-res.com bloqueó las descargas (error 429). Se reintenta en la fase 1.

### Hallazgo que cambia el plan

El plan suponía que la anchoveta se hunde por la temperatura. Las fuentes muestran que su techo de hábitat lo fija sobre todo el **oxígeno**: vive por encima de la oxiclina (límite de la zona de mínimo oxígeno).

- **Año normal:** la oxiclina costera está a menos de 25 m, con un promedio de unos 50 m entre 8°S y 16°S (Bertrand et al. 2010). Los cardúmenes quedan someros: mediana de 7 m y rango de 3 a 34 m (Weimerskirch et al. 2012).
- **El Niño 2023:** la zona de mínimo oxígeno se hundió hasta 120-230 m. La anchoveta bajó con ella, con cardúmenes hasta 190 m y las mayores abundancias entre 75 y 120 m. De noche subía a los primeros 40 m (Castillo et al. 2025).

Ver la decisión D1.

### Tabla de parámetros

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

- Estudio en línea de agentes, realismo y ambiente, y cinco pruebas internas con prototipos: `ESTUDIO_AGENTES_Y_AMBIENTE.md` y `../pruebas/`.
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
- Se corrigió `REQUISITOS.md`: con la regla métrica cada pez no ve a "unas pocas" vecinas, sino a todas las que están dentro de su radio y su campo de visión.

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
- Menores: se borró la copia vieja `docs/FASE_03_anchoveta_ambiente_y_huida.md` (la vigente está en `docs/fases/`) y se corrigió el título cortado de `f02_diagrama_fases.png`.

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
