# Fase 3: anchoveta frente al ambiente y al peligro

**Estado:** hecha (13/12/2026). Resultados en `docs/proceso/AVANCE.md`. Con la escala de la fase 4 (1 unidad = 1 m) se repitió el experimento 2: el contagio reduce las capturas de forma significativa con los dos tipos de ataque.

## Objetivo

Agregar a la anchoveta lo que la conecta con El Niño y con los depredadores: preferencia de profundidad, alimento y huida con memoria corta. Demostrar que la evasión colectiva emerge.

## Depende de

- Fase 2.
- Decisiones D1, D3 (ciclo día-noche), A3 (plancton) y C4 (contagio de la huida).

## Tareas

1. Estados de la anchoveta (autómata): NADAR EN CARDUMEN, HUIR, PROFUNDIZAR, COMER.
2. Preferencia de profundidad: término que empuja hacia el hábitat del escenario (sobre la oxiclina) sin romper el cardumen.
3. Huida: el pez que ve una amenaza recuerda su última posición por pocos pasos; con contagio, el que ve a una vecina alarmada copia ese recuerdo (prueba 03).
4. Depredador de prueba (sin aves aún) que ataca desde arriba y desde un lado.
5. Experimento 2: con ataque y sin ataque; huida individual frente a contagiada. Medir capturas, distancia al vecino más cercano, hueco alrededor del depredador, número de grupos y profundidad media.

## Salidas

- `codigo/modelo/anchoveta.py` (ampliado), `codigo/experimentos/exp2_ataque.py`.
- `resultados/exp2/*.csv`, `figuras/f03_*.png`.

## Criterio de terminado

- Con contagio, las capturas bajan de forma significativa frente a la huida individual (la prueba 03 ya mostró de 10.8 a 5.2 capturas de media con 5 réplicas).
- La profundidad media del cardumen cambia con el escenario.

## Nota de las pruebas

La prueba 03 mostró expansión y hueco alrededor del depredador, pero no bola de cebo. La bola de cebo necesita ataques desde varios lados y la superficie como techo (ver la decisión C5).

## Decisiones de esta fase

D1, D3, A3, C4, C5.

## Estado

Terminada el 13/12/2026. Cambios posteriores (15/12/2026): la anchoveta evita el agua desde 1 °C antes de su máximo (A9) y tiene un quinto estado, EMIGRAR, para irse hacia la costa tras 12 h de luz sin agua apta (A13).
