# Guía para los modelos 3D del guanay y el piquero (Blender)

Los modelos solo cambian el dibujo del visor; la simulación no los usa. Mientras no existan, el visor dibuja al guanay como esfera y al piquero como octaedro. Los peces siguen como flechas: son 300 agentes que representan 300 000 anchovetas, y un modelo por pez no aportaría nada a esa escala.

## Dónde van y cómo se llaman

Carpeta `codigo/visor/modelos/`:

| Archivo | Cuándo se usa | ¿Obligatorio? |
|---|---|---|
| `guanay.obj` / `piquero.obj` | en vuelo (BUSCAR, RECLUTAR, VOLVER) y en el panel "Nuestros agentes" | sí, si se quiere reemplazar la forma simple |
| `guanay_buceo.obj` / `piquero_buceo.obj` | al zambullirse | no; si falta, se usa la pose de vuelo inclinada |
| `guanay_posado.obj` / `piquero_posado.obj` | en la isla (DESCANSAR) | no |

Cada `.obj` va con su `.mtl` (el archivo de materiales, del mismo nombre). El visor lo lee con `formas.py`: los colores salen del `Base Color` de cada material.

## Reglas para modelar

1. **Medidas reales en metros.** 1 unidad de Blender = 1 m. El visor agranda las aves 8 veces (`ESCALA_AVE`) para que se vean en el volumen de 600 m. El largo y la envergadura de cada especie se toman de una guía de campo y se anotan en `docs/FUENTES.txt` [por verificar].
2. **Orientación:** el pico apunta a +X, el dorso a +Z y el ala izquierda a +Y. El origen del objeto va en el centro del cuerpo.
3. **Pocas caras:** 200-600 triángulos por pose. Hay 60 aves en pantalla y estilo facetado (low-poly), igual que el resto del visor.
4. **Color plano por material, sin texturas.** El visor no lee imágenes, solo el color de cada material.
5. **Un solo objeto por archivo,** con los modificadores aplicados.
6. **Exportar:** File → Export → Wavefront (.obj), con:
   - Forward Axis: X; Up Axis: Z;
   - Selection Only, Apply Modifiers y Triangulated Mesh: activados;
   - Materials → Export: activado (escribe el `.mtl`);
   - UV Coordinates y Normals: pueden quedar; el visor los ignora.
7. **Probar:** copiar el archivo a `codigo/visor/modelos/` y abrir el visor. El modelo aparece en la escena y en el panel "Nuestros agentes". Si el modelo sale de lado o al revés, revisar los ejes del paso 6.

## Plumaje (para elegir los colores)

Verificar con fotos de referencia antes de fijar los colores.

- **Guanay** (*Leucocarbo bougainvillii*), buceador de persecución:
  - cabeza, cuello y dorso negro azulado;
  - garganta y vientre blancos;
  - piel roja alrededor del ojo y patas rosadas;
  - cuello largo y cola corta.
  - Bucea impulsándose con las patas.
- **Piquero** (*Sula variegata*), buceador en picada:
  - cabeza y cuello blancos;
  - dorso y alas pardos, con borde claro en las plumas (aspecto escamado);
  - vientre blanco y pico y patas gris azulados;
  - alas largas y puntiagudas, y cola en cuña.
  - Entra al agua en picada, con las alas plegadas hacia atrás.

## Tres opciones por especie

| | Guanay | Piquero | Trabajo |
|---|---|---|---|
| **1. Una pose** | En vuelo, cuello estirado, alas abiertas. ~300 triángulos, 3-4 materiales (negro azulado, blanco, rojo de la cara, rosado de las patas). Al zambullirse, el visor solo lo inclina. | En vuelo, alas largas abiertas, cola en cuña. ~300 triángulos, 3-4 materiales (blanco, pardo, gris azulado del pico y las patas). | el menor: un modelo por especie |
| **2. Vuelo y buceo** (recomendada) | Más la pose de buceo: alas pegadas al cuerpo, cuello estirado hacia adelante y patas atrás, porque bucea con las patas. | Más la pose de picada: alas plegadas hacia atrás en forma de flecha. | dos modelos por especie, a partir del mismo cuerpo |
| **3. Vuelo, buceo y posado** | Más la pose posada, flotando con el cuello en S. Sirve para la balsa frente a la isla, que es justo la regla de aprendizaje del guanay. | Más la pose posada en la isla, de pie. | tres modelos por especie |

Elegido (15/12/2026): estilo facetado, con las tres poses (vuelo, buceo y posado). Los modelos están en `codigo/visor/modelos/` y los genera `generar_modelos.py`, que arma cada ave con piezas simples. Para retocarlos, se abren en Blender y se exportan con las reglas de arriba.

Recomendación inicial: la opción 2. Muestra en la escena la diferencia que importa en el modelo: el guanay persigue bajo el agua hasta 32 m y el piquero entra en picada hasta 10 m. La opción 3 se puede sumar después, si sobra tiempo.

## Si se usan modelos bajados de internet

- Solo con licencia que permita usarlos y modificarlos, de preferencia CC0. Se anotan el autor, el enlace y la licencia en `docs/FUENTES.txt`. Con CC-BY también se cita en el artículo.
- No se encontró un cormorán ni un piquero low-poly con licencia CC0 confirmada (búsqueda del 15/12/2026). Por eso se recomienda modelarlos.
