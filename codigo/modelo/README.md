# Modelo

Ambiente, agentes, bucle de simulación y métricas. Se construye en las fases 1 a 4.

| Archivo | Contenido |
|---|---|
| `parametros.py` | Todos los parámetros con su origen |
| `ambiente.py` | Volumen, oxiclina por escenario, isla, ciclo día-noche y plancton (fase 1) |
| `anchoveta.py` | Reglas de zonas de Couzin et al. (2002) y clase `Cardumen` (fase 2); estados NADAR, COMER, PROFUNDIZAR y HUIR, memoria de la amenaza y contagio (fase 3) |
| `aves.py` | Guanay y piquero: autómata BUSCAR, RECLUTAR, ZAMBULLIRSE, VOLVER, DESCANSAR y MUERTA; realce local, memoria y energía (fase 4) |
| `simulacion.py` | Bucle principal: cardúmenes, aves en orden aleatorio y ambiente (fase 4) |
| `metricas.py` | Polarización, momento angular, vecino más cercano, grupos y profundidad media |
| `verificar_ambiente.py` | Comprobaciones del ambiente y figuras f01 (necesita la climatología WOA23) |
| `verificar_cardumen.py` | Comprobaciones del cardumen, incluida la regla escrita pez por pez |
| `verificar_aves.py` | Comprobaciones de las aves y de la simulación completa |

Ejecutar las comprobaciones desde esta carpeta: `python verificar_cardumen.py`.
