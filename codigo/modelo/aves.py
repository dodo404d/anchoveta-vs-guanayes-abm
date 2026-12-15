"""
Aves guaneras: guanay y piquero (fase 4).

Autómata de cada ave, revisado en cada paso:
  BUSCAR       vuela al azar (caminata aleatoria correlacionada) o hacia la
               última zona donde vio peces, si aún la recuerda (decisión A4)
  RECLUTAR     vuela hacia otra ave que se está zambullendo (realce local)
  ZAMBULLIRSE  baja hacia la anchoveta más cercana, sin pasar de su buceo
               máximo; captura si la alcanza; después sube
  VOLVER       buche lleno o de noche: vuela directo a la isla
  DESCANSAR    en la isla: vacía el buche y espera antes de salir de nuevo
  MUERTA       su energía llegó a cero (decisión A2)

Aprendizaje entre viajes: cada especie elige el rumbo de salida con su propia
regla, según Weimerskirch et al. (2010):
  guanay   (balsa)          toma el rumbo de los guanayes que volvieron con
                            peces en los últimos minutos (la balsa de la colonia)
  piquero  (memoria propia) vuelve al sitio de su último viaje con peces; lo
                            olvida si un viaje termina sin peces
Lo que aprende una especie no lo usa la otra.

Cada ave percibe solo lo que tiene cerca: un cardumen a menos de 40 m y a menos
de su profundidad de buceo, y a otras aves zambulléndose a menos de 150 m. Su memoria es la
última zona con peces durante unos minutos. Ninguna regla habla de bandadas.

Las reglas de decisión van con un bucle explícito por ave, en orden aleatorio
(Segovia-Juárez et al. 2004). Solo las distancias ave-pez se calculan de una vez.
"""

import numpy as np

import parametros as P

BUSCAR, RECLUTAR, ZAMBULLIRSE, VOLVER, DESCANSAR, MUERTA = range(6)
NOMBRES_ESTADOS = ["BUSCAR", "RECLUTAR", "ZAMBULLIRSE", "VOLVER", "DESCANSAR", "MUERTA"]


