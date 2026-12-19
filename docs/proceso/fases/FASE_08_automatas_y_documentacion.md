# Fase 8: autómatas y descripción del modelo

## Objetivo

Documentar el modelo como lo pide el curso: autómatas en blanco y negro y una descripción ordenada del modelo.

## Depende de

- Fases 3 y 4 (estados finales de los agentes).
- Decisión E3 (formato de la descripción).

## Tareas

1. Diagramas de los autómatas de la anchoveta y de las aves, en blanco y negro, con la notación del modelo del profesor (Segovia-Juárez et al. 2004).
2. Descripción del modelo con el protocolo ODD (Grimm et al. 2020): propósito, entidades, procesos, diseño (emergencia, adaptación, percepción, memoria), inicialización, entradas y submodelos.
3. Tabla final de parámetros con su origen (de `docs/proceso/AVANCE.md`).

## Salidas

- `docs/AUTOMATAS.md` y `figuras/automatas/*.png`.
- `docs/DESCRIPCION_MODELO.md`.

## Nota (13/12/2026)

Hay un borrador de los diagramas de la anchoveta, el guanay y el piquero (máquinas de Moore), hecho antes de tiempo. Se retoma en esta fase, después de las fases 3 y 4, porque los estados y las entradas pueden cambiar al programar a los agentes y con las decisiones C4, A2, A4 y A6. El borrador no se sube al repositorio.

## Estado

Terminada el 16/12/2026 (ver `docs/proceso/AVANCE.md`). Los diagramas salen del código actual; el borrador del 13/12/2026 no se usó.

- `docs/AUTOMATAS.md` y `figuras/automatas/anchoveta.png`, `guanay.png` y `piquero.png` (`codigo/automatas/dibujar_automatas.py`).
- `codigo/automatas/verificar_automatas.py`: corre el modelo y comprueba que cada cambio de estado sea una flecha de los diagramas.
- `docs/DESCRIPCION_MODELO.md` (ODD).
- `docs/PARAMETROS.md`, generada desde `parametros.py` con `codigo/automatas/tabla_parametros.py`.
