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
| Equivalencia de 1 unidad | 1 longitud corporal = 14 cm | — | longitud común [fuente] FishBase; la equivalencia es [supuesto] (decisión C3) |
| Número de anchovetas-agente | 300 (100 en el experimento 1) | — | [supuesto] decisión C2; 100 como la Fig. 3 [fuente] |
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
| Distancia de reacción a otras aves (realce local) | < 10 km con < 50 aves; hasta ~40 km con 100-150 | igual | [derivado] Thiebault 2014, en alcatraz del Cabo (otra especie) → LHS |
| Velocidad de vuelo | sin fuente | sin fuente | [supuesto] → LHS |
| Energía inicial, gasto de vuelo y de buceo, ganancia por presa | sin fuente | sin fuente | [supuesto] → LHS |
| Número de aves-agente | 60-150 | 20-60 | [supuesto] del plan |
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
- `verificar_cardumen.py`: 10 comprobaciones nuevas (29 en total), todas pasan.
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
