# Guion de la presentación (12 minutos)

Dos partes de unos 6 minutos. Lo que se dice va en texto normal; lo que se hace en pantalla, en las líneas que empiezan con "Pantalla". Las cifras son medias de réplicas (tercera ronda, `docs/proceso/AVANCE.md`).

## Parte 1 (6 min)

### 1. Portada (0:20)

Buenos días. Presentamos un modelo basado en agentes en tres dimensiones de cómo El Niño cambia la caza de dos aves guaneras, el guanay y el piquero, sobre la anchoveta.

### 2. El problema (0:40)

La anchoveta sostiene a las aves guaneras de la costa peruana. En El Niño el agua superficial se calienta, la oxiclina baja y la anchoveta se va más hondo (Bertrand et al. 2010; Castillo et al. 2025). El guanay persigue buceando hasta 32 metros; el piquero se lanza en picada y llega a unos 10 (Weimerskirch et al. 2012).

Pantalla: señalar en la captura la regla de buceo junto a la isla.

### 3. Tres preguntas (0:30)

La pregunta que busca responder el modelo es esta: ¿por qué El Niño deja sin comida a las aves guaneras, y puede eso emerger solo de reglas simples de cada pez y cada ave? Para responderla la partimos en tres: qué comportamientos colectivos salen de reglas simples, si la alimentación de las aves cae de forma gradual o con un umbral, y qué parámetros supuestos pesan más. Ninguna regla del modelo dice "formen cardumen" ni "en El Niño no coman".

### 4. Un ambiente con datos reales (0:45)

La caja mide 600 por 600 metros junto a Isla Pescadores, con el fondo real de 61 metros (mediana de ETOPO 2022). La temperatura sale de botellas de IMARPE: 1996 como año normal y 1997 como El Niño. La intensidad de El Niño va de 0 a 1 e interpola esos perfiles y la oxiclina, de 50 a 120 metros.

Pantalla: notebook, sección 2 (perfiles y tabla de la profundidad del agua de 19 °C).

### 5. La anchoveta (0:45)

Hay 300 anchovetas-agente; cada una representa mil peces. Su autómata tiene cinco estados que revisa por prioridad: huye si recuerda un ataque, emigra a la costa si pasan 12 horas de luz sin agua fría, se profundiza si de día el agua llega a 19 °C, come si hay plancton y, si no, nada. Su memoria de un ataque dura un segundo.

Pantalla: seguir las flechas del autómata; en el notebook, la regla escrita con un `if` por condición coincide con el modelo en las 300 anchovetas.

### 6. El guanay (0:30)

Hay 40 guanayes. Buscan volando, siguen a otra ave que se zambulle a menos de 150 metros, bucean, vuelven a la isla con el buche lleno y descansan. El guanay persigue bajo el agua hasta 32 metros y sale de la isla siguiendo a la balsa de su colonia.

### 7. El piquero (0:20)

Hay 20 piqueros, con los mismos estados que el guanay. Cambian tres cosas: se lanza en picada y solo llega a unos 10 metros, pasa menos tiempo bajo el agua y sale hacia donde recuerda haber comido. Esa diferencia de alcance, 32 contra 10 metros, es la clave de la segunda parte.

### 8. Emergencia: el cardumen (1:00)

Solo con las tres zonas de Couzin (repulsión, orientación y atracción) el cardumen adopta cuatro estados: enjambre, toro, paralelo dinámico y muy paralelo. Los medimos con la polarización p y el momento angular m en 30 réplicas. Ninguna anchoveta conoce la forma del grupo; solo cambiamos el ancho de las zonas.

### 9. Huida y bandadas (1:10)

Dos reglas locales más. La anchoveta copia la alarma de sus vecinas más cercanas: frente a un ataque desde arriba, las capturas bajan de 20.3 a 9.0, un 56 % menos. Y el ave sigue a otra que se zambulle a menos de 150 metros: con 150 aves, el primer hallazgo se adelanta de 1.45 a 0.99 minutos y la bandada media pasa de 2.2 a 3.2 aves. Eso es la emergencia, el resultado principal. Ahora Hector muestra qué pasa con El Niño.

## Parte 2 (6 min)

### 10. El Niño como umbral (1:00)

Barrimos diez intensidades con 20 réplicas cada una en Google Cloud. Hasta 0.43 cada ave captura unas 40 anchovetas en media hora; en 0.5 casi ninguna. El cardumen baja de 10 a 45 metros porque evita el agua de 19 grados. No es una caída gradual: es un umbral, y su posición depende del supuesto de 20 °C, como veremos en la sensibilidad.

### 11. La ventana del guanay (0:40)

En 0.475 hay una franja en la que el cardumen está a 32 metros: el guanay todavía lo alcanza y el piquero no. Con 20 réplicas, 8.9 capturas por guanay contra 0.8 por piquero. La misma regla, distinto alcance de buceo.

### 12. Demo en vivo (2:30)

Pantalla: visor 3D (`codigo/visor/visor.py`): año normal, ventana del guanay y El Niño fuerte; la migración solo si sobra tiempo.

### 13. ¿Qué parámetros pesan más? (0:45)

Hicimos un LHS-PRCC con 100 muestras de 31 parámetros supuestos y uno ficticio de control (Marino et al. 2008). En El Niño moderado manda la temperatura máxima que tolera la anchoveta (PRCC +0.86), luego la velocidad de huida (−0.49). En año normal la temperatura no importa y pesan la huida, la escala del cardumen, el buche y el buceo del guanay. El ficticio no es significativo.

### 14. Conclusiones (1:00)

Volvemos a la pregunta del modelo y a sus tres piezas.

Primera: ¿qué emerge? Tres comportamientos colectivos que nadie programó: el cardumen con cuatro formas, la huida contagiada, que reduce las capturas un 56 %, y las bandadas de aves.

Segunda: ¿gradual o umbral? Umbral. Entre 0.43 y 0.5 de intensidad cada ave pasa de 40 capturas a casi cero, porque el agua de 19 grados empuja al cardumen fuera del alcance de buceo. Justo antes de caer, solo el guanay sigue comiendo.

Tercera: ¿qué pesa más? La temperatura máxima que tolera la anchoveta, con PRCC +0.86.

Lo práctico: en el modelo no decide la temperatura de la superficie, sino hasta qué profundidad llega el agua de 19 °C comparada con el buceo de cada ave. Y como esa temperatura máxima es un supuesto, medirla es lo que más mejoraría el modelo. Sus límites: cada agente son mil peces y simulamos minutos, no las semanas de una mortandad real.

Entonces, la respuesta a la pregunta del modelo: el agua de 19 °C hunde al cardumen fuera del alcance de buceo; la comida cae de golpe, primero para el piquero y después para el guanay, y eso emerge de reglas simples, sin programarlo.

### 15. Gracias (0:05)

Gracias. ¿Preguntas?
