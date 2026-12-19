"""Lanzador del visor para el .exe: ejecuta codigo/visor/visor.py empaquetado."""
import os
import runpy
import sys

# Importes explícitos para que PyInstaller empaquete las dependencias del visor.
import numpy  # noqa: F401
import scipy.sparse  # noqa: F401
import scipy.sparse.csgraph  # noqa: F401
import scipy.spatial  # noqa: F401
import pygame  # noqa: F401
import OpenGL.GL  # noqa: F401
import OpenGL.GLU  # noqa: F401
import imgui_bundle  # noqa: F401
from imgui_bundle import imgui, implot  # noqa: F401
from imgui_bundle.python_backends import pygame_backend  # noqa: F401

BASE = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
VISOR = os.path.join(BASE, "codigo", "visor", "visor.py")
sys.path.insert(0, os.path.dirname(VISOR))
sys.argv[0] = VISOR
runpy.run_path(VISOR, run_name="__main__")
