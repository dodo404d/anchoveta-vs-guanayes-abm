# Requisitos del proyecto final

Reunidos de lo que pidió el profesor en clase (semana 13) y del mensaje del delegado del 12/12/2026. Lo que no está confirmado se marca así.

## Entrega

| Aspecto | Indicación |
|---|---|
| Fecha | Sábado 19 de diciembre de 2026 |
| Lugar | Sala N.° 2 o N.° 3 (por confirmar) |
| Equipamiento | Cada integrante lleva su laptop: todo debe correr localmente |
| Equipo | Grupo de 2: Hector Espinoza Benavente y Bianca Grazia Merchan Torres |
| Formato | Diseño, programación, presentación y defensa (sílabo). Por confirmar si además se pide un artículo escrito. |

## Lo que se evalúa

1. **Lo más importante es el resultado de la simulación y la demostración del comportamiento emergente**, no solo su representación gráfica.
2. **Demostrar que agentes con memoria (puede ser baja o limitada) y reglas simples producen comportamientos complejos** que no están escritos explícitamente en esas reglas.
3. **"Agente inteligente" significa heurística:** algoritmos de enjambre, como lo visto con Osorio (PC5) o con Alania. **No LLM.**
4. **Entorno 3D** donde corran las simulaciones.
5. **Conclusiones sobre lo que pasa en el entorno global.**
6. **Estadísticas en el tiempo,** como en la PC anterior (curvas con réplicas y análisis de sensibilidad LHS-PRCC, como en la PC3).
7. **Papers de referencia.**
8. Al menos **dos grupos de agentes con objetivos opuestos** (requisito del proyecto final dado en la semana 13).

## Cómo los cubre este proyecto

| Requisito | Cómo se cubre |
|---|---|
| Emergencia con reglas simples y memoria limitada | Cada anchoveta solo percibe a las vecinas dentro de un radio y de su campo de visión (ciega por detrás) y su única memoria es su rumbo; la memoria corta de la amenaza se agrega en la fase 3. Cardumen, bola de cebo y remolinos emergen sin estar programados. Las bandadas de caza de las aves emergen del realce local. |
| Heurística de enjambre | Boids (Reynolds 1987) y el modelo de zonas de Couzin et al. (2002) |
| 3D | Aire (aves) y columna de agua (peces), con la oxiclina que se hunde en El Niño |
| Dos grupos opuestos | Anchovetas contra aves guaneras |
| Conclusiones globales | Captura por ave, mortandad y supervivencia del cardumen según la intensidad de El Niño |
| Estadísticas en el tiempo | Polarización, índice de giro, distancia al vecino más cercano, tamaño de los grupos, capturas y aves vivas, con réplicas; LHS-PRCC |
| Papers | Ver `FUENTES.txt` y `ESTUDIO_AGENTES_Y_AMBIENTE.md` |
