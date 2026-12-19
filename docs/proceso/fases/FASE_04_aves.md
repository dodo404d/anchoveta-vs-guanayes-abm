# Fase 4: aves guaneras (guanay y piquero)

**Estado:** hecha (14/12/2026). Resultados en `docs/proceso/AVANCE.md`. Cambió la escala del cardumen (C3) y se agregaron 3 cardúmenes (A7).

## Objetivo

Programar el segundo grupo de agentes, con el objetivo opuesto, y demostrar que las bandadas de caza emergen del realce local sin líder.

## Depende de

- Fase 3.
- Decisiones A1 (especies), A2 (energía), A4 (memoria de las aves) y D6 (isla).

## Tareas

1. `codigo/modelo/aves.py` con el autómata BUSCAR → RECLUTAR → ZAMBULLIRSE → VOLVER A LA ISLA → MORIR.
2. Vuelo: caminata aleatoria correlacionada al buscar; vuelo directo al volver.
3. Detección: el ave ve un cardumen solo si está a menos de su profundidad útil; ve a otras aves zambulléndose a una distancia mayor (realce local).
4. Buceo limitado por especie: guanay de persecución (mediana 4 m, máximo 32 m) y piquero en picada (mediana 2 m, hasta 10 m) (Weimerskirch et al. 2012).
5. Energía: baja al volar y bucear, sube con cada captura; regreso a la isla y muerte si llega a cero (parámetros supuestos, van al LHS-PRCC).
6. Captura: el ave que alcanza a un pez dentro de su radio lo retira del modelo; el ataque dispara la huida de la fase 3.
7. Experimento 3: con realce local y sin él, con distinto número de aves. Medir fracción del tiempo comiendo, tiempo hasta el primer hallazgo, tamaño de las bandadas y capturas por ave.

## Salidas

- `codigo/modelo/aves.py`, `codigo/modelo/simulacion.py` (bucle principal con orden aleatorio de agentes), `codigo/experimentos/exp3_realce_local.py`.
- `resultados/exp3/*.csv`, `figuras/f04_*.png`.

## Criterio de terminado

- Con realce local las aves forman bandadas y comen más que sin él (la prueba 04 ya mostró que la fracción del tiempo comiendo pasa de ~0.2 a ~0.5 y las bandadas de ~1-3 a ~5-15 aves).
- Una simulación completa con los dos grupos corre sin errores en los tres escenarios.

## Decisiones de esta fase

A1, A2, A4, D6.

## Estado

Terminada el 14/12/2026. Cambio posterior (15/12/2026, A10): aprendizaje entre viajes (balsa del guanay y memoria propia del piquero).
