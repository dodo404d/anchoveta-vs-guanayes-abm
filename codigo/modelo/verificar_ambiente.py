"""
Verificación del ambiente (fase 1) y figuras de control.

1. Comprueba las consultas básicas del ambiente en los tres escenarios.
2. Figura f01_perfiles_escenarios.png: temperatura por profundidad, oxiclina de
   cada escenario y alcance de buceo del guanay y del piquero; además, el
   oxígeno medido en las botellas de IMARPE.
3. Figura f01_plancton.png: corte vertical del campo de plancton.

Uso: python verificar_ambiente.py   (desde codigo/modelo/)
"""

import os
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import parametros as P
from ambiente import Ambiente

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "datos"))
import procesar_perfiles as datos  # noqa: E402

CARPETA_FIGURAS = os.path.join(P.RAIZ_PROYECTO, "figuras")
COLORES = {"normal": "#1f77b4", "nino_moderado": "#ff7f0e", "nino_fuerte": "#d62728"}
NOMBRES = {"normal": "Normal", "nino_moderado": "El Niño moderado", "nino_fuerte": "El Niño fuerte"}


def comprobar(condicion, mensaje):
    """Imprime OK o FALLA según la condición y devuelve el resultado."""
    print(("OK    " if condicion else "FALLA ") + mensaje)
    return condicion


def verificar_consultas():
    """Pruebas de las consultas del ambiente; devuelve True si todas pasan."""
    resultados = []
    for escenario in P.ESCENARIOS:
        amb = Ambiente(escenario, np.random.default_rng(0))
        puntos = np.array([[100.0, 100.0, -5.0], [100.0, 100.0, 10.0], [100.0, 100.0, -300.0]])
        resultados.append(comprobar(list(amb.es_agua(puntos)) == [True, False, False],
                                    f"{escenario}: es_agua distingue agua, aire y bajo el fondo"))
        resultados.append(comprobar(list(amb.es_aire(puntos)) == [False, True, False],
                                    f"{escenario}: es_aire"))
        zo = amb.profundidad_oxiclina
        resultados.append(comprobar(bool(amb.esta_sobre_oxiclina(-(zo - 1))) and not bool(amb.esta_sobre_oxiclina(-(zo + 1))),
                                    f"{escenario}: oxiclina a {zo:.0f} m"))
        resultados.append(comprobar(amb.empuje_oxiclina(-1.0) == 0.0 and amb.empuje_oxiclina(-zo) == 1.0,
                                    f"{escenario}: empuje 0 en superficie y 1 en la oxiclina"))
        t_sup = float(amb.temperatura(0.0))
        t_100 = float(amb.temperatura(-100.0))
        resultados.append(comprobar(t_sup > t_100, f"{escenario}: {t_sup:.1f} °C en superficie > {t_100:.1f} °C a 100 m"))
        # Límites: un pez fuera del agua vuelve al volumen
        pos = np.array([[-5.0, 50.0, -10.0], [50.0, 50.0, 3.0], [50.0, 50.0, -(amb.profundidad_fondo + 5.0)]])
        dirs = np.array([[-1.0, 0.0, 0.0], [0.0, 0.0, 1.0], [0.0, 0.0, -1.0]])
        pos2, dirs2 = amb.limitar_peces(pos, dirs)
        resultados.append(comprobar(bool(np.all(amb.es_agua(pos2))) and pos2[0, 0] >= 0,
                                    f"{escenario}: limitar_peces devuelve a los peces al agua"))
        # Plancton: no hay debajo de la oxiclina, se consume y se recupera
        # Piso: la oxiclina si está sobre el fondo; si no, el fondo y no hay agua sin oxígeno
        piso = amb.piso()
        resultados.append(comprobar(piso == min(zo, amb.profundidad_fondo) and
                                    amb.hay_zona_sin_oxigeno() == (zo < amb.profundidad_fondo),
                                    f"{escenario}: piso a {piso:.0f} m (oxiclina {zo:.0f} m, fondo {amb.profundidad_fondo:.0f} m)"))
        if amb.hay_zona_sin_oxigeno():
            bajo = amb.concentracion_plancton(np.array([[300.0, 300.0, -(zo + 6)]]))[0]
            resultados.append(comprobar(bajo == 0.0, f"{escenario}: sin plancton bajo la oxiclina"))
        else:
            cerca_fondo = amb.concentracion_plancton(np.array([[300.0, 300.0, -(amb.profundidad_fondo - 3)]]))[0]
            resultados.append(comprobar(cerca_fondo > 0.0, f"{escenario}: oxiclina bajo el fondo, hay plancton hasta el fondo"))
        x_p, y_p = amb.centros_parches[0]
        punto = np.array([[x_p, y_p, -2.0]])
        antes = amb.concentracion_plancton(punto)[0]
        amb.consumir_plancton(np.repeat(punto, 50, axis=0), 0.1)
        despues = amb.concentracion_plancton(punto)[0]
        for _ in range(600):
            amb.actualizar(1.0)
        recuperado = amb.concentracion_plancton(punto)[0]
        resultados.append(comprobar(despues < antes and despues < recuperado <= antes + 1e-9,
                                    f"{escenario}: plancton {antes:.2f} -> {despues:.2f} -> {recuperado:.2f} en 10 min"))
        resultados.append(comprobar(amb.es_de_dia(), f"{escenario}: a las {amb.hora_del_dia():.2f} h es de día"))
    amb = Ambiente("normal", np.random.default_rng(0))
    amb.tiempo = 12 * 3600.0
    resultados.append(comprobar(not amb.es_de_dia(), f"19 h ({amb.hora_del_dia():.0f} h): es de noche"))
    return all(resultados)


