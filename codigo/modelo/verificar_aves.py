"""
Comprobaciones de las aves y de la simulación completa (fase 4).

Ejecutar desde codigo/modelo/:  python verificar_aves.py
"""

import numpy as np

import parametros as P
from ambiente import Ambiente
from anchoveta import Cardumen
from aves import Aves, RECLUTAR, ZAMBULLIRSE, VOLVER, DESCANSAR, MUERTA
from simulacion import Simulacion


def comprobar(condicion, mensaje, fallos):
    """Imprime el resultado de una comprobación y anota si falló."""
    print(("OK    " if condicion else "FALLA ") + mensaje)
    if not condicion:
        fallos.append(mensaje)


def ave_sobre(ambiente, cardumen, especie="guanay", **opciones):
    """Una sola ave de la especie pedida, justo encima del centro del cardumen."""
    q = dict(P.AVES)
    q["fraccion_guanay"] = 1.0 if especie == "guanay" else 0.0
    aves = Aves(ambiente, np.random.default_rng(0), 1, q=q, **opciones)
    centro = cardumen.posiciones.mean(axis=0)
    aves.posiciones[0] = (centro[0], centro[1], q["altura_vuelo"])
    return aves


def main():
    """Corre todas las comprobaciones."""
    fallos = []
    dt = P.CARDUMEN["paso_tiempo"]
    normal = Ambiente("normal", np.random.default_rng(1))

    # 1. Superindividuos: capturar resta un pez; sin peces, el agente sale
    cardumen = Cardumen(normal, np.random.default_rng(2), numero=20, centro=(300.0, 300.0, -5.0))
    cardumen.capturar_pez(3)
    comprobar(cardumen.peces[3] == P.CARDUMEN["peces_por_agente"] - 1 and cardumen.numero == 20,
              "una captura resta una anchoveta al superindividuo", fallos)
    cardumen.peces[5] = 1
    cardumen.capturar_pez(5)
    comprobar(cardumen.numero == 19, "un superindividuo sin peces sale del modelo", fallos)

    # 2. Profundidad útil: el guanay no ve un cardumen a 45 m; sí a 5 m
    for profundidad, debe_ver in ((45.0, False), (5.0, True)):
        ambiente = Ambiente("nino_fuerte" if profundidad > 40 else "normal", np.random.default_rng(3))
        cardumen = Cardumen(ambiente, np.random.default_rng(4), numero=30, centro=(300.0, 300.0, -profundidad))
        aves = ave_sobre(ambiente, cardumen)
        aves.paso([cardumen], dt, 0.0)
        comprobar((aves.estados[0] == ZAMBULLIRSE) == debe_ver,
                  f"guanay sobre un cardumen a {profundidad:.0f} m: {'se zambulle' if debe_ver else 'no lo ve'}", fallos)

    # 3. Buceo: captura, no pasa de su buceo máximo y sube
    for especie in ("guanay", "piquero"):
        cardumen = Cardumen(normal, np.random.default_rng(5), numero=50, centro=(300.0, 300.0, -4.0))
        aves = ave_sobre(normal, cardumen, especie)
        minimo = 0.0
        for paso in range(600):
            cardumen.paso(aves.amenazas())
            for k, i in sorted(aves.paso([cardumen], dt, paso * dt), key=lambda c: -c[1]):
                cardumen.capturar_pez(i)
            minimo = min(minimo, aves.posiciones[0, 2])
        comprobar(aves.capturas[0] > 0, f"el {especie} captura anchovetas ({aves.capturas[0]} en 60 s)", fallos)
        comprobar(-minimo <= P.ESPECIES[especie]["buceo_maximo"] + 1e-9,
                  f"el {especie} no baja de {P.ESPECIES[especie]['buceo_maximo']:.0f} m (mínimo {minimo:.1f} m)", fallos)

    # 4. Memoria: tras capturar recuerda la zona; sin memoria, no
    for memoria in (True, False):
        cardumen = Cardumen(normal, np.random.default_rng(6), numero=50, centro=(300.0, 300.0, -4.0))
        aves = ave_sobre(normal, cardumen, memoria=memoria)
        for paso in range(300):
            cardumen.paso(aves.amenazas())
            aves.paso([cardumen], dt, paso * dt)
            if aves.capturas[0] > 0:
                break
        recuerda = aves.recuerdo[0] > 0
        comprobar(recuerda == memoria, f"{'con' if memoria else 'sin'} memoria: recuerda la zona = {recuerda}", fallos)

    # 5. Buche lleno: vuelve a la isla, descansa y vacía el buche
    cardumen = Cardumen(normal, np.random.default_rng(7), numero=10, centro=(500.0, 300.0, -5.0))
    aves = ave_sobre(normal, cardumen)
    aves.buche[0] = P.AVES["capacidad_buche"]
    aves.posiciones[0] = (300.0, 300.0, P.AVES["altura_vuelo"])
    estados = set()
    for paso in range(int(60 / dt)):
        aves.paso([cardumen], dt, paso * dt)
        estados.add(int(aves.estados[0]))
    comprobar(VOLVER in estados and aves.estados[0] == DESCANSAR and aves.buche[0] == 0,
              "con el buche lleno vuelve a la isla, descansa y vacía el buche", fallos)

    # 6. De noche vuelve a la isla
    noche = Ambiente("normal", np.random.default_rng(8))
    noche.tiempo = (22.0 - P.CICLO_DIA["hora_inicial"]) * 3600.0
    cardumen = Cardumen(noche, np.random.default_rng(9), numero=10, centro=(500.0, 300.0, -5.0))
    aves = Aves(noche, np.random.default_rng(10), 5)
    aves.posiciones[:, 0] = 300.0
    aves.paso([cardumen], dt, 0.0)
    comprobar(np.all(aves.estados == VOLVER), "de noche todas vuelven a la isla", fallos)

    # 7. Energía: sin energía muere
    aves = Aves(normal, np.random.default_rng(11), 3)
    aves.energia[1] = 1e-9
    aves.paso([cardumen], dt, 0.0)
    comprobar(aves.estados[1] == MUERTA and aves.vivas() == 2, "un ave sin energía muere", fallos)

    # 8. Realce local: sin realce nunca recluta; con realce, sí
    for realce in (False, True):
        sim = Simulacion("normal", 30, semilla=12, realce=realce)
        reclutaron = False
        for _ in range(1500):
            sim.paso()
            reclutaron = reclutaron or bool(np.any(sim.aves.estados == RECLUTAR))
        comprobar(reclutaron == realce, f"{'con' if realce else 'sin'} realce: hay aves reclutando = {reclutaron}", fallos)

    # 9. Percepción social limitada: un ave lejos de la que se zambulle no la ve
    ambiente = Ambiente("normal", np.random.default_rng(14))
    q = dict(P.AVES)
    aves = Aves(ambiente, np.random.default_rng(15), 3, q=q)
    aves.posiciones[:] = [(300.0, 300.0, q["altura_vuelo"]), (300.0 + 0.5 * q["radio_social"], 300.0, q["altura_vuelo"]),
                          (300.0 - 1.5 * q["radio_social"], 300.0, q["altura_vuelo"])]
    aves.estados[:] = [ZAMBULLIRSE, 0, 0]
    aves.posiciones[0, 2] = -1.0
    lejos = Cardumen(ambiente, np.random.default_rng(16), numero=10, centro=(590.0, 10.0, -5.0))
    aves.paso([lejos], dt, 0.0)
    comprobar(aves.estados[1] == RECLUTAR and aves.estados[2] != RECLUTAR,
              "realce local: recluta el ave cercana y no la que está a más del radio social", fallos)

    # 10. Bandadas por cercanía: dos grupos separados cuentan como dos bandadas
    sim = Simulacion("normal", 6, semilla=17)
    sim.aves.estados[:] = ZAMBULLIRSE
    sim.aves.posiciones[:, :2] = [(100, 100), (105, 100), (110, 100), (400, 400), (402, 400), (550, 50)]
    comprobar(sorted(sim.bandadas()) == [1, 2, 3], f"bandadas por cercanía: {sorted(sim.bandadas())} = [1, 2, 3]", fallos)

    # 11. La simulación completa corre en los tres escenarios y respeta los límites
    for escenario in P.ESCENARIOS:
        sim = Simulacion(escenario, 20, semilla=13)
        for _ in range(600):
            sim.paso()
        dentro = all(np.all((c.posiciones[:, 2] <= -0.5) & (c.posiciones[:, 2] >= -sim.ambiente.profundidad_oxiclina))
                     for c in sim.cardumenes)
        comprobar(dentro and sim.aves.vivas() == 20, f"{escenario}: simulación de 60 s sin errores", fallos)

    print("todas las pruebas pasan" if not fallos else f"{len(fallos)} pruebas fallan")
    return len(fallos)


if __name__ == "__main__":
    raise SystemExit(main())
