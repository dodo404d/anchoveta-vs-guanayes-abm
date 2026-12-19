# Pruebas internas del estudio previo

Prototipos pequeños para decidir el diseño del modelo (ver `docs/proceso/ESTUDIO_AGENTES_Y_AMBIENTE.md`). No son el modelo final. Las salidas están en `salidas/`.

| Archivo | Pregunta |
|---|---|
| `prototipo_couzin.py` | Reglas de zonas de Couzin et al. (2002) en 3D, regla métrica y topológica, y métricas |
| `p01_rendimiento.py` | ¿Cuánto tarda un paso según el número de peces y la regla? |
| `p02_estados_colectivos.py` | ¿Aparecen enjambre, toro y grupo paralelo? |
| `p03_depredador.py` | ¿La huida con memoria corta y contagio reduce las capturas? |
| `p04_realce_local.py` | ¿El realce local mejora la búsqueda de las aves y forma bandadas? |
| `p05_numero_vecinos.py` | ¿Cuántos vecinos necesita la regla topológica para no fragmentarse? |

Ejecutar desde esta carpeta, por ejemplo `python p03_depredador.py`. La prueba 01 completa tarda ~5 minutos; las demás, entre 2 y 10 minutos.
