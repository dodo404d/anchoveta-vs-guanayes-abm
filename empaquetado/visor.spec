# -*- mode: python -*-
import glob, os
from PyInstaller.utils.hooks import collect_all

RAIZ = os.path.abspath(os.path.join(SPECPATH, ".."))
datos = []
for f in glob.glob(os.path.join(RAIZ, "codigo", "modelo", "*.py")):
    datos.append((f, "codigo/modelo"))
for f in glob.glob(os.path.join(RAIZ, "codigo", "visor", "*.py")):
    datos.append((f, "codigo/visor"))
for f in glob.glob(os.path.join(RAIZ, "codigo", "visor", "modelos", "*.*")):
    datos.append((f, "codigo/visor/modelos"))
datos.append((os.path.join(RAIZ, "datos", "procesados", "perfiles_escenarios.csv"), "datos/procesados"))

binarios, ocultos = [], []
for paquete in ("imgui_bundle", "OpenGL"):
    d, b, h = collect_all(paquete)
    datos += d; binarios += b; ocultos += h
# Fuera los demos de imgui_bundle: arrastran torch, cv2, pandas, etc.
datos = [x for x in datos if "demos" not in x[0].replace("\\", "/")]
ocultos = [m for m in ocultos if ".demos" not in m and "demos_" not in m]

a = Analysis(["lanzador.py"], pathex=[], binaries=binarios, datas=datos,
             hiddenimports=ocultos, excludes=["matplotlib", "tkinter", "IPython", "torch", "torchvision", "cv2", "pyarrow", "pandas", "PIL", "jupyter", "notebook", "sympy"])
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name="VisorGuanayes",
          console=False, upx=False)
coll = COLLECT(exe, a.binaries, a.datas, name="VisorGuanayes", upx=False)
