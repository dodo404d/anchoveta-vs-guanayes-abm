# Fase 7: visor 3D para la demo

## Objetivo

Mostrar en vivo, en la laptop, la emergencia que las fases 2-5 midieron.

## Depende de

- Fase 4 (simulación completa). Puede hacerse en paralelo con las fases 5 y 6, porque solo lee el estado de la simulación.
- Decisión V1 (nivel gráfico).

## Tareas

1. `codigo/visor/visor.py` con pygame + PyOpenGL, tomando como referencia `../Drones-bomberos-incendios-3D/codigo/visor_basico.py` (solo lectura).
2. Elementos: superficie del mar semitransparente, plano de la oxiclina, isla, peces como puntos o flechas, aves con color por estado.
3. Controles: cámara, pausa, velocidad, cambio de escenario y activar o desactivar realce local y contagio.
4. Panel con métricas en vivo (p, m, aves vivas, capturas).

## Salidas

- `codigo/visor/visor.py`, capturas en `figuras/visor/`.

## Criterio de terminado

- Corre a ≥ 25 cuadros por segundo con el número de agentes acordado (prueba 01: ~1 000-1 500 anchovetas caben en 33 ms por cuadro con la regla topológica).
