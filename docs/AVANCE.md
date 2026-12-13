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
| Ancho de la zona de orientación Δro | por elegir en la fase 1 | 0-15 unidades | [fuente] Couzin 2002, Tabla 1 (se barre en el experimento 1) |
| Ancho de la zona de atracción Δra | por elegir en la fase 1 | 0-15 unidades | [fuente] Couzin 2002, Tabla 1 (se barre en el experimento 1) |
| Campo de percepción α | 270° | 200-360° | [fuente] Couzin 2002, Fig. 3 y Tabla 1 |
| Tasa máxima de giro θ | 40 °/s | 10-100 °/s | [fuente] Couzin 2002, Fig. 3 y Tabla 1 |
| Velocidad s | 3 unidades/s | 1-5 unidades/s | [fuente] Couzin 2002, Fig. 3 y Tabla 1 |
| Ruido de dirección σ | 0.05 rad | 0-0.2 rad | [fuente] Couzin 2002, Fig. 3 y Tabla 1 |
| Paso de tiempo τ | 0.1 s | fijo | [fuente] Couzin 2002 (latencia de respuesta del pez) |
| Equivalencia de 1 unidad | 1 longitud corporal de anchoveta | — | [supuesto] Couzin deja las unidades adimensionales; longitud real [por verificar] |
| Número de anchovetas-agente | 1 000 | 800-2 000 | [supuesto] Couzin usa 10-100; cada agente representa un grupo de peces |
| Vecinos percibidos k (memoria limitada) | por decidir | — | [supuesto] → LHS |
| Memoria de amenaza (pasos) | por decidir | — | [supuesto] → LHS |
| Radio de detección del depredador | por decidir | — | [supuesto] → LHS |
| Velocidad de huida | por decidir | — | [supuesto] → LHS |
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
| Temperatura máxima tolerada por la anchoveta | pendiente | — | [supuesto] hasta leer Castillo et al. 2022 (decisión A6) |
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
