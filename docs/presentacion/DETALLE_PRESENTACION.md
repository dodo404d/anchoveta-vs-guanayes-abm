# Detalle de la presentación

Qué muestra cada diapositiva, de dónde sale cada cifra y, cuando corresponde, el código que la produce explicado línea por línea. Las cifras son de la tercera ronda de corridas (`resultados/`, 17/12/2026).

## 1. Portada

Título, subtítulo, nombres del equipo y curso. Fondo: columna de agua con la escala de 0 a 61 m (el fondo real de la zona), aves en picada y un cardumen.

## 2. El problema

- Cifra: 32 m contra 10 m, el buceo máximo del guanay y del piquero (Weimerskirch et al. 2012; `parametros.py`, `BUCEO_MAXIMO`).
- Captura: visor en año normal (`figuras/visor/f07_normal.png`).
- Idea: El Niño calienta el agua superficial y hunde la oxiclina; la anchoveta baja (Bertrand et al. 2010; Castillo et al. 2025).

## 3. Tres preguntas

Arriba, en un recuadro, la pregunta que busca responder el modelo: ¿por qué El Niño deja sin comida a las aves guaneras, y puede eso emerger solo de reglas simples de cada pez y cada ave? Debajo, las tres preguntas en que se parte: emergencia, forma de la caída (gradual o umbral) y peso de los supuestos. Captura: visor en El Niño fuerte (`f07_nino_fuerte.png`).

## 4. Un ambiente con datos reales

- Cifra: 61 m, mediana del fondo de ETOPO 2022 en 20 km alrededor de Isla Pescadores (`profundidad_fondo`, derivado).
- Figura: `f01_perfiles_escenarios.png` (perfiles de temperatura y oxígeno de IMARPE en PANGAEA, 1996 y 1997).
- La intensidad i de El Niño (0 a 1) interpola la temperatura entre los dos perfiles y la oxiclina entre 50 y 120 m (`Ambiente.cambiar_intensidad`). El agua de 19 °C o más llega a 7 m en i = 0.429, a 34 m en 0.475 y a 52 m en 0.5.

## 5. La anchoveta

- Cifra: 5 estados revisados por prioridad; 300 anchovetas-agente (3 cardúmenes de 100, cada una de 1000 peces; superindividuos de Scheffer et al. 1995).
- Figura: autómata de la anchoveta (`figuras/automatas/`), explicado en `docs/AUTOMATAS.md`.

Regla de estados de la anchoveta (`codigo/modelo/anchoveta.py`, `Cardumen.decidir_estados`):

```python
de_dia = self.ambiente.es_de_dia()
evita_calor = de_dia or self.a["evita_calor_de_noche"]
temperatura = self.ambiente.temperatura(self.posiciones[:, 2])
plancton = self.ambiente.concentracion_plancton(self.posiciones)
condiciones = [self.alerta > 0,
               self.emigrando,
               evita_calor & (temperatura > self.umbral_calor()),
               plancton >= self.a["umbral_comer"]]
self.estados = np.select(condiciones, [HUIR, EMIGRAR, PROFUNDIZAR, COMER], default=NADAR)
```

- `de_dia`: verdadero entre el amanecer y el anochecer del reloj del ambiente.
- `evita_calor`: de día siempre evita el agua cálida; de noche solo si el parámetro lo pide (falso por defecto).
- `temperatura`: temperatura del agua en la profundidad de cada anchoveta (columna z de `posiciones`).
- `plancton`: concentración del campo de plancton en la posición de cada una.
- `condiciones`: cuatro arreglos de verdadero o falso, uno por estado, en orden de prioridad.
  - `self.alerta > 0`: todavía recuerda un ataque (la memoria dura 10 pasos de 0.1 s, un segundo).
  - `self.emigrando`: pasó 12 horas de luz sin agua bajo el umbral.
  - Agua más caliente que `umbral_calor()`, que es la temperatura máxima (20 °C) menos la anticipación (1 °C).
  - Plancton suficiente para comer.
- `np.select`: a cada anchoveta le asigna el estado de la primera condición que cumple; si no cumple ninguna, NADAR. Es el mismo resultado que un `if`/`elif` por anchoveta, como se comprueba en el notebook (coincide en las 300).

