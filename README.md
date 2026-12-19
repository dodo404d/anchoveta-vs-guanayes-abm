# Guanayes contra anchoveta durante El Niño (3D)

Proyecto final de Biología Computacional (CC0F3, UNI 2026-2): modelo basado en agentes en 3D donde aves guaneras (guanay y piquero) cazan anchovetas frente a la costa peruana. El cardumen, la evasión colectiva, las bandadas de caza y el colapso de la alimentación de las aves cuando El Niño hunde la oxiclina emergen de reglas simples con percepción y memoria limitadas.

Equipo: Hector Espinoza Benavente y Bianca Grazia Merchan Torres. Presentación: sábado 19 de diciembre de 2026.

## Estructura

```
.
├── README.md
├── requirements.txt
├── articulo/             Artículo en LaTeX y su PDF
├── notebook/             Notebook con el ambiente, los autómatas, simulaciones en vivo y los experimentos
├── docs/                 Descripción ODD, autómatas, parámetros, requisitos y fuentes
│   ├── presentacion/     Guion y detalle de la presentación
│   └── proceso/          Registro de trabajo: plan, fases, decisiones y avance
├── codigo/
│   ├── datos/            Descarga y procesamiento de perfiles (WOA23 e IMARPE)
│   ├── modelo/           Ambiente, agentes (anchoveta y aves), simulación y métricas
│   ├── experimentos/     Experimentos 1-4 con réplicas en paralelo
│   ├── sensibilidad/     LHS-PRCC
│   ├── automatas/        Diagramas de los autómatas, su comprobación y la tabla de parámetros
│   └── visor/            Visor 3D (Dear ImGui + PyOpenGL)
├── empaquetado/          Receta para armar el visor como .exe de Windows
├── web/                  Simulación en línea (Pyodide + three.js)
├── nube/                 Scripts para correr los experimentos en Google Cloud (ver docs/GUIA_GOOGLE_CLOUD.md)
├── pruebas/              Prototipos del estudio previo y sus salidas
├── datos/
│   ├── crudos/           Datos descargados sin modificar
│   └── procesados/       Perfiles por escenario listos para el modelo
├── resultados/           Series de tiempo y tablas de los experimentos (CSV)
└── figuras/              Figuras generadas por los scripts (autómatas y capturas del visor en subcarpetas)
```

## Simulación en línea

El modelo corre en el navegador, sin instalar nada: https://dodo404d.github.io/anchoveta-vs-guanayes-abm/

La página (`web/`) carga el mismo código de `codigo/modelo/` con Pyodide (Python en el navegador) y lo dibuja en 3D con three.js. Permite cambiar El Niño en vivo, la ventana del guanay, la migración a la costa, las reglas y la velocidad, con las gráficas de profundidad, capturas y energía. La primera carga tarda unos segundos.

## Visor 3D sin instalar nada

En Windows, el visor se puede armar como ejecutable (`VisorGuanayes.exe`) que se abre sin instalar Python; la receta y el uso están en `empaquetado/README.md`.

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

El notebook de `notebook/` necesita Jupyter (`pip install notebook`). `guanayes_anchoveta_nino.ipynb` recorre el ambiente, los autómatas, tres simulaciones en vivo y todos los experimentos, y tarda alrededor de un minuto. Las corridas cortas en vivo del notebook pueden dar cifras algo distintas en otra computadora, porque el modelo es caótico; las cifras de abajo son medias de réplicas. El artículo se compila con `pdflatex` en `articulo/`.

## Resultados principales

- Estados colectivos del cardumen: con solo las zonas de Couzin et al. (2002) aparecen enjambre (p = 0.18), toro (m = 0.90), paralelo dinámico (p = 0.90) y muy paralelo (p = 1.00) (experimento 1).
- Huida contagiada: frente a un ataque desde arriba las capturas bajan de 20.30 a 9.00 por réplica, un 56 % menos (p = 7.3·10⁻¹¹); frente a un ataque lateral, de 13.07 a 11.50 (p = 1.5·10⁻³) (experimento 2).
- Realce local: con 150 aves el primer hallazgo pasa de 1.45 a 0.99 minutos y la bandada media de 2.15 a 3.17 aves (experimento 3).
- Profundidad del cardumen de día: 6.1 m en año normal, 50.1 m en El Niño moderado y 60.7 m (junto al fondo) en El Niño fuerte; de noche sube a unos 6 m en los tres (experimento 2).
- El Niño como umbral: unas 40 capturas por ave en 30 minutos hasta una intensidad de 0.429; 0.05 (guanay) y 0 (piquero) en 0.5; ninguna desde 0.571. El cardumen pasa de 9.5 m a 45.4 m (experimento 4, 20 réplicas por intensidad).
- Ventana del guanay: con intensidad 0.475 el cardumen baja a 32.4 m; en 30 minutos el guanay captura 8.93 anchovetas por ave y el piquero 0.80 (experimento 4, 20 réplicas).
- Sensibilidad (LHS-PRCC, 31 parámetros supuestos): en El Niño moderado domina la temperatura máxima que tolera la anchoveta (PRCC +0.86), seguida de la velocidad de huida (−0.49); en año normal, la velocidad de huida (−0.61), la escala del cardumen (−0.59), la capacidad del buche (+0.56) y la velocidad de buceo del guanay (+0.56). La inclinación máxima del nado y el parámetro ficticio de control no son significativos.

La temperatura máxima de la anchoveta (20 °C) es un supuesto y fija la posición del umbral; el detalle y las limitaciones están en el artículo.

La descripción del modelo (protocolo ODD) está en `docs/DESCRIPCION_MODELO.md`, los autómatas en `docs/AUTOMATAS.md` y los parámetros con su origen en `docs/PARAMETROS.md`. El modelo se construyó en diez fases (0 a 9), todas terminadas; su registro está en `docs/proceso/`. Los prototipos del estudio previo están en `pruebas/`.
