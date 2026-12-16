# Guanayes contra anchoveta durante El Niño (3D)

Proyecto final de Biología Computacional (CC0F3, UNI 2026-2): modelo basado en agentes en 3D donde aves guaneras (guanay y piquero) cazan anchovetas frente a la costa peruana. El cardumen, la evasión colectiva, las bandadas de caza y el colapso de la alimentación de las aves cuando El Niño hunde la oxiclina emergen de reglas simples con percepción y memoria limitadas.

Equipo: Hector Espinoza Benavente y Bianca Grazia Merchan Torres. Presentación: sábado 19 de diciembre de 2026.

## Estructura

```
.
├── README.md
├── requirements.txt
├── docs/                 Documentación: descripción ODD, autómatas, parámetros, requisitos, plan, fases, decisiones, avance y fuentes
│   └── fases/            Un archivo por fase, en orden
├── codigo/
│   ├── datos/            Descarga y procesamiento de perfiles (WOA23 e IMARPE)
│   ├── modelo/           Ambiente, agentes (anchoveta y aves), simulación y métricas
│   ├── experimentos/     Experimentos 1-4 con réplicas en paralelo
│   ├── sensibilidad/     LHS-PRCC
│   ├── automatas/        Diagramas de los autómatas, su comprobación y la tabla de parámetros
│   └── visor/            Visor 3D (Dear ImGui + PyOpenGL)
├── nube/                 Scripts para correr los experimentos en Google Cloud (ver docs/GUIA_GOOGLE_CLOUD.md)
├── pruebas/              Prototipos del estudio previo y sus salidas
├── datos/
│   ├── crudos/           Datos descargados sin modificar
│   └── procesados/       Perfiles por escenario listos para el modelo
├── resultados/           Series de tiempo y tablas de los experimentos (CSV)
├── figuras/              Figuras generadas por los scripts
└── notebook/             Notebook final del curso
```

## Cómo ejecutar

```
pip install -r requirements.txt
cd codigo/datos
python descargar_perfiles.py      # datos crudos (WOA23 y botellas de IMARPE)
python procesar_perfiles.py       # perfiles por escenario
cd ../modelo
python verificar_ambiente.py      # comprobaciones y figuras del ambiente
python verificar_cardumen.py      # comprobaciones del cardumen
python verificar_aves.py          # comprobaciones de las aves y la simulación
cd ../..
python codigo/experimentos/exp1_diagrama_fases.py   # experimento 1 (tarda; ver codigo/experimentos)
python codigo/experimentos/exp2_ataque.py           # experimento 2 (unos 40 min en 2 núcleos)
python codigo/experimentos/exp3_realce_local.py     # experimento 3 (unos 45 min en 2 núcleos)
python codigo/experimentos/exp4_barrido_nino.py     # experimento 4 (unas 3 h en 2 núcleos)
python codigo/sensibilidad/lhs_prcc.py              # LHS-PRCC (unas 1.5 h en 2 núcleos)
python codigo/automatas/dibujar_automatas.py        # diagramas de los autómatas
python codigo/automatas/verificar_automatas.py      # comprueba los diagramas contra el modelo (unos 5 min)
python codigo/automatas/tabla_parametros.py         # docs/PARAMETROS.md
cd codigo/visor
python visor.py                                     # visor 3D en vivo (ver codigo/visor/README.md)
```

El modelo se construye por fases (ver `docs/README.md`); hoy están hechas las fases 0 a 8. La descripción del modelo (protocolo ODD) está en `docs/DESCRIPCION_MODELO.md`, los autómatas en `docs/AUTOMATAS.md` y los parámetros con su origen en `docs/PARAMETROS.md`. Los prototipos del estudio previo están en `pruebas/`.