## 6. El guanay

- Cifra: 32 m de buceo máximo, persiguiendo bajo el agua (Weimerskirch et al. 2012); 40 aves.
- Estados: buscar, reclutar (seguir a otra que se zambulle a menos de 150 m), zambullirse, volver a la isla y descansar.
- Sale de la isla siguiendo a la balsa de su colonia (información social, Weimerskirch 2010).
- Figura: autómata del guanay (`figuras/automatas/`).

## 7. El piquero

- Cifra: 10 m de buceo máximo, en picada desde el aire (Weimerskirch et al. 2012); 20 aves.
- Mismos estados que el guanay; cambian el alcance de buceo, el tiempo bajo el agua y la salida: va hacia donde recuerda haber comido (memoria propia, Weimerskirch 2010).
- Figura: autómata del piquero (`figuras/automatas/`).

## 8. Emergencia: el cardumen

- Cifra: 4 estados colectivos (experimento 1, `resultados/exp1/`, 30 réplicas de 500 s).
- Figura: `f02_diagrama_fases.png`. Polarización p = |media de los rumbos| (1 si todos van igual); momento angular m = |media de r × v| respecto al centro (1 si giran en torno a él).
- Valores: enjambre p = 0.18; toro m = 0.90; paralelo dinámico p = 0.90; muy paralelo p = 1.00.

El rumbo deseado de cada pez sale de `direccion_deseada` (Couzin et al. 2002): si tiene vecinas a menos de 1 m se aleja de ellas (repulsión, con prioridad); si no, promedia el rumbo de las vecinas en la zona de orientación y la dirección hacia las de la zona de atracción, sin ver detrás de sí (campo de 270°). Luego `nuevo_rumbo` suma ruido y limita el giro a 40°/s.

En el modelo con ambiente se agrega `limitar_inclinacion`:

```python
limite = np.sin(np.radians(grados))
vertical = np.minimum(np.maximum(direcciones[:, 2:3], -limite), limite)
horizontal = direcciones[:, :2]
largo = np.linalg.norm(horizontal, axis=1, keepdims=True)
unitario = np.where(largo > 1e-9, horizontal / np.maximum(largo, 1e-9), np.array([1.0, 0.0]))
nuevo_largo = np.sqrt(1.0 - vertical ** 2)
return np.hstack([unitario * nuevo_largo, vertical])
```

- `limite`: componente vertical máxima de un rumbo unitario inclinado 30° (sen 30° = 0.5).
- `vertical`: la componente z de cada rumbo, recortada entre −0.5 y 0.5.
- `horizontal` y `largo`: la parte horizontal del rumbo y su largo.
- `unitario`: dirección horizontal de largo 1; si el rumbo era vertical puro, se toma el eje x.
- `nuevo_largo`: largo horizontal que deja el rumbo con norma 1.
- Resultado: el mismo rumbo horizontal con la inclinación recortada. Sin este límite el cardumen subía y bajaba unos 20 m cada 45 s.

## 9. Huida y bandadas

- Cifra: −56 %, capturas de un depredador de prueba que ataca desde arriba, de 20.30 (huida individual) a 9.00 (huida contagiada), 30 réplicas, prueba U con p = 7.3·10⁻¹¹ (`resultados/exp2/ataque_prueba_capturas.csv`).
- Realce local con 150 aves (`resultados/exp3/realce_pruebas.csv`): primer hallazgo 1.45 → 0.99 min; bandada media 2.15 → 3.17 aves.
- Figura: `f03_capturas.png` arriba y `f04_realce_local.png` abajo.

Contagio de la alarma (`Cardumen.contagiar`):

```python
for pez in self.generador.permutation(self.numero).tolist():
    if alerta[pez] > 0:
        continue
    for vecina in lista_vecinas[pez]:
        if vecina < self.numero and alerta[vecina] > 1:
            alerta[pez] = alerta[vecina] - 1
            origen[pez] = origen[vecina]
            break
```

