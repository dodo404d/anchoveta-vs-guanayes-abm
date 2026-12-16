"""
Comprueba que los diagramas de figuras/automatas/ están completos: corre el
modelo, anota cada cambio de estado de cada agente y revisa que todos sean
flechas dibujadas (y cuenta cuántas veces se usó cada una).

Corridas: año normal (15 min de día) y El Niño fuerte con saltos en el tiempo
hasta que las anchovetas se van a la costa y, de vuelta en año normal, entran;
y la ventana del guanay (intensidad 0.475).

Ejecutar desde la raíz del proyecto:
    python codigo/automatas/verificar_automatas.py
"""

import os
import sys
from collections import Counter

RAIZ = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(RAIZ, "codigo", "modelo"))

import numpy as np

from anchoveta import NOMBRES_ESTADOS as ESTADOS_PEZ
from aves import NOMBRES_ESTADOS as ESTADOS_AVE
from simulacion import Simulacion

# Flechas del diagrama de la anchoveta (sin contar los bucles, que siempre valen)
SIN_ALARMA = {"NADAR", "COMER", "PROFUNDIZAR"}
FLECHAS_PEZ = set()
for origen in SIN_ALARMA:
    for destino in SIN_ALARMA | {"HUIR", "EMIGRAR"}:
        FLECHAS_PEZ.add((origen, destino))
for destino in SIN_ALARMA | {"EMIGRAR"}:
    FLECHAS_PEZ.add(("HUIR", destino))
FLECHAS_PEZ |= {("EMIGRAR", "HUIR"), ("EMIGRAR", "AFUERA"), ("AFUERA", "NADAR")}

# Flechas del diagrama de las aves
FLECHAS_AVE = {
    ("BUSCAR", "RECLUTAR"), ("BUSCAR", "ZAMBULLIRSE"), ("BUSCAR", "VOLVER"),
    ("RECLUTAR", "BUSCAR"), ("RECLUTAR", "ZAMBULLIRSE"), ("RECLUTAR", "VOLVER"),
    ("ZAMBULLIRSE", "BUSCAR"), ("ZAMBULLIRSE", "VOLVER"),
    ("VOLVER", "DESCANSAR"), ("DESCANSAR", "BUSCAR"),
}
# En un mismo paso el ave puede encadenar dos flechas del diagrama: decide
# volver y llega a la isla (pasa por VOLVER), o sale a la altura de vuelo y ya
# es de noche. Se aceptan si las dos flechas existen.
VIVOS = ["BUSCAR", "RECLUTAR", "ZAMBULLIRSE", "VOLVER", "DESCANSAR"]


def flecha_valida_ave(origen, destino):
    """True si el cambio es una flecha del diagrama o dos seguidas dentro del mismo paso."""
    if origen == destino or destino == "MUERTA" or (origen, destino) in FLECHAS_AVE:
        return True
    for medio in VIVOS:
        if (origen, medio) in FLECHAS_AVE and (medio, destino) in FLECHAS_AVE:
            return True
    return False


def registrar_peces(sim, previos, cambios):
    """
    Anota los cambios de estado de las anchovetas-agente. Cada agente se sigue
    por su posición en el arreglo mientras su cardumen no cambie de tamaño
    (si un agente sale, se agota o entra, ese paso no se compara).
    """
    actuales = []
    for k, cardumen in enumerate(sim.cardumenes):
        nombres = [ESTADOS_PEZ[e] for e in cardumen.estados]
        actuales.append(nombres)
        if previos is not None and len(previos[k]) == len(nombres):
            for antes, ahora in zip(previos[k], nombres):
                if antes != ahora:
                    cambios[(antes, ahora)] += 1
    return actuales


def registrar_aves(sim, previos, cambios):
    """Anota los cambios de estado de cada ave (las aves no cambian de índice)."""
    actuales = [ESTADOS_AVE[e] for e in sim.aves.estados]
    if previos is not None:
        for antes, ahora in zip(previos, actuales):
            if antes != ahora:
                cambios[(antes, ahora)] += 1
    return actuales


def correr(sim, pasos, cambios_pez, cambios_ave):
    """Avanza la simulación y anota los cambios de estado."""
    peces = registrar_peces(sim, None, cambios_pez)
    aves = registrar_aves(sim, None, cambios_ave)
    for _ in range(pasos):
        afuera_antes = sum(len(c.afuera) for c in sim.cardumenes)
        sim.paso()
        afuera_despues = sum(len(c.afuera) for c in sim.cardumenes)
        if afuera_despues > afuera_antes:
            cambios_pez[("EMIGRAR", "AFUERA")] += afuera_despues - afuera_antes
        elif afuera_despues < afuera_antes:
            cambios_pez[("AFUERA", "NADAR")] += afuera_antes - afuera_despues
        peces = registrar_peces(sim, peces, cambios_pez)
        aves = registrar_aves(sim, aves, cambios_ave)


def main():
    cambios_pez, cambios_ave = Counter(), Counter()

    # 1. Año normal: 15 min de día con 60 aves
    sim = Simulacion("normal", 60, semilla=1, inicio_habitable=True)
    correr(sim, 9000, cambios_pez, cambios_ave)

    # 2. Hasta la noche: las aves vuelven a la isla y descansan
    sim.saltar(11.0 * 3600.0)
    correr(sim, 3000, cambios_pez, cambios_ave)

    # 3. El Niño fuerte: se salta hasta 10 s antes de la salida y se mira la salida
    sim = Simulacion("normal", 60, semilla=2, inicio_habitable=True)
    sim.ambiente.cambiar_intensidad(1.0)
    sim.saltar(sim.segundos_hasta_la_salida(10.0))
    correr(sim, 3000, cambios_pez, cambios_ave)

    # 4. De vuelta en año normal: los cardúmenes que salieron vuelven a entrar
    sim.ambiente.cambiar_intensidad(0.0)
    correr(sim, 7000, cambios_pez, cambios_ave)

    # 5. Ventana del guanay (intensidad 0.475): el cardumen baja y sube en el borde de 19 °C
    sim = Simulacion("normal", 60, semilla=3, intensidad=0.475, inicio_habitable=True)
    correr(sim, 3000, cambios_pez, cambios_ave)

    bien = True
    for nombre, cambios, es_valida in (
            ("anchoveta", cambios_pez, lambda o, d: (o, d) in FLECHAS_PEZ),
            ("aves", cambios_ave, flecha_valida_ave)):
        print(f"\n{nombre}: cambios de estado observados")
        for (origen, destino), veces in sorted(cambios.items()):
            valida = es_valida(origen, destino)
            bien &= valida
            print(f"  {origen:>12} -> {destino:<12} {veces:>8}  {'dibujada' if valida else 'NO ESTÁ EN EL DIAGRAMA'}")
    dibujadas_pez = {f for f in FLECHAS_PEZ - set(cambios_pez) if f[0] != f[1]}
    dibujadas_ave = FLECHAS_AVE - set(cambios_ave)
    print("\nflechas dibujadas que no se vieron en estas corridas:")
    print("  anchoveta:", sorted(dibujadas_pez) or "ninguna")
    print("  aves:", sorted(dibujadas_ave) or "ninguna")
    print("\n" + ("todos los cambios observados están en los diagramas" if bien
                  else "HAY CAMBIOS QUE NO ESTÁN EN LOS DIAGRAMAS"))
    return 0 if bien else 1


if __name__ == "__main__":
    np.seterr(all="ignore")
    sys.exit(main())
