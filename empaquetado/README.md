# Visor 3D como ejecutable de Windows

Esta carpeta tiene la receta para empaquetar el visor (`codigo/visor/visor.py`) en un `.exe` que se abre sin instalar Python. El ejecutable ya armado no se guarda en el repositorio por su tamaño; se entrega aparte como `VisorGuanayes-windows.zip`.

## Uso del ejecutable

1. Descomprimir `VisorGuanayes-windows.zip`.
2. Abrir `VisorGuanayes/VisorGuanayes.exe`. La carpeta `_internal`, junto al `.exe`, es necesaria.
3. Acepta las mismas opciones que el visor, desde una terminal: por ejemplo `VisorGuanayes.exe --pantalla 1` para abrirlo en el segundo monitor o proyector. F11 pone la pantalla completa.

## Cómo volver a armarlo

```
pip install -r requirements.txt pyinstaller
cd empaquetado
python -m PyInstaller --noconfirm visor.spec
```

El resultado queda en `empaquetado/dist/VisorGuanayes/` (unos 200 MB; 80 MB en zip). Toma algunos minutos.

- `lanzador.py` ejecuta `codigo/visor/visor.py` dentro del paquete.
- `visor.spec` copia el código del modelo y del visor, los modelos `.obj` de las aves y `datos/procesados/perfiles_escenarios.csv` con la misma estructura de carpetas del repositorio, de modo que el visor encuentra sus archivos igual que al correrlo con Python. Deja fuera las demos de imgui-bundle y librerías que el visor no usa (torch, OpenCV, pandas), que de otro modo suben el tamaño a unos 870 MB.

El ejecutable lleva una copia del código: si cambia el visor o el modelo, hay que volver a armarlo.