def figura_perfiles():
    """Temperatura y oxígeno por profundidad con oxiclinas y alcance de buceo."""
    figura, (eje_t, eje_o, eje_h) = plt.subplots(1, 3, figsize=(15, 6.5))
    z = np.arange(0, 251, 1)
    for escenario in P.ESCENARIOS:
        amb = Ambiente(escenario, np.random.default_rng(0))
        eje_t.plot(amb.temperatura(-z), z, color=COLORES[escenario], label=NOMBRES[escenario])
        eje_t.axhline(amb.profundidad_oxiclina, color=COLORES[escenario], linestyle="--", linewidth=1)
    # La climatología WOA23 no está en el repositorio (17 MB): si falta, la
    # figura sale sin esa curva y se avisa cómo bajarla
    ruta_woa = os.path.join(datos.CRUDOS, "woa23", "woa23_decav_t00an01.csv.gz")
    if os.path.exists(ruta_woa):
        perfiles = datos.leer_woa("woa23_decav_t00an01.csv.gz")
        eje_t.plot(perfiles[1], perfiles[0], color="gray", linestyle=":", label="Climatología WOA23")
    else:
        print("Aviso: falta la climatología WOA23; la figura sale sin esa curva. "
              "Para incluirla: python codigo/datos/descargar_perfiles.py")
    for especie, estilo in [("guanay", "-"), ("piquero", "-.")]:
        eje_t.axhspan(0, P.BUCEO_MAXIMO[especie], color="green", alpha=0.08 if especie == "guanay" else 0.15)
        eje_t.text(11.2, P.BUCEO_MAXIMO[especie] - 1.5, f"buceo máx. {especie} {P.BUCEO_MAXIMO[especie]:.0f} m",
                   fontsize=8, color="green")
    eje_t.set_ylim(250, 0)
    eje_t.set_xlabel("Temperatura (°C)")
    eje_t.set_ylabel("Profundidad (m)")
    eje_t.set_title("Temperatura y oxiclina (líneas discontinuas)")
    eje_t.legend(fontsize=8, loc="lower right")

    # Oxígeno medido en las botellas de IMARPE (0-100 m)
    umbral = datos.UMBRAL_OXICLINA_ML * datos.MICROMOL_POR_ML
    for estacion, color in [("Callao_0796_5", COLORES["normal"]), ("Callao_0697_11", COLORES["nino_fuerte"]),
                            ("Callao_0997_5", "#9467bd")]:
        prof, _, o2 = datos.leer_botella(datos.ESTACIONES[estacion])
        eje_o.plot(o2, prof, marker="o", color=color, label=estacion)
    eje_o.axvline(umbral, color="black", linestyle="--", linewidth=1)
    eje_o.text(umbral + 3, 5, "0.8 mL/L\n(Bertrand 2010)", fontsize=8)
    eje_o.set_ylim(105, 0)
    eje_o.set_xlabel("O$_2$ (µmol/L)")
    eje_o.set_title("Oxígeno medido (IMARPE, PANGAEA)")
    eje_o.legend(fontsize=8, loc="lower right")

    # Fracción de la columna habitable al alcance de cada ave
    escenarios = list(P.ESCENARIOS)
    ancho = 0.35
    for indice, especie in enumerate(["guanay", "piquero"]):
        fracciones = []
        for escenario in escenarios:
            zo = P.ESCENARIOS[escenario]["profundidad_oxiclina"]
            fracciones.append(min(1.0, P.BUCEO_MAXIMO[especie] / zo))
        posiciones = np.arange(len(escenarios)) + (indice - 0.5) * ancho
        barras = eje_h.bar(posiciones, fracciones, ancho, label=especie)
        for barra, valor in zip(barras, fracciones):
            eje_h.text(barra.get_x() + barra.get_width() / 2, valor + 0.01, f"{valor:.2f}", ha="center", fontsize=8)
    eje_h.set_xticks(range(len(escenarios)))
    eje_h.set_xticklabels([NOMBRES[e] for e in escenarios])
    eje_h.set_ylim(0, 1)
    eje_h.set_ylabel("Fracción de la capa habitable al alcance del buceo")
    eje_h.set_title("Geometría del hábitat (no es un resultado)")
    eje_h.legend(fontsize=8)

    figura.tight_layout()
    ruta = os.path.join(CARPETA_FIGURAS, "f01_perfiles_escenarios.png")
    figura.savefig(ruta, dpi=150)
    plt.close(figura)
    print("Figura:", os.path.normpath(ruta))


