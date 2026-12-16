# Visor

Visor 3D para la demo con pygame + PyOpenGL (fase 7), con puntos y flechas (decisión V1) y paneles hechos con Dear ImGui, de la biblioteca imgui-bundle (decisión V2). Solo lee el estado de `codigo/modelo/simulacion.py`; no cambia ninguna regla.

## Qué se ve

- Zonas del agua como bloques: agua de 19 °C o más, la que la anchoveta evita de día: su máximo de 20 °C menos 1 °C de anticipación (naranja; solo existe cuando la superficie está más caliente, como en El Niño o en la ventana del guanay), agua apta, fría y con oxígeno (celeste), y agua sin oxígeno bajo la oxiclina (rojo; solo si la oxiclina queda sobre el fondo, porque en El Niño baja de él). El fondo marino real (61 m, ETOPO 2022) se dibuja plano, con granos de arena solo como textura: la caja cabe en una o dos celdas de ETOPO y no hay datos de rocas ni arena. De noche el agua caliente se marca solo con su borde: sigue caliente, pero la anchoveta no la evita.
- Isla con una regla de buceo máximo: 10 m (piquero) y 32 m (guanay).
- Anchovetas como flechas, con color por estado (nadar, comer, profundizar, huir, emigrar), y un halo alrededor de cada grupo de anchovetas con una línea vertical que marca su profundidad.
- Aves con forma por especie: guanay como esfera y piquero como octaedro, de color según su estado (buscar, reclutar, zambullirse, volver o descansar), con una estela de sus últimos segundos. Se dibujan 8 veces más grandes que en la realidad para que se vean, y al zambullirse se inclinan hacia abajo. Con los modelos facetados de `modelos/` (vuelo, buceo y posado), cada ave lleva su plumaje, se dibuja 12 veces más grande y su estado va en un punto de color sobre ella (ver `modelos/README.md`). Una línea une a cada ave que recluta con el ave zambulléndose que sigue.
- Cielo más oscuro al atardecer y de noche.

## Paneles

- **Columna izquierda** (fija; la escena empieza a su derecha y no queda tapada): estado (tiempo simulado y horas saltadas, anchovetas en la caja, anchovetas que se fueron a la costa (estado EMIGRAR, en violeta), grupos, aves vivas, aves zambulléndose y bandada mayor) y leyenda, con la fracción de anchovetas y de aves en cada estado y las tres zonas del agua con su profundidad, temperatura (del perfil del escenario), oxígeno (sobre o bajo el umbral de 0.8 mL/L de la oxiclina, Bertrand et al. 2010) y la fracción de anchovetas en cada una. El botón « oculta la columna para ver la escena más ancha.
- **Reloj** (arriba al centro de la escena): hora del modelo, día o noche, y botones para saltar en el tiempo sin simular (+30 min, +1 h, +3 h, +6 h). El salto adelanta la hora y deja que el plancton se recupere; después los peces y las aves reaccionan a la nueva hora. La energía y las capturas no cambian durante el salto.
- **Panel derecho:** secciones plegables (simulación, El Niño en vivo, reglas, vista y gráficas). Las cuatro gráficas (profundidad del cardumen, capturas por especie, energía media y polarización) van una debajo de otra, con una barra para desplazarlas. Al pasar el mouse por una gráfica aparece una lectura de ese momento, que queda fija aunque la gráfica siga avanzando. Los cambios de El Niño quedan marcados en morado y los saltos en el tiempo en blanco.
- **Nuestros agentes** (al final de la columna izquierda): dibujo de la anchoveta, el guanay y el piquero, girando, con su nombre científico, cuántos agentes hay y su regla principal. Las aves se muestran posadas; al pasar el mouse por un agente aparece una viñeta grande con su modelo.
- Cada sección de la columna y del panel se pliega o despliega con la flecha de su título.
- Al reiniciar, el cardumen aparece donde lo dejarían las reglas: de día en El Niño, bajo el agua caliente; si no, a 7 m.

## Uso

Desde `codigo/visor/`:

```
python visor.py
python visor.py --pantalla 1
python visor.py --escenario nino_fuerte --hora 17.75
python visor.py --intensidad 0.7
python visor.py --captura ../../figuras/visor/normal.png --minutos 5
python visor.py --migracion
```

`--migracion` empieza haciendo lo mismo que el botón "Migración a la costa"; junto con `--captura` sirve para guardar la imagen de la salida hacia la costa (`figuras/visor/f07_migracion.png`).

`--pantalla` elige el monitor (0 es el principal). La ventana se puede maximizar, estirar o pasar a pantalla completa con F11.

## Controles

Los botones de los paneles hacen todo; las teclas son atajos. Al pasar el mouse por un botón aparece su ayuda.

| Botón | Tecla | Acción |
|---|---|---|
| Pausa / Reiniciar | espacio / R | pausar o volver al inicio |
| +5 min | — | simular 5 minutos sin esperar (paso a paso, sin dibujar cada uno) |
| +30 min, +1 h, +3 h, +6 h (reloj) | — | saltar en el tiempo sin simular |
| x1, x4, x16, x64 | + / - | pasos de simulación por cuadro |
| Normal, Moderado, Fuerte | 1 / 2 / 3 | escenario, en vivo (intensidad 0, 0.5 y 1) |
| deslizador de El Niño | — | intensidad de 0 a 1 en pasos de 0.025 (oxiclina y temperatura interpoladas, como el barrido de la fase 5), en vivo; el número va a la derecha de la barra |
| Ventana del guanay | — | El Niño a 0.475: el cardumen queda a ~32 m, al alcance del guanay (32 m) y no del piquero (10 m) |
| Migración a la costa | — | Pasa a El Niño fuerte si queda agua apta y salta en el tiempo, sin simular, hasta 10 s de luz antes de que la primera anchoveta se vaya. Desde ahí se ve en vivo cómo el cardumen baja al fondo y nada hacia la costa (violeta) |
| 07:00 / 17:45 | — | hora de inicio; reinicia (17:45 para ver el anochecer) |
| Realce local / Contagio | E / C | activar o desactivar las reglas en vivo |
| Aprendizaje | — | regla de salida de cada especie: balsa del guanay y memoria propia del piquero (línea azul y puntos verdes en la escena) |
| Bloques, Halos, Estelas | — | mostrar u ocultar |
| Vista general | T (recorre los grupos) | vuelve a la cámara del inicio |
| Guardar captura | F | PNG en `figuras/visor/` |
| — | F11 / Esc | pantalla completa / salir |

Con el mouse: arrastrar sobre la escena para girar la cámara, clic derecho arrastrando para desplazarla (la escena acompaña al mouse), la rueda para acercar o alejar y un clic sobre un halo o un ave para que la cámara lo siga. Las flechas del teclado también desplazan la cámara mientras se mantienen presionadas, e Inicio la devuelve al centro. El botón de la esquina del reloj lo pliega para dejar solo la hora.

El cambio de El Niño en vivo es gradual: la intensidad avanza 0.005 por paso, así que de normal a fuerte toma 20 s simulados. En el mar, El Niño se instala en meses; el cambio en vivo sirve para mostrar la respuesta del cardumen y de las aves, y los experimentos usan escenarios fijos.
