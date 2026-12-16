# Modelo

Ambiente, agentes, bucle de simulación y métricas. Se construye en las fases 1 a 4.

| Archivo | Contenido |
|---|---|
| `parametros.py` | Todos los parámetros con su origen |
| `ambiente.py` | Volumen, oxiclina por escenario, isla, ciclo día-noche y plancton (fase 1) |
| `anchoveta.py` | Reglas de zonas de Couzin et al. (2002) y clase `Cardumen` (fase 2); estados NADAR, COMER, PROFUNDIZAR, HUIR y EMIGRAR, memoria de la amenaza, contagio, salida hacia la costa y regreso (fases 3 y revisión del 15/12) |
| `aves.py` | Guanay y piquero: autómata BUSCAR, RECLUTAR, ZAMBULLIRSE, VOLVER, DESCANSAR y MUERTA; realce local, memoria, energía y aprendizaje entre viajes (fase 4 y revisión del 15/12) |
| `simulacion.py` | Bucle principal: cardúmenes, aves en orden aleatorio, capturas, regreso de los cardúmenes y ambiente; saltos en el tiempo para el visor |
| `metricas.py` | Polarización, momento angular, vecino más cercano, grupos y profundidad media |
| `verificar_ambiente.py` | Comprobaciones del ambiente y figuras f01 (necesita la climatología WOA23) |
| `verificar_cardumen.py` | Comprobaciones del cardumen, incluida la regla escrita pez por pez |
| `verificar_aves.py` | Comprobaciones de las aves y de la simulación completa |

Ejecutar las comprobaciones desde esta carpeta: `python verificar_cardumen.py`.
