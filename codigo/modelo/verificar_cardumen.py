"""
Comprobaciones del cardumen: la regla vectorizada coincide con la regla escrita
pez por pez, el giro respeta su límite, las métricas dan lo esperado en casos
conocidos y el cardumen se queda dentro del agua habitable.

Ejecutar desde codigo/modelo/:  python verificar_cardumen.py
"""

import numpy as np

import anchoveta as A
import metricas as M
import parametros as P
from ambiente import Ambiente


def regla_con_bucles(posiciones, direcciones, rr, ro, ra, coseno_ciego):
    """La misma regla de zonas, escrita con un bucle por pez y por vecina."""
    deseada = direcciones.copy()
    for i in range(len(posiciones)):
        repulsion = np.zeros(3)
        orientacion = direcciones[i].copy()
        atraccion = np.zeros(3)
        n_r = 0
        n_o = 0
        n_a = 0
        for j in range(len(posiciones)):
            if j == i:
                continue
            diferencia = posiciones[j] - posiciones[i]
            distancia = np.linalg.norm(diferencia)
            unitario = diferencia / distancia
            if distancia < rr:
                repulsion -= unitario
                n_r += 1
            elif distancia < ra and np.dot(direcciones[i], unitario) >= coseno_ciego:
                if distancia < ro:
                    orientacion += direcciones[j]
                    n_o += 1
                else:
                    atraccion += unitario
                    n_a += 1
        if n_r > 0:
            elegida = repulsion
        elif n_o > 0 and n_a > 0:
            elegida = orientacion / np.linalg.norm(orientacion) + atraccion / np.linalg.norm(atraccion)
        elif n_o > 0:
            elegida = orientacion
        elif n_a > 0:
            elegida = atraccion
        else:
            elegida = direcciones[i]
        if np.linalg.norm(elegida) > 1e-10:
            deseada[i] = elegida / np.linalg.norm(elegida)
    return deseada


def comprobar(condicion, mensaje, fallos):
    """Imprime el resultado de una comprobación y anota si falló."""
    print(("OK    " if condicion else "FALLA ") + mensaje)
    if not condicion:
        fallos.append(mensaje)


def main():
    """Corre todas las comprobaciones."""
    fallos = []
    generador = np.random.default_rng(1)
    coseno_ciego = np.cos(np.radians(270.0) / 2.0)

    # 1. Vectorizada frente a bucles, en grupos sueltos y compactos
    for radio, dro, dra in [(3.0, 1.0, 3.0), (6.0, 1.5, 14.0), (8.0, 5.0, 10.0), (20.0, 0.0, 4.0)]:
        pos, rumbo = A.condicion_inicial(80, radio, generador)
        ro = 1.0 + dro
        rapida = A.direccion_deseada(pos, rumbo, 1.0, ro, ro + dra, coseno_ciego)
        lenta = regla_con_bucles(pos, rumbo, 1.0, ro, ro + dra, coseno_ciego)
        comprobar(np.abs(rapida - lenta).max() < 1e-8,
                  f"regla vectorizada = regla con bucles (radio {radio}, dro {dro}, dra {dra})", fallos)

    # 2. Un lote de réplicas da lo mismo que cada réplica por separado
    pos, rumbo = A.condicion_inicial(60, 6.0, generador, replicas=4)
    lote = A.direccion_deseada(pos, rumbo, 1.0, 3.0, 15.0, coseno_ciego)
    sueltas = np.stack([A.direccion_deseada(pos[r], rumbo[r], 1.0, 3.0, 15.0, coseno_ciego)
                        for r in range(4)])
    comprobar(np.abs(lote - sueltas).max() < 1e-9, "lote de réplicas = réplicas por separado", fallos)

    # 3. Límite de giro, también con rumbos opuestos
    actual = A.normalizar(generador.normal(size=(500, 3)))
    deseada = A.normalizar(generador.normal(size=(500, 3)))
    deseada[:5] = -actual[:5]
    maximo = np.radians(4.0)
    nuevo = A.girar_hacia(actual, deseada, maximo)
    angulos = np.arccos(np.clip(np.sum(actual * nuevo, axis=1), -1.0, 1.0))
    comprobar(angulos.max() <= maximo + 1e-9, "ningún pez gira más de theta*tau", fallos)
    comprobar(np.allclose(np.linalg.norm(nuevo, axis=1), 1.0), "los rumbos siguen siendo unitarios", fallos)

    # 4. Métricas en casos conocidos
    paralelos = np.tile([1.0, 0.0, 0.0], (50, 1))
    nube, _ = A.condicion_inicial(50, 5.0, generador)
    comprobar(abs(M.polarizacion(paralelos) - 1.0) < 1e-12, "rumbos paralelos: p = 1", fallos)
    angulo = np.linspace(0.0, 2 * np.pi, 60, endpoint=False)
    anillo = np.stack([np.cos(angulo), np.sin(angulo), np.zeros(60)], axis=1) * 5.0
    tangentes = np.stack([-np.sin(angulo), np.cos(angulo), np.zeros(60)], axis=1)
    comprobar(M.polarizacion(tangentes) < 1e-12 and abs(M.momento_angular(anillo, tangentes) - 1.0) < 1e-12,
              "anillo que gira: p = 0 y m = 1", fallos)
    separados = np.concatenate([nube, nube + 100.0])
    numero, _ = M.grupos(separados, np.concatenate([paralelos, paralelos]), 20.0, 360.0)
    comprobar(numero == 2, "dos nubes lejanas: 2 grupos", fallos)

    # 5. Límites del ambiente en los tres escenarios
    for escenario in P.ESCENARIOS:
        ambiente = Ambiente(escenario, np.random.default_rng(2))
        piso = ambiente.profundidad_oxiclina
        lugares = {"superficie": (300.0, 300.0, -0.6), "oxiclina": (300.0, 300.0, -piso + 0.3),
                   "esquina": (0.3, 0.3, -7.0)}
        for nombre, centro in lugares.items():
            cardumen = A.Cardumen(ambiente, np.random.default_rng(3), numero=100, centro=centro)
            dentro = True
            for _ in range(300):
                cardumen.paso()
                x, y, z = cardumen.posiciones.T
                dentro = dentro and bool(np.all((x >= 0) & (x <= ambiente.largo_x)
                                                & (y >= 0) & (y <= ambiente.ancho_y)
                                                & (z <= -0.5) & (z >= -piso)))
            comprobar(dentro, f"{escenario}: el cardumen respeta los límites ({nombre})", fallos)

    print("todas las pruebas pasan" if not fallos else f"{len(fallos)} pruebas fallan")
    return len(fallos)


if __name__ == "__main__":
    raise SystemExit(main())