- Se recorren los peces en orden aleatorio, para que el resultado no dependa de su número.
- Si el pez ya está en alerta, no cambia.
- Revisa sus 7 vecinas más cercanas (`lista_vecinas`, calculadas con un árbol kd); `vecina < self.numero` descarta las posiciones vacías que devuelve el árbol cuando hay menos vecinas en el alcance.
- Si alguna recuerda un ataque, copia ese recuerdo con un paso menos (`alerta - 1`) y la posición de la amenaza (`origen`). Así la alarma se debilita al pasar de pez en pez.

Realce local de las aves (`codigo/modelo/aves.py`, `Aves.paso`):

```python
if self.realce and len(zambulléndose) > 0:
    otras = zambulléndose[zambulléndose != ave]
    if len(otras) > 0:
        distancia = np.hypot(*(self.posiciones[otras, :2] - self.posiciones[ave, :2]).T)
        k = int(np.argmin(distancia))
        if distancia[k] < q["radio_social"]:
            destino = self.posiciones[otras[k], :2]
```

- Solo se aplica si el ave no ve peces a su alcance (esa revisión va antes).
- `otras`: aves que se están zambullendo, sin contarse a sí misma.
- `distancia`: distancia horizontal a cada una; `k`, la más cercana.
- Si está a menos de 150 m (`radio_social`), el ave pasa a RECLUTAR y vuela hacia ella. De esa copia sale la bandada.

## 10. El Niño como umbral

- Cifra: 40 → 0, capturas por guanay en 30 min entre las intensidades 0.429 (39.84) y 0.5 (0.05) (`resultados/exp4/barrido_replicas.csv`, 20 réplicas por intensidad).
- La profundidad media del cardumen pasa de 9.5 a 45.4 m.
- Figura: `f05_umbral.png`; a la derecha, las líneas de buceo máximo (10 y 32 m), la oxiclina y el fondo.

## 11. La ventana del guanay

- Cifra: 8.9 contra 0.8 capturas por ave en 30 min (guanay y piquero) en la intensidad 0.475, 20 réplicas. El cardumen queda a 32.4 m.
- Captura: visor con el botón "Ventana del guanay" (`f07_ventana_guanay.png`).

## 12. Demo en vivo

2 min 30 s en el visor (`codigo/visor/visor.py`): año normal, ventana del guanay y El Niño fuerte. Captura de respaldo: `f07_migracion.png`.

## 13. ¿Qué parámetros pesan más?

- Cifra: PRCC +0.86 de la temperatura máxima de la anchoveta en El Niño moderado (p = 2.4·10⁻²¹; `resultados/lhs_prcc/prcc.csv`).
- Método (`codigo/sensibilidad/lhs_prcc.py`): 100 muestras por hipercubo latino de 31 parámetros supuestos más uno ficticio, distribuciones triangulares (±50 % salvo rangos propios), y correlación parcial de rangos con cada salida a los 30 min (Marino et al. 2008).
- Le siguen la velocidad de huida (−0.49) y el tiempo bajo el agua del guanay (−0.32). En año normal: velocidad de huida (−0.61), escala del cardumen (−0.59), capacidad del buche (+0.56) y velocidad de buceo del guanay (+0.56).
- El parámetro ficticio y la inclinación máxima del nado no son significativos.
- Figura: `f06_prcc_final.png` sin el panel de polarización, solo capturas por ave y energía media.

## 14. Conclusiones

- Recuadro: la pregunta del modelo y su respuesta: el agua de 19 °C hunde al cardumen fuera del buceo; la comida cae de golpe, primero para el piquero (10 m) y después para el guanay (32 m), y emerge sin programarlo.
- Debajo, una respuesta por cada pregunta de la diapositiva 3:
  - ¿Qué emerge? Cardumen (4 estados), huida colectiva (−56 %) y bandadas, sin programarlos.
  - ¿Gradual o umbral? Umbral: de 40 a 0 capturas por ave entre 0.43 y 0.5.
  - ¿Qué pesa más? La temperatura máxima de la anchoveta (PRCC +0.86).
- Límites: superindividuos, escala de minutos y temperatura máxima supuesta (20 °C).
- Figuras: `f02_diagrama_fases.png` y `f05_umbral.png`.

## 15. Gracias

Cierre y preguntas.