class Aves:
    """Todas las aves del modelo. Posiciones en metros (z > 0 en el aire)."""

    def __init__(self, ambiente, generador, numero, realce=True, memoria=True,
                 q=None, especies=P.ESPECIES, aprendizaje=True):
        """
        numero: aves-agente. realce: si ven a otras aves zambulléndose.
        memoria: si recuerdan la última zona con peces.
        aprendizaje: si usan la regla de salida de su especie (si no, salen al azar).
        """
        # Los parámetros de APRENDIZAJE que falten se toman de parametros.py
        q = dict(P.APRENDIZAJE, **(P.AVES if q is None else q))
        self.ambiente = ambiente
        self.generador = generador
        self.q = q
        self.realce = realce
        self.usa_memoria = memoria
        self.numero = numero
        guanayes = int(round(q["fraccion_guanay"] * numero))
        self.especie = np.array(["guanay"] * guanayes + ["piquero"] * (numero - guanayes))
        self.buceo_maximo = np.array([especies[e]["buceo_maximo"] for e in self.especie])
        self.velocidad_buceo = np.array([especies[e]["velocidad_buceo"] for e in self.especie])
        self.duracion_buceo = np.array([especies[e]["duracion_buceo"] for e in self.especie])
        self.aprendizaje = aprendizaje
        self.regla_salida = np.array([especies[e]["regla_salida"] for e in self.especie])

        # Todas salen de la isla, a la altura de vuelo, con rumbo mar adentro
        self.isla = np.array([P.ISLA["x"], P.ISLA["y"], q["altura_vuelo"]])
        self.posiciones = np.tile(self.isla, (numero, 1)).astype(float)
        self.rumbo = generador.uniform(-np.pi / 2, np.pi / 2, numero)
        self.estados = np.full(numero, BUSCAR)
        self.energia = np.full(numero, q["energia_inicial"])
        self.buche = np.zeros(numero, dtype=int)
        self.capturas = np.zeros(numero, dtype=int)
        self.tiempo_bajo_agua = np.zeros(numero)
        self.subiendo = np.zeros(numero, dtype=bool)
        self.descanso = np.zeros(numero)
        self.cardumen_objetivo = np.full(numero, -1)
        # Memoria: última zona con peces y segundos que le quedan de recuerdo
        self.zona_recordada = np.zeros((numero, 2))
        self.recuerdo = np.zeros(numero)
        # Primer instante en que cada ave encontró peces (NaN si nunca)
        self.primer_hallazgo = np.full(numero, np.nan)
        # Aprendizaje entre viajes: la balsa guarda (tiempo, rumbo) de cada guanay
        # que volvió con peces; cada piquero guarda el sitio de su último viaje con peces
        self.balsa = []
        self.sitio_exito = np.full((numero, 2), np.nan)
        # Registro de cada viaje (para medir si los viajes mejoran)
        self.viajes = []
        self.numero_viaje = np.zeros(numero, dtype=int)
        self.inicio_viaje = np.zeros(numero)
        self.hallazgo_viaje = np.full(numero, np.nan)
        self.capturas_al_salir = np.zeros(numero, dtype=int)
        self.guia_viaje = np.array(["azar"] * numero, dtype=object)

    # ------------------------------------------------------------------
    def amenazas(self):
        """Posiciones de las aves bajo el agua: lo único que ven las anchovetas."""
        bajo_agua = (self.estados == ZAMBULLIRSE) & (self.posiciones[:, 2] < 0.0)
        return self.posiciones[bajo_agua]

    def vivas(self):
        """Número de aves vivas."""
        return int(np.sum(self.estados != MUERTA))

    def fraccion_estados(self):
        """Fracción de aves vivas en cada estado."""
        vivas = max(self.vivas(), 1)
        cuentas = np.bincount(self.estados, minlength=len(NOMBRES_ESTADOS))
        return {n: cuentas[i] / vivas for i, n in enumerate(NOMBRES_ESTADOS) if n != "MUERTA"}

    # ------------------------------------------------------------------
    # Aprendizaje entre viajes
    # ------------------------------------------------------------------
    def rumbo_balsa(self, tiempo):
        """
        Rumbo que indica la balsa: promedio circular de los rumbos de los guanayes
        que volvieron con peces hace menos de memoria_balsa segundos. None si no hay.
        """
        recientes = [angulo for t, angulo in self.balsa if tiempo - t <= self.q["memoria_balsa"]]
        if not recientes:
            return None
        return float(np.arctan2(np.mean(np.sin(recientes)), np.mean(np.cos(recientes))))

    def _punto_en_rumbo(self, angulo):
        """Punto donde el rumbo que sale de la isla llega al borde del volumen."""
        x0, y0 = self.isla[0], self.isla[1]
        dx, dy = np.cos(angulo), np.sin(angulo)
        largos = []
        if dx > 1e-9:
            largos.append((self.ambiente.largo_x - x0) / dx)
        elif dx < -1e-9:
            largos.append(-x0 / dx)
        if dy > 1e-9:
            largos.append((self.ambiente.ancho_y - y0) / dy)
        elif dy < -1e-9:
            largos.append(-y0 / dy)
        largo = max(min(largos), 0.0) if largos else 0.0
        return np.array([x0 + largo * dx, y0 + largo * dy])

    def _salir(self, ave, tiempo):
        """
        El ave deja la isla para un nuevo viaje. Rumbo al azar mar adentro; con
        aprendizaje, cada especie lo cambia con su propia regla:
        - guanay: toma el rumbo de la balsa (con un desvío al azar) y vuela en esa
          dirección hasta ver peces o llegar al borde;
        - piquero: vuela al sitio de su último viaje con peces.
        Usa la misma memoria de zona que BUSCAR (zona_recordada y recuerdo).
        """
        self.estados[ave] = BUSCAR
        self.rumbo[ave] = self.generador.uniform(-np.pi / 2, np.pi / 2)
        guia = "azar"
        if self.aprendizaje:
            if self.regla_salida[ave] == "balsa":
                rumbo = self.rumbo_balsa(tiempo)
                if rumbo is not None:
                    desvio = self.q["dispersion_rumbo_balsa"]
                    self.rumbo[ave] = rumbo + self.generador.uniform(-desvio, desvio)
                    self.zona_recordada[ave] = self._punto_en_rumbo(self.rumbo[ave])
                    self.recuerdo[ave] = self.q["memoria"]
                    guia = "balsa"
            elif self.regla_salida[ave] == "memoria_propia" and not np.isnan(self.sitio_exito[ave, 0]):
                self.zona_recordada[ave] = self.sitio_exito[ave]
                self.recuerdo[ave] = self.q["memoria"]
                guia = "memoria_propia"
        self.numero_viaje[ave] += 1
        self.inicio_viaje[ave] = tiempo
        self.hallazgo_viaje[ave] = np.nan
        self.capturas_al_salir[ave] = self.capturas[ave]
        self.guia_viaje[ave] = guia

    def _llegar(self, ave, tiempo):
        """
        El ave llega a la isla: registra el viaje y, si trajo peces, lo que
        aprende su especie (el guanay deja su rumbo en la balsa; el piquero
        guarda el sitio). Un viaje sin peces le borra el sitio al piquero.
        """
        capturas = int(self.capturas[ave] - self.capturas_al_salir[ave])
        self.viajes.append({"ave": int(ave), "especie": str(self.especie[ave]), "viaje": int(self.numero_viaje[ave]),
                            "guia": str(self.guia_viaje[ave]), "salida": float(self.inicio_viaje[ave]),
                            "llegada": float(tiempo), "capturas": capturas,
                            "busqueda": float(self.hallazgo_viaje[ave] - self.inicio_viaje[ave])})
        if not self.aprendizaje:
            return
        if self.regla_salida[ave] == "balsa":
            if capturas > 0:
                dx, dy = self.zona_recordada[ave] - self.isla[:2]
                self.balsa.append((tiempo, float(np.arctan2(dy, dx))))
        elif self.regla_salida[ave] == "memoria_propia":
            self.sitio_exito[ave] = self.zona_recordada[ave] if capturas > 0 else np.nan

    # ------------------------------------------------------------------
    def _volar_hacia(self, ave, destino, dt):
        """Vuelo directo en el plano, a la altura de vuelo."""
        dx = destino[0] - self.posiciones[ave, 0]
        dy = destino[1] - self.posiciones[ave, 1]
        self.rumbo[ave] = np.arctan2(dy, dx)
        paso = min(self.q["velocidad_vuelo"] * dt, np.hypot(dx, dy))
        self.posiciones[ave, 0] += paso * np.cos(self.rumbo[ave])
        self.posiciones[ave, 1] += paso * np.sin(self.rumbo[ave])
        self.posiciones[ave, 2] = self.q["altura_vuelo"]

    def _volar_al_azar(self, ave, dt):
        """Caminata aleatoria correlacionada con bordes reflejantes."""
        desvio = self.q["giro_busqueda"] * dt
        self.rumbo[ave] += self.generador.uniform(-desvio, desvio)
        paso = self.q["velocidad_vuelo"] * dt
        x = self.posiciones[ave, 0] + paso * np.cos(self.rumbo[ave])
        y = self.posiciones[ave, 1] + paso * np.sin(self.rumbo[ave])
        if x < 0.0 or x > self.ambiente.largo_x:
            self.rumbo[ave] = np.pi - self.rumbo[ave]
            x = np.clip(x, 0.0, self.ambiente.largo_x)
        if y < 0.0 or y > self.ambiente.ancho_y:
            self.rumbo[ave] = -self.rumbo[ave]
            y = np.clip(y, 0.0, self.ambiente.ancho_y)
        self.posiciones[ave, :] = (x, y, self.q["altura_vuelo"])

    def _bucear(self, ave, peces, cardumen_de, indice_de, distancias3d, dt, tiempo, capturas):
        """Un paso de buceo: baja hacia la anchoveta más cercana o sube."""
        q = self.q
        if not self.subiendo[ave]:
            objetivo = None
            if len(peces) > 0:
                cercano = int(np.argmin(distancias3d[ave]))
                if distancias3d[ave, cercano] < q["radio_captura"]:
                    # Captura: se lleva una anchoveta del superindividuo
                    capturas.append((cardumen_de[cercano], indice_de[cercano]))
                    self.capturas[ave] += 1
                    self.buche[ave] += 1
                    self.energia[ave] += q["ganancia_por_pez"]
                    self.zona_recordada[ave] = peces[cercano, :2]
                    self.recuerdo[ave] = q["memoria"] if self.usa_memoria else 0.0
                    self.subiendo[ave] = True
                else:
                    objetivo = peces[cercano]
            if objetivo is not None:
                direccion = objetivo - self.posiciones[ave]
                direccion /= max(np.sqrt(np.dot(direccion, direccion)), 1e-9)   # = np.linalg.norm
                self.posiciones[ave] += self.velocidad_buceo[ave] * dt * direccion
                # No baja más que su buceo máximo
                self.posiciones[ave, 2] = max(self.posiciones[ave, 2], -self.buceo_maximo[ave])
            if self.posiciones[ave, 2] < 0.0:
                self.tiempo_bajo_agua[ave] += dt
            if self.tiempo_bajo_agua[ave] >= self.duracion_buceo[ave] or objetivo is None:
                self.subiendo[ave] = True
        else:
            # Sube en vertical hasta la altura de vuelo
            self.posiciones[ave, 2] += self.velocidad_buceo[ave] * dt
            if self.posiciones[ave, 2] >= q["altura_vuelo"]:
                self.posiciones[ave, 2] = q["altura_vuelo"]
                self.subiendo[ave] = False
                self.tiempo_bajo_agua[ave] = 0.0
                self.cardumen_objetivo[ave] = -1
                lleno = self.buche[ave] >= q["capacidad_buche"]
                self.estados[ave] = VOLVER if lleno else BUSCAR

    # ------------------------------------------------------------------
    def paso(self, cardumenes, dt, tiempo):
        """
        Avanza un paso de dt segundos. cardumenes: lista de objetos Cardumen.
        Devuelve la lista de capturas (cardumen, índice de agente) del paso.
        """
        q = self.q
        de_dia = self.ambiente.es_de_dia()
        # Todas las anchovetas en un solo arreglo, con su cardumen y su índice
        peces = np.concatenate([c.posiciones for c in cardumenes]) if cardumenes else np.zeros((0, 3))
        cardumen_de = np.concatenate([np.full(c.numero, k) for k, c in enumerate(cardumenes)])
        indice_de = np.concatenate([np.arange(c.numero) for c in cardumenes])
        # Distancias ave-pez (horizontal y 3D), calculadas de una vez
        horizontal = np.hypot(self.posiciones[:, None, 0] - peces[None, :, 0],
                              self.posiciones[:, None, 1] - peces[None, :, 1])
        diferencia = self.posiciones[:, None, :] - peces[None, :, :]
        distancias3d = np.sqrt(np.add.reduce(diferencia * diferencia, axis=2))   # = np.linalg.norm(..., axis=2)
        # Una anchoveta es visible si está cerca en el plano y a su alcance de buceo
        visible = (horizontal < q["radio_deteccion_peces"]) & \
                  (-peces[None, :, 2] <= self.buceo_maximo[:, None])
        zambulléndose = np.flatnonzero(self.estados == ZAMBULLIRSE)
        capturas = []

        for ave in self.generador.permutation(self.numero):
            estado = self.estados[ave]
            if estado == MUERTA:
                continue

            # Gasto de energía según lo que hace
            if estado == ZAMBULLIRSE:
                self.energia[ave] -= q["gasto_buceo"] * dt
            elif estado == DESCANSAR:
                self.energia[ave] -= q["gasto_reposo"] * dt
            else:
                self.energia[ave] -= q["gasto_vuelo"] * dt
            if self.energia[ave] <= 0.0:
                self.estados[ave] = MUERTA
                continue
            self.recuerdo[ave] = max(self.recuerdo[ave] - dt, 0.0)

            if estado == ZAMBULLIRSE:
                self._bucear(ave, peces, cardumen_de, indice_de, distancias3d, dt, tiempo, capturas)
                continue

            if estado == DESCANSAR:
                self.descanso[ave] -= dt
                if self.descanso[ave] <= 0.0 and de_dia:
                    self._salir(ave, tiempo)
                continue

            # De noche o con el buche lleno, vuelve a la isla
            if not de_dia or self.buche[ave] >= q["capacidad_buche"]:
                self.estados[ave] = VOLVER
            if self.estados[ave] == VOLVER:
                self._volar_hacia(ave, self.isla, dt)
                if np.hypot(*(self.posiciones[ave, :2] - self.isla[:2])) < P.ISLA["radio"]:
                    self.estados[ave] = DESCANSAR
                    self._llegar(ave, tiempo)
                    self.buche[ave] = 0
                    self.descanso[ave] = q["descanso_isla"]
                continue

            # BUSCAR o RECLUTAR: ¿ve anchovetas a su alcance?
            vistas = np.flatnonzero(visible[ave])
            if len(vistas) > 0:
                cercana = vistas[np.argmin(horizontal[ave, vistas])]
                self.zona_recordada[ave] = peces[cercana, :2]
                self.recuerdo[ave] = q["memoria"] if self.usa_memoria else 0.0
                if horizontal[ave, cercana] < q["radio_inicio_buceo"]:
                    self.estados[ave] = ZAMBULLIRSE
                    self.subiendo[ave] = False
                    self.tiempo_bajo_agua[ave] = 0.0
                    self.cardumen_objetivo[ave] = cardumen_de[cercana]
                    if np.isnan(self.primer_hallazgo[ave]):
                        self.primer_hallazgo[ave] = tiempo
                    if np.isnan(self.hallazgo_viaje[ave]):
                        self.hallazgo_viaje[ave] = tiempo
                else:
                    self._volar_hacia(ave, peces[cercana], dt)
                continue

            # Realce local: vuela hacia la otra ave que se zambulle más cerca
            destino = None
            if self.realce and len(zambulléndose) > 0:
                otras = zambulléndose[zambulléndose != ave]
                if len(otras) > 0:
                    distancia = np.hypot(*(self.posiciones[otras, :2] - self.posiciones[ave, :2]).T)
                    k = int(np.argmin(distancia))
                    if distancia[k] < q["radio_social"]:
                        destino = self.posiciones[otras[k], :2]
            if destino is not None:
                self.estados[ave] = RECLUTAR
                self._volar_hacia(ave, destino, dt)
                continue

            # Memoria: vuelve a la última zona con peces mientras la recuerde
            self.estados[ave] = BUSCAR
            if self.recuerdo[ave] > 0.0:
                if np.hypot(*(self.zona_recordada[ave] - self.posiciones[ave, :2])) < 0.5 * q["radio_deteccion_peces"]:
                    self.recuerdo[ave] = 0.0      # llegó y no hay nada: olvida
                else:
                    self._volar_hacia(ave, self.zona_recordada[ave], dt)
                    continue
            self._volar_al_azar(ave, dt)
        return capturas
