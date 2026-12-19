# Guía: correr los experimentos en Google Cloud

Pasos para correr en una máquina virtual (VM) de Compute Engine los experimentos que cambiaron con la revisión del 15/12/2026:

| Corrida | Script | Corridas | Resultados |
|---|---|---|---|
| Experimento 3: realce local | `codigo/experimentos/exp3_realce_local.py` | 180 de 10 min (10, 50 y 150 aves, con y sin realce, 30 réplicas) + 30 por escenario | `resultados/exp3/` |
| Experimento 4: barrido de El Niño | `codigo/experimentos/exp4_barrido_nino.py` | 180 de 30 min (9 niveles × 20 réplicas) | `resultados/exp4/` |
| LHS-PRCC en El Niño moderado | `codigo/sensibilidad/lhs_prcc.py` | 100 de 30 min | `resultados/lhs_prcc/` |
| LHS-PRCC en año normal | `codigo/sensibilidad/lhs_prcc.py --escenario normal` | 100 de 30 min | `resultados/lhs_prcc_normal/` |

Los cuatro se lanzan juntos con `nube/correr_todo.sh`. No hace falta GPU: cada corrida es un proceso de Python, así que lo que acelera es tener muchos núcleos de CPU.

Los comandos `gcloud` se escriben en PowerShell, en la laptop. Los comandos dentro de la VM (Ubuntu) están marcados como tales.

## 1. Antes de empezar: créditos y presupuesto

