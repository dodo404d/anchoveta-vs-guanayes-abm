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

# Flechas del diagrama de la anchoveta (figuras/automatas/anchoveta.png)
FLECHAS_PEZ = {
    ("NADAR", "COMER"), ("COMER", "NADAR"),
    ("NADAR", "PROFUNDIZAR"), ("PROFUNDIZAR", "NADAR"), ("COMER", "PROFUNDIZAR"),
    ("NADAR", "HUIR"), ("COMER", "HUIR"), ("PROFUNDIZAR", "HUIR"), ("HUIR", "NADAR"),
    ("PROFUNDIZAR", "EMIGRAR"), ("EMIGRAR", "AFUERA"), ("AFUERA", "NADAR"),
}
# Flechas de los diagramas del guanay y del piquero (son las mismas)
FLECHAS_AVE = {
    ("BUSCAR", "RECLUTAR"), ("BUSCAR", "ZAMBULLIRSE"), ("BUSCAR", "VOLVER"),
    ("RECLUTAR", "BUSCAR"), ("RECLUTAR", "ZAMBULLIRSE"),
    ("ZAMBULLIRSE", "BUSCAR"), ("ZAMBULLIRSE", "VOLVER"),
    ("VOLVER", "DESCANSAR"), ("DESCANSAR", "BUSCAR"),
}
# En un mismo paso un agente puede encadenar dos flechas del diagrama. La
# anchoveta elige su estado de nuevo en cada paso: al olvidar la amenaza pasa
# por Nadar y en el mismo paso puede quedar en Comer o Profundizar. El ave puede
# decidir volver y llegar a la isla en el mismo paso, o salir del agua cuando ya
# anocheció. Se aceptan si las dos flechas existen.
ESTADOS_DIBUJADOS_PEZ = ["NADAR", "COMER", "PROFUNDIZAR", "HUIR", "EMIGRAR", "AFUERA"]
VIVOS = ["BUSCAR", "RECLUTAR", "ZAMBULLIRSE", "VOLVER", "DESCANSAR"]


def flecha_o_dos(flechas, estados, origen, destino):
    """True si el cambio es una flecha del diagrama o dos seguidas dentro del mismo paso."""
    if origen == destino or (origen, destino) in flechas:
        return True
    for medio in estados:
        if (origen, medio) in flechas and (medio, destino) in flechas:
            return True
    return False


def flecha_valida_pez(origen, destino):
    """Cambio de estado de una anchoveta."""
    return flecha_o_dos(FLECHAS_PEZ, ESTADOS_DIBUJADOS_PEZ, origen, destino)


def flecha_valida_ave(origen, destino):
    """Cambio de estado de un ave (Muerta se alcanza desde cualquier estado)."""
    return destino == "MUERTA" or flecha_o_dos(FLECHAS_AVE, VIVOS, origen, destino)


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
            ("anchoveta", cambios_pez, flecha_valida_pez),
            ("aves", cambios_ave, flecha_valida_ave)):
        print(f"\n{nombre}: cambios de estado observados")
        for (origen, destino), veces in sorted(cambios.items()):
            valida = es_valida(origen, destino)
            bien &= valida
            print(f"  {origen:>12} -> {destino:<12} {veces:>8}  {'dibujada' if valida else 'NO ESTÁ EN EL DIAGRAMA'}")
    dibujadas_pez = FLECHAS_PEZ - set(cambios_pez)
    dibujadas_ave = FLECHAS_AVE - set(cambios_ave)
    print("\nflechas dibujadas que no se vieron en estas corridas:")
    print("  anchoveta:", sorted(dibujadas_pez) or "ninguna")
    print("  aves:", sorted(dibujadas_ave) or "ninguna")
    print("\n" + ("todos los cambios observados están en los diagramas (una flecha o dos en el mismo paso)" if bien
                  else "HAY CAMBIOS QUE NO ESTÁN EN LOS DIAGRAMAS"))
    return 0 if bien else 1


if __name__ == "__main__":
    np.seterr(all="ignore")
    sys.exit(main())
