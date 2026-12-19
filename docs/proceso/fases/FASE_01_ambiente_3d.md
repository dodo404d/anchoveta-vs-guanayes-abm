# Fase 1: estructura del código y ambiente 3D

**Estado:** hecha (13/12/2026). Resumen de lo hecho al final del archivo.

## Objetivo

Construir el "mundo" donde viven los agentes, sin agentes todavía: el volumen de aire y agua, los límites, la isla y los campos que cambian con el escenario de El Niño.

## Depende de

- Fase 0.
- Decisiones D1 (qué fija la profundidad de la anchoveta), D2 (perfiles de temperatura), D4 (escala) y D6 (isla).

## Tareas

1. Crear el paquete `codigo/modelo/` con un archivo de parámetros único (`parametros.py`) donde cada valor lleve un comentario con su origen.
2. Volumen de simulación según D4: superficie del mar en z = 0, aire hacia arriba y agua hacia abajo hasta el fondo elegido.
3. Límites:
   - superficie: los peces no la cruzan y las aves solo la cruzan al bucear;
   - fondo: límite duro;
   - oxiclina: límite blando que los peces evitan (si se elige D1 = oxiclina);
   - bordes laterales: reflejantes o periódicos (D4).
4. Isla guanera: posición fija en un borde, punto de partida y regreso de las aves.
5. Perfiles por escenario (normal, El Niño moderado, El Niño fuerte): profundidad de la oxiclina y, si se aprueba D2, temperatura por profundidad. Guardar los datos crudos en `datos/crudos/` y los procesados en `datos/procesados/`.
6. Campo de plancton (si se aprueba A3): rejilla 3D simple que se consume y se repone.
7. Figura de control: perfiles de los tres escenarios con la profundidad máxima de buceo del guanay (32 m) y del piquero (10 m) marcadas.

## Salidas

- `codigo/modelo/parametros.py`, `codigo/modelo/ambiente.py`.
- `datos/procesados/perfiles_escenarios.csv` (o equivalente).
- `figuras/f01_perfiles_escenarios.png`.

## Criterio de terminado

- El ambiente responde a consultas simples: ¿este punto es agua o aire?, ¿cuál es la profundidad de la oxiclina en este escenario?, ¿dónde está la isla?
- La figura muestra que en el escenario normal el hábitat de la anchoveta queda al alcance del guanay y en El Niño fuerte no.

## Decisiones de esta fase

D1, D2, D4, D6, A3 (ver `docs/proceso/DECISIONES_PENDIENTES.md`).

## Lo hecho (13/12/2026)

Decisiones aplicadas: D1 (a), D2 (a), D3 sí, D4 como se recomendó, D6 Isla Pescadores y A3 (a).

| Archivo | Contenido |
|---|---|
| `codigo/datos/descargar_perfiles.py` | Descarga WOA23 (temperatura y oxígeno anuales a 1°) y 5 botellas de IMARPE frente a Callao (PANGAEA) a `datos/crudos/` |
| `codigo/datos/procesar_perfiles.py` | Arma `datos/procesados/perfiles_escenarios.csv` y calcula, como control, la profundidad donde el O2 baja de 0.8 mL/L |
| `codigo/modelo/parametros.py` | Volumen, isla, escenarios, ciclo día-noche y plancton, cada valor con su origen |
| `codigo/modelo/ambiente.py` | Clase `Ambiente`: agua o aire, temperatura, oxiclina y empuje cerca de ella, límites que rebotan, distancia a la isla, hora del día y plancton (concentración, gradiente, consumo y recuperación) |
| `codigo/modelo/verificar_ambiente.py` | 28 comprobaciones (todas pasan) y las figuras `figuras/f01_perfiles_escenarios.png` y `figuras/f01_plancton.png` |

Escenarios:

| Escenario | Oxiclina | Temperatura superficial | Origen |
|---|---|---|---|
| Normal | 50 m | 16.1 °C | Bertrand et al. 2010; botella IMARPE de julio de 1996 |
| El Niño moderado | 85 m | 19.9 °C | punto medio [derivado] |
| El Niño fuerte | 120 m | 23.6 °C | Castillo et al. 2025; botella IMARPE de junio de 1997 |

Control con datos: el O2 baja de 0.8 mL/L a 84 m en la botella de julio de 1996, a 67 m en la climatología WOA23 de la celda de Callao y a 50 m en la de setiembre de 1997 (Callao_0997_18). En las botellas de mayo, junio y setiembre de 1997 (Callao_0997_5) no baja en los primeros 100 m.

Volumen: 600 × 600 m en horizontal (comprimido), 250 m de agua y 60 m de aire. Isla en el borde x = 0.

Hallazgos para las fases siguientes:

- En El Niño el plancton sigue en la superficie, así que lo único que puede bajar a la anchoveta es el agua cálida: la temperatura máxima que tolera (A6) pasa a ser un parámetro clave y no tiene fuente leída.
- Si El Niño reduce el plancton (A5), también cambia el resultado; no hay cifra verificada.
- La escala de tiempo (E4) limita cuánto se puede simular: ver `DECISIONES_PENDIENTES.md`.
- La fracción de la capa habitable al alcance del buceo (0.64 del guanay en año normal frente a 0.27 en El Niño fuerte) es pura geometría y no se presenta como resultado.

## Estado

Terminada el 13/12/2026. Cambio posterior (15/12/2026, decisión A12): el fondo pasó de 250 m al fondo real de 61 m (ETOPO 2022 alrededor de Isla Pescadores); con El Niño la oxiclina queda bajo el fondo y la caja no tiene agua sin oxígeno.