def figura_plancton():
    """Corte vertical x-z del plancton por el primer parche, en normal y en El Niño fuerte."""
    figura, ejes = plt.subplots(1, 2, figsize=(13, 4.5), sharey=True)
    for eje, escenario in zip(ejes, ["normal", "nino_fuerte"]):
        amb = Ambiente(escenario, np.random.default_rng(1))
        _, y_p = amb.centros_parches[0]
        j = min(int(y_p / amb.celda_h), amb.ny - 1)
        corte = amb.plancton[:, j, :].T
        imagen = eje.imshow(corte, aspect="auto", origin="upper", cmap="viridis",
                            extent=[0, amb.largo_x, amb.profundidad_fondo, 0])
        eje.axhline(amb.profundidad_oxiclina, color="white", linestyle="--", linewidth=1)
        eje.set_title(f"Plancton, {NOMBRES[escenario]} (corte en y = {y_p:.0f} m)")
        eje.set_xlabel("x (m)")
    ejes[0].set_ylabel("Profundidad (m)")
    figura.colorbar(imagen, ax=ejes, label="Concentración (adimensional)")
    ruta = os.path.join(CARPETA_FIGURAS, "f01_plancton.png")
    figura.savefig(ruta, dpi=150)
    plt.close(figura)
    print("Figura:", os.path.normpath(ruta))


def main():
    """Ejecuta la verificación y genera las figuras."""
    todo_bien = verificar_consultas()
    figura_perfiles()
    figura_plancton()
    print("RESULTADO:", "todas las pruebas pasan" if todo_bien else "hay fallas")


if __name__ == "__main__":
    main()
