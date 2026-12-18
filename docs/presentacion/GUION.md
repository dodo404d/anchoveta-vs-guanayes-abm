# Guion de la presentación (12 minutos)

Dos partes de unos 6 minutos. Lo que se dice va en texto normal; lo que se hace en pantalla, en las líneas que empiezan con "Pantalla". Las cifras son medias de réplicas (tercera ronda, `docs/AVANCE.md`).

## Parte 1 (6 min)

### 1. Portada (0:20)

Buenos días. Presentamos un modelo basado en agentes en tres dimensiones de cómo El Niño cambia la caza de dos aves guaneras, el guanay y el piquero, sobre la anchoveta.

### 2. El problema (0:50)

La anchoveta sostiene a las aves guaneras de la costa peruana. En El Niño el agua superficial se calienta y la oxiclina baja, y la anchoveta se va más hondo (Bertrand et al. 2010; Castillo et al. 2025). Las dos aves cazan distinto: el guanay persigue buceando hasta 32 metros; el piquero se lanza en picada y llega a unos 10 (Weimerskirch et al. 2012).

Pantalla: señalar en la captura la regla de buceo junto a la isla.

### 3. Tres preguntas (0:30)

Queremos responder tres cosas: qué comportamientos colectivos salen de reglas simples, si la alimentación de las aves cae de forma gradual o con un umbral, y qué parámetros supuestos pesan más. Ninguna regla del modelo dice "formen cardumen" ni "en El Niño no coman".

### 4. Un ambiente con datos reales (0:50)

La caja mide 600 por 600 metros junto a Isla Pescadores, con el fondo real de 61 metros (mediana de ETOPO 2022). La temperatura sale de botellas de IMARPE: 1996 como año normal y 1997 como El Niño. La intensidad de El Niño va de 0 a 1 e interpola esos perfiles y la oxiclina, de 50 a 120 metros.

Pantalla: notebook, sección 2 (perfiles y tabla de la profundidad del agua de 19 °C).

### 5. Agentes con reglas simples (1:20)

Hay 300 anchovetas-agente, cada una representa mil peces, y 60 aves. La anchoveta revisa sus estados por prioridad: huye si recuerda un ataque, emigra si lleva un día sin agua fría, se profundiza si el agua está cálida de día, come si hay plancton y, si no, nada. Su memoria de un ataque dura un segundo. Las aves buscan, siguen a otra que se zambulle, bucean, vuelven a la isla y descansan. Guanay y piquero tienen los mismos estados; cambian el alcance de buceo, el tiempo bajo el agua y cómo eligen adónde salir.

Pantalla: notebook, la regla escrita con un `if` por condición coincide con el modelo en las 300 anchovetas.

### 6. Emergencia: el cardumen (1:00)

Solo con las tres zonas de Couzin (repulsión, orientación y atracción) el cardumen adopta cuatro estados: enjambre, toro, paralelo dinámico y muy paralelo. Los medimos con la polarización p y el momento angular m en 30 réplicas. Ninguna anchoveta conoce la forma del grupo; solo cambiamos el ancho de las zonas.

### 7. Huida y bandadas (1:10)

Dos reglas locales más. La anchoveta copia la alarma de sus vecinas más cercanas: frente a un ataque desde arriba, las capturas bajan de 20.3 a 9.0, un 56 % menos. Y el ave sigue a otra que se zambulle a menos de 150 metros: con 150 aves, el primer hallazgo se adelanta de 1.45 a 0.99 minutos y la bandada media pasa de 2.2 a 3.2 aves. Eso es la emergencia, el resultado principal. Ahora mi compañera muestra qué pasa con El Niño.

## Parte 2 (6 min)

### 8. El Niño como umbral (1:00)

Barrimos diez intensidades con 20 réplicas cada una en Google Cloud. Hasta 0.43 cada ave captura unas 40 anchovetas en media hora; en 0.5 casi ninguna. El cardumen baja de 10 a 45 metros porque evita el agua de 19 grados. No es una caída gradual: es un umbral, y su posición depende del supuesto de 20 °C, como veremos en la sensibilidad.

### 9. La ventana del guanay (0:40)

En 0.475 hay una franja en la que el cardumen está a 32 metros: el guanay todavía lo alcanza y el piquero no. Con 20 réplicas, 8.9 capturas por guanay contra 0.8 por piquero. La misma regla, distinto alcance de buceo.

### 10. Demo en vivo (2:30)

Pantalla: visor 3D (`codigo/visor/visor.py`): año normal, ventana del guanay y El Niño fuerte; la migración solo si sobra tiempo.

### 11. Sensibilidad (0:50)

Hicimos un LHS-PRCC con 100 muestras de 31 parámetros supuestos y uno ficticio de control (Marino et al. 2008). En El Niño moderado manda la temperatura máxima que tolera la anchoveta (PRCC +0.86), luego la velocidad de huida (−0.49). En año normal la temperatura no importa y pesan la huida, la escala del cardumen, el buche y el buceo del guanay. El ficticio y la inclinación del nado no son significativos.

### 12. Conclusiones (0:50)

Uno: cardumen, huida colectiva y bandadas salen de reglas locales con memoria corta. Dos: El Niño corta la alimentación con un umbral. Tres: cerca del umbral solo el guanay alcanza al cardumen. Limitaciones: cada agente son mil peces, las corridas son de minutos y no de semanas, y la temperatura máxima es un supuesto: es el dato que más conviene medir.

### 13. Gracias (0:10)

Gracias. ¿Preguntas?
