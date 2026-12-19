# Modelos 3D de las aves

Modelos del guanay y el piquero en estilo facetado (low-poly, ~280 triángulos), elegido el 15/12/2026 entre tres estilos:

| Archivo | Pose | Cuándo la usa el visor |
|---|---|---|
| `guanay.obj`, `piquero.obj` | vuelo | buscar, reclutar y volver |
| `guanay_buceo.obj`, `piquero_buceo.obj` | buceo (el guanay con las alas pegadas al cuerpo; el piquero con las alas en flecha) | zambullirse |
| `guanay_posado.obj`, `piquero_posado.obj` | posado (el guanay flotando, el piquero de pie) | descansar en la isla, y en el panel "Nuestros agentes" |

Los genera `generar_modelos.py` (`python generar_modelos.py`), que arma cada ave con piezas simples y escribe cada `.obj` con su `.mtl`. Se pueden abrir y retocar en Blender; las reglas para exportarlos están en `docs/proceso/GUIA_BLENDER.md`. Las proporciones y los colores son aproximados.

Si se borran los `.obj`, el visor vuelve a dibujar al guanay como esfera y al piquero como octaedro.