1. Revisar los créditos en la consola (https://console.cloud.google.com): **Facturación → Créditos**.
2. Crear una alerta de presupuesto en **Facturación → Presupuestos y alertas** (por ejemplo, 10 USD con avisos al 50 %, 90 % y 100 %). La alerta avisa, pero no apaga nada: la VM se borra a mano al terminar (sección 8).
3. Si la cuenta está en prueba gratuita, no se puede pedir aumento de cuota de vCPU; en ese caso, usar una máquina más chica (sección 3).

## 2. gcloud en la laptop

Si ya está instalado y configurado (se usó en el proyecto de drones), basta con elegir el proyecto:

```powershell
gcloud config set project anchoveta-vs-guanayes-abm
```

El proyecto `anchoveta-vs-guanayes-abm` se creó el 15/12/2026, con la facturación vinculada y Compute Engine activo. Su cuota es de 32 vCPU en total (todas las regiones), así que la máquina más grande posible es de 32 vCPU.

Si no: instalar el Google Cloud CLI (https://cloud.google.com/sdk/docs/install), ejecutar `gcloud init` y habilitar Compute Engine con `gcloud services enable compute.googleapis.com`.

## 3. Elegir la máquina

| Máquina | vCPU | Tiempo estimado de las 4 corridas |
|---|---|---|
| `c2d-highcpu-56` | 56 | ~45-60 min (requiere aumento de cuota) |
| `c2d-highcpu-32` | 32 | ~45-75 min (la que se usa; estimado con la prueba corta del 15/12) |
| `e2-highcpu-8` | 8 | ~5-6 h |

Los tiempos son estimados: en la laptop un paso tarda ~12 ms con 60 aves (unos 3.5 min por corrida de 30 min simulados), y en total son unos 8 millones de pasos. La prueba corta de la sección 6 permite confirmarlos.

Revisar la cuota en **IAM y administración → Cuotas**, región `us-central1`: `CPUs`, `C2D CPUs` y `Preemptible CPUs`.

Se usa una **VM spot**: cuesta mucho menos, pero Google puede detenerla. Los LHS-PRCC guardan cada corrida y continúan donde quedaron; los experimentos 3 y 4 guardan al final, así que si se interrumpen se repiten.

## 4. Crear la VM

```powershell
gcloud compute instances create guanayes --zone=us-central1-a --machine-type=c2d-highcpu-32 --provisioning-model=SPOT --instance-termination-action=STOP --image-family=ubuntu-2404-lts-amd64 --image-project=ubuntu-os-cloud --boot-disk-size=20GB
```

Si sale un error de cuota o de "zona sin recursos", probar otra zona (`us-central1-b`, `us-central1-c`, `us-east1-b`) u otra máquina de la tabla.

## 5. Subir el código

Desde la carpeta del proyecto, en la laptop. Solo hace falta el código, los perfiles procesados y la carpeta `nube/` (no se suben resultados viejos, para que todo empiece limpio):

```powershell
tar -czf guanayes.tar.gz codigo datos/procesados nube
```

```powershell
gcloud compute scp guanayes.tar.gz guanayes:guanayes.tar.gz --zone=us-central1-a
```

## 6. Preparar la VM y hacer la prueba corta

```powershell
gcloud compute ssh guanayes --zone=us-central1-a
```

Dentro de la VM (Ubuntu):

```bash
sudo apt-get update && sudo apt-get install -y python3-venv tmux
mkdir -p ~/guanayes && tar -xzf ~/guanayes.tar.gz -C ~/guanayes
cd ~/guanayes
python3 -m venv .venv
source .venv/bin/activate
pip install -r nube/requirements_nube.txt
chmod +x nube/*.sh
./nube/prueba_corta.sh
```

La prueba corre las comprobaciones del modelo y una versión mínima de cada experimento, muestra cuánto tardó cada una y al final borra lo que escribió. Ubuntu 24.04 trae Python 3.12; el código no usa nada exclusivo de 3.14.

## 7. Correr todo

Dentro de la VM, en `tmux` para que siga aunque se cierre la conexión:

```bash
tmux new -s guanayes
cd ~/guanayes && ./nube/correr_todo.sh
```

- Para salir de tmux sin detener nada: `Ctrl+b` y luego `d`.
- Para volver a ver el avance: entrar por SSH y `tmux attach -t guanayes`. El registro está en `~/guanayes/resultados/corridas_nube.log`.
- Si Google detiene la VM spot: en la laptop, `gcloud compute instances start guanayes --zone=us-central1-a`, entrar por SSH y volver a lanzar el script en tmux. Se salta lo que ya terminó.

Al final el script deja todo en `~/guanayes/resultados_nube.tar.gz`.

## 8. Bajar los resultados y borrar la VM

En la laptop, desde la carpeta del proyecto:

```powershell
gcloud compute scp guanayes:~/guanayes/resultados_nube.tar.gz . --zone=us-central1-a
```

```powershell
tar -xzf resultados_nube.tar.gz
```

Esto reemplaza `resultados/exp3`, `resultados/exp4` y `resultados/lhs_prcc`, y agrega `resultados/lhs_prcc_normal`. Las figuras se regeneran en la laptop, para que tengan el mismo aspecto que las demás:

```powershell
python codigo/experimentos/exp3_realce_local.py figuras
```

```powershell
python codigo/experimentos/exp4_barrido_nino.py figuras
```

```powershell
python codigo/sensibilidad/lhs_prcc.py figuras
```

```powershell
python codigo/sensibilidad/lhs_prcc.py figuras --escenario normal
```

Luego **borrar la VM** (también borra su disco):

```powershell
gcloud compute instances delete guanayes --zone=us-central1-a
```

Revisar en **Compute Engine → Instancias de VM** y **Discos** que no quede nada, y en **Facturación** el consumo del día. Por último, borrar `guanayes.tar.gz` y `resultados_nube.tar.gz` de la carpeta del proyecto (no se suben).

## 9. Después de bajar los resultados

Falta escribir en `docs/proceso/AVANCE.md` los resultados nuevos (sección "Revisión del 15/12/2026"), comparándolos con los anteriores:

- experimento 3: si el realce local sigue mejorando la búsqueda y el tamaño de las bandadas con el radio social de 150 m y las bandadas medidas por cercanía;
- experimento 4: capturas del guanay y del piquero por separado a lo largo del barrido;
- LHS-PRCC: qué parámetros pesan en año normal frente a El Niño moderado, y si el radio social es significativo.

## 10. Problemas frecuentes

| Problema | Qué hacer |
|---|---|
| `Quota 'C2D_CPUS' exceeded` | Usar `n2d-highcpu-32` o `e2-highcpu-8` |
| `ZONE_RESOURCE_POOL_EXHAUSTED` | Probar otra zona o región |
| `gcloud compute scp` falla en Windows | Ejecutar primero `gcloud compute ssh` una vez para crear la llave |
| El archivo subido aparece con el nombre `~` | En Windows, `guanayes:~` no se expande: subir a `guanayes:guanayes.tar.gz`, o en la VM `mv './~' guanayes.tar.gz` |
| `gcloud` no se puede cargar en PowerShell (ejecución de scripts deshabilitada) | Usar `gcloud.cmd` en lugar de `gcloud` |
| `ModuleNotFoundError` | Activar el entorno: `source ~/guanayes/.venv/bin/activate` |
| `$'\r': command not found` al lanzar un `.sh` | El archivo quedó con fin de línea de Windows: `sed -i 's/\r$//' nube/*.sh` |

Fuentes: precios de VM spot (https://cloud.google.com/spot-vms/pricing) y calculadora de Google (https://cloud.google.com/products/calculator) para confirmar el costo antes de crear la VM.
