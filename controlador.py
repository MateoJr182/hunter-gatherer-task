# controlador.py
import random
import tkinter as tk
import zlib
from logger import Logger, es_ejecutable
from vistas_ui import PantallaDescanso, PantallaFin, PantallaPregunta, PantallaInicioExperimento
from juego_recoleccion import JuegoRecoleccion
from juego_caza import JuegoCaza
from familiarizacion import SesionFamiliarizacion

class ExperimentController:
    def __init__(self, root):
        self.root = root
        self.participante_id = None
        self.sexo = None  # sexo biológico: "F" o "M"
        self.horas_juego = None
        self.dispositivo = None  # "mouse" o "touchpad"
        self.hizo_practica = 0  # 1 si completó la fase de familiarización
        self.config = None
        self.logger = Logger()
        
        self.orden_juegos = []
        self.juego_actual_idx = 0
        self.intento_actual = 0
        self.bloque_actual = 1
        
    def iniciar_participante(self, nombre, sexo, config_app, horas_juego=None, dispositivo=None):
        self.participante_id = nombre
        self.sexo = sexo  # sexo biológico (variable independiente del estudio)
        # Covariables de control: horas semanales de videojuegos (computador y celular)
        # y dispositivo con el que juega (mouse o touchpad)
        self.horas_juego = horas_juego
        self.dispositivo = dispositivo
        self.hizo_practica = 0
        self.config = config_app
        
        # hash() de un str cambia en cada ejecución de Python (aleatorización de hashes),
        # así que se usa CRC32: mismo ID -> misma semilla -> mismo orden y mismos ensayos.
        self.semilla_actual = zlib.crc32(str(self.participante_id).encode("utf-8"))
        # Se calcula el orden ya aquí para que la práctica siga el mismo orden que el experimento
        self._sembrar_y_ordenar()

        self.preguntar_experiencia_previa()

    def _sembrar_y_ordenar(self):
        """Siembra el RNG global con la semilla del participante y baraja el orden de juegos.

        Se vuelve a llamar justo antes del experimento: así el orden y los estímulos son
        idénticos hayan o no hecho la práctica (que consume números aleatorios)."""
        random.seed(self.semilla_actual)
        self.orden_juegos = ["recoleccion", "caza"]
        random.shuffle(self.orden_juegos)

    # ------------------------------------------------------ familiarización
    def preguntar_experiencia_previa(self):
        self.limpiar_pantalla()
        PantallaPregunta(
            self.root,
            "¿Has jugado antes a estos juegos?",
            "Se refiere a los juegos de Caza y Recolección de este experimento.",
            al_si=self.preguntar_familiarizacion,
            al_no=self.iniciar_familiarizacion,  # primera vez: la práctica es obligatoria
        ).pack(expand=True, fill=tk.BOTH)

    def preguntar_familiarizacion(self):
        self.limpiar_pantalla()
        n = self.config.intentos_familiarizacion
        PantallaPregunta(
            self.root,
            "¿Quieres realizar la fase de familiarización?",
            f"Incluye instrucciones y {n} intentos de práctica por juego. "
            "Los intentos de práctica no cuentan para los resultados.",
            al_si=self.iniciar_familiarizacion,
            al_no=lambda: self.mostrar_inicio_experimento("¡Todo listo!", hizo_practica=0),
        ).pack(expand=True, fill=tk.BOTH)

    def iniciar_familiarizacion(self):
        self.limpiar_pantalla()
        SesionFamiliarizacion(
            self.root, self.config, self.orden_juegos,
            al_terminar=lambda: self.mostrar_inicio_experimento("¡Práctica terminada!", hizo_practica=1),
        ).iniciar()

    def mostrar_inicio_experimento(self, titulo, hizo_practica):
        self.hizo_practica = hizo_practica
        self.limpiar_pantalla()
        PantallaInicioExperimento(
            self.root, titulo, self.config, self.comenzar_experimento
        ).pack(expand=True, fill=tk.BOTH)

    # ------------------------------------------------------ experimento
    def comenzar_experimento(self):
        # El CSV se crea recién aquí: si alguien cierra durante la práctica no queda un archivo vacío
        self.logger.set_participante(self.participante_id)
        self._sembrar_y_ordenar()

        self.juego_actual_idx = 0
        self.intento_actual = 0
        self.bloque_actual = 1

        # Diccionario para calcular promedios al final
        self.resultados_memoria = {"recoleccion": [], "caza": []}

        self.lanzar_siguiente_intento()

    def registrar_resultado(self, precision, latencia, estimulo=None):
        juego = self.orden_juegos[self.juego_actual_idx]
        
        # Guardar en CSV
        self.logger.registrar(
            self.participante_id, self.sexo, self.semilla_actual, 
            juego, self.bloque_actual, self.intento_actual + 1, 
            precision, latencia, self.horas_juego,
            self.dispositivo, self.hizo_practica, estimulo,
        )
        
        # Guardar en memoria para el resumen final
        self.resultados_memoria[juego].append({"precision": precision, "latencia": latencia})
        
        self.intento_actual += 1
        self.evaluar_flujo()

    def limpiar_pantalla(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def evaluar_flujo(self):
        if self.intento_actual == self.config.total_intentos_por_juego:
            self.juego_actual_idx += 1
            if self.juego_actual_idx < len(self.orden_juegos):
                self.intento_actual = 0
                self.bloque_actual += 1
                self.disparar_pausa(self.config.pausa_larga_ms)
            else:
                self.finalizar_experimento()
                
        elif self.intento_actual == self.config.intentos_por_bloque:
            self.bloque_actual += 1
            self.disparar_pausa(self.config.pausa_corta_ms)
            
        else:
            self.lanzar_siguiente_intento()

    def disparar_pausa(self, duracion_ms):
        self.limpiar_pantalla()
        pantalla_pausa = PantallaDescanso(self.root, duracion_ms, self.lanzar_siguiente_intento)
        pantalla_pausa.pack(expand=True, fill=tk.BOTH)
        
    def lanzar_siguiente_intento(self):
        self.limpiar_pantalla()
        juego_actual = self.orden_juegos[self.juego_actual_idx]
        
        if juego_actual == "recoleccion":
            vista = JuegoRecoleccion(self.root, self)
        else:
            vista = JuegoCaza(self.root, self)
            
        vista.pack(expand=True, fill=tk.BOTH)
        vista.iniciar()

    def reiniciar_experimento(self):
        self.limpiar_pantalla()
        self.participante_id = None
        self.sexo = None
        self.horas_juego = None
        self.dispositivo = None
        self.hizo_practica = 0
        self.intento_actual = 0
        self.bloque_actual = 1
        self.resultados_memoria = {"recoleccion": [], "caza": []}
        
        from vistas_ui import PantallaBienvenida
        pantalla_inicio = PantallaBienvenida(self.root, self, self.config)
        pantalla_inicio.pack(expand=True, fill=tk.BOTH)

    def finalizar_experimento(self):
        self.limpiar_pantalla()
        
        # Calcular estadísticas
        resumen = {}
        for modo, datos in self.resultados_memoria.items():
            if datos:
                acc = sum(d["precision"] for d in datos) / len(datos) * 100
                avg_time = sum(d["latencia"] for d in datos) / len(datos)
            else:
                acc, avg_time = 0, 0
            resumen[modo] = {"acc": acc, "avg_time": avg_time}
            
        pantalla_final = PantallaFin(
            self.root, self.reiniciar_experimento, resumen,
            ruta_csv=self.logger.filename, pedir_envio=es_ejecutable(),
        )
        pantalla_final.pack(expand=True, fill=tk.BOTH)
