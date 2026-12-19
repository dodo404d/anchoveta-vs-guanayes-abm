"""
Puente entre el modelo (codigo/modelo/) y la página web.

Corre dentro del navegador con Pyodide. Maneja la simulación igual que el visor
de escritorio (codigo/visor/visor.py): El Niño cambia en vivo de a poco, la
ventana del guanay, la migración a la costa, los saltos en el tiempo y las
series de las gráficas. El modelo es el mismo código, sin cambios.
"""
import numpy as np

import parametros as P
from anchoveta import EMIGRAR
from aves import MUERTA
from simulacion import Simulacion

# Mismos valores que el visor de escritorio
CAMBIO_NINO_POR_PASO = 0.005
INTENSIDAD_ESCENARIO = {"normal": 0.0, "nino_moderado": 0.5, "nino_fuerte": 1.0}
INTENSIDAD_VENTANA_GUANAY = 0.475
TEMPERATURA_EVITADA = P.ANCHOVETA["temperatura_maxima"] - P.ANCHOVETA["anticipacion_temperatura"]
MARGEN_MIGRACION = 10.0
PASOS_ENTRE_MUESTRAS_GRAFICA = 10      # una muestra por segundo simulado
NUMERO_AVES = 60
SEMILLA = 1


class Puente:
    """Estado de la simulación que ve la página."""

    def __init__(self):
        self.intensidad = 0.0
        self.intensidad_objetivo = 0.0
        self.hora_inicio = P.CICLO_DIA["hora_inicial"]
        self.realce = True
        self.contagio = True
        self.aprendizaje = True
        self.crear()

    # ------------------------------------------------------------------
    def escenario_exacto(self, intensidad):
        """Nombre del escenario fijo si la intensidad es 0, 0.5 o 1; si no, None."""
        for escenario, valor in INTENSIDAD_ESCENARIO.items():
            if abs(intensidad - valor) < 1e-9:
                return escenario
        return None

    def crear(self):
        """Crea la simulación con la intensidad y las opciones actuales."""
        P.CICLO_DIA["hora_inicial"] = self.hora_inicio
        self.intensidad = self.intensidad_objetivo
        escenario = self.escenario_exacto(self.intensidad)
        self.sim = Simulacion(escenario or "normal", NUMERO_AVES, semilla=SEMILLA,
                              realce=self.realce, contagio=self.contagio, aprendizaje=self.aprendizaje,
                              intensidad=None if escenario else self.intensidad, inicio_habitable=True)
        self.isoterma = self.sim.ambiente.profundidad_isoterma(TEMPERATURA_EVITADA)
        self.pasos = 0
        self.series = {"minuto": [], "profundidad": [], "guanay": [], "piquero": [], "energia": []}
        self.marcas = []
        self.registrar()

    def registrar(self):
        """Una muestra de las gráficas."""
        sim = self.sim
        vivas = sim.aves.estados != MUERTA
        por_especie = sim.capturas_por_especie()
        self.series["minuto"].append(sim.tiempo / 60.0)
        self.series["profundidad"].append(sim.profundidad_media())
        self.series["guanay"].append(por_especie["guanay"])
        self.series["piquero"].append(por_especie["piquero"])
        self.series["energia"].append(float(sim.aves.energia[vivas].mean()) if np.any(vivas) else 0.0)

    def avanzar(self, pasos):
        """Avanza la simulación los pasos pedidos."""
        for _ in range(int(pasos)):
            self._acercar_intensidad()
            self.sim.paso()
            self.pasos += 1
            if self.pasos % PASOS_ENTRE_MUESTRAS_GRAFICA == 0:
                self.registrar()

    def _acercar_intensidad(self):
        """Un paso del cambio gradual de El Niño hacia la intensidad elegida."""
        diferencia = self.intensidad_objetivo - self.intensidad
        if abs(diferencia) < 1e-9:
            return
        self.intensidad += max(min(diferencia, CAMBIO_NINO_POR_PASO), -CAMBIO_NINO_POR_PASO)
        if abs(self.intensidad_objetivo - self.intensidad) < 1e-9:
            self.intensidad = self.intensidad_objetivo
        self.sim.ambiente.cambiar_intensidad(self.intensidad)
        self.isoterma = self.sim.ambiente.profundidad_isoterma(TEMPERATURA_EVITADA)

    def completar_cambio_nino(self):
        """Termina de golpe un cambio gradual de El Niño."""
        if abs(self.intensidad_objetivo - self.intensidad) > 1e-9:
            self.intensidad = self.intensidad_objetivo
            self.sim.ambiente.cambiar_intensidad(self.intensidad)
            self.isoterma = self.sim.ambiente.profundidad_isoterma(TEMPERATURA_EVITADA)

    # ------------------------------------------------------------------
    # Acciones de los botones
    # ------------------------------------------------------------------
    def elegir_intensidad(self, valor):
        """El ambiente cambia en vivo hacia esta intensidad."""
        valor = float(valor)
        if abs(valor - self.intensidad_objetivo) > 1e-9:
            self.intensidad_objetivo = valor
            self.marcas.append([self.sim.tiempo / 60.0, f"El Niño {valor:.3g}"])

    def ventana_guanay(self):
        self.elegir_intensidad(INTENSIDAD_VENTANA_GUANAY)

    def elegir_hora(self, hora):
        """Hora de inicio (reinicia)."""
        self.hora_inicio = float(hora)
        self.crear()

    def alternar(self, regla):
        """Activa o desactiva una regla: realce, contagio o aprendizaje."""
        if regla == "realce":
            self.realce = not self.realce
            self.sim.aves.realce = self.realce
        elif regla == "contagio":
            self.contagio = not self.contagio
            for cardumen in self.sim.cardumenes:
                cardumen.contagio = self.contagio
        elif regla == "aprendizaje":
            self.aprendizaje = not self.aprendizaje
            self.sim.aves.aprendizaje = self.aprendizaje

    def saltar_horas(self, horas):
        """Adelanta el reloj sin simular (Simulacion.saltar)."""
        self.completar_cambio_nino()
        self.sim.saltar(float(horas) * 3600.0)
        self.marcas.append([self.sim.tiempo / 60.0, f"salto +{float(horas):g} h"])
        self.registrar()

    def migracion(self):
        """Pasa a El Niño fuerte y salta hasta poco antes de que la anchoveta se vaya."""
        if self.sim.ambiente.hay_refugio(P.ANCHOVETA["temperatura_maxima"], espesor=0.0):
            self.elegir_intensidad(1.0)
        self.completar_cambio_nino()
        segundos = self.sim.segundos_hasta_la_salida(MARGEN_MIGRACION)
        if segundos is None:
            return False
        if segundos > 0.0:
            self.sim.saltar(segundos)
            self.marcas.append([self.sim.tiempo / 60.0, f"migración (+{segundos / 3600.0:.1f} h)"])
            self.registrar()
        return True

    # ------------------------------------------------------------------
    # Lo que dibuja la página
    # ------------------------------------------------------------------
    def peces(self):
        """Arreglo plano: x, y, z, dx, dy, dz, estado por cada anchoveta-agente."""
        partes = [np.column_stack([c.posiciones, c.direcciones, c.estados]) for c in self.sim.cardumenes
                  if c.numero > 0]
        if not partes:
            return np.zeros(0, dtype=np.float32)
        return np.concatenate(partes).astype(np.float32).ravel()

    def aves(self):
        """Arreglo plano: x, y, z, rumbo, estado, especie (0 guanay, 1 piquero), subiendo."""
        a = self.sim.aves
        return np.column_stack([a.posiciones, a.rumbo, a.estados, a.especie == "piquero",
                                a.subiendo]).astype(np.float32).ravel()

    def estado(self):
        """Datos del ambiente y del reloj para la escena y los paneles."""
        sim, amb = self.sim, self.sim.ambiente
        aves = sim.aves
        return {
            "tiempo": sim.tiempo,
            "hora": amb.hora_del_dia(),
            "de_dia": bool(amb.es_de_dia()),
            "intensidad": self.intensidad,
            "objetivo": self.intensidad_objetivo,
            "escenario": self.escenario_exacto(self.intensidad),
            "isoterma": None if self.isoterma is None else float(self.isoterma),
            "oxiclina": float(amb.profundidad_oxiclina),
            "sin_oxigeno": bool(amb.hay_zona_sin_oxigeno()),
            "piso": float(amb.piso()),
            "fondo": float(amb.profundidad_fondo),
            "peces": int(sim.total_peces()),
            "peces_afuera": int(sim.peces_afuera()),
            "aves_vivas": int(np.sum(aves.estados != MUERTA)),
            "capturas": {k: float(v) for k, v in sim.capturas_por_especie().items()},
            "profundidad": float(sim.profundidad_media()),
            "realce": self.realce, "contagio": self.contagio, "aprendizaje": self.aprendizaje,
            "hora_inicio": self.hora_inicio,
            "emigrando": int(sum(int(np.sum(c.estados == EMIGRAR)) for c in sim.cardumenes if c.numero > 0)),
        }

    def constantes(self):
        """Medidas fijas de la escena."""
        amb = self.sim.ambiente
        return {
            "largo_x": amb.largo_x, "ancho_y": amb.ancho_y, "altura_aire": amb.altura_aire,
            "isla": [P.ISLA["x"], P.ISLA["y"], P.ISLA["radio"]],
            "buceo": {e: P.ESPECIES[e]["buceo_maximo"] for e in ("guanay", "piquero")},
            "amanecer": P.CICLO_DIA["hora_amanecer"], "horas_de_luz": P.CICLO_DIA["horas_de_luz"],
            "temperatura_evitada": TEMPERATURA_EVITADA,
            "ventana": INTENSIDAD_VENTANA_GUANAY,
        }
