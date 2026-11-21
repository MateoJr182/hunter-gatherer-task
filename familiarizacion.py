# familiarizacion.py
"""Fase de familiarización (paso 4 del protocolo).

Explica cada modo de juego y deja practicar N intentos por juego antes del experimento.
Los intentos de práctica NO se escriben en el CSV ni cuentan para el resumen final.

SesionFamiliarizacion expone la misma interfaz que los juegos esperan del controlador
(atributo `config` y método `registrar_resultado`), así que JuegoRecoleccion y JuegoCaza
se reutilizan sin ninguna modificación: la práctica usa exactamente los mismos estímulos.
"""
import random
import tkinter as tk

import tema
from colores import DELTA_E_POR_DEFECTO, paleta
from tema import Boton, tarjeta
from juego_caza import JuegoCaza, _mezclar
from juego_recoleccion import JuegoRecoleccion

JUEGOS = {"recoleccion": JuegoRecoleccion, "caza": JuegoCaza}

INSTRUCCIONES = {
    "recoleccion": {
        "titulo": "Juego de Recolección",
        "resumen": "Encuentra el fruto\nde color distinto",
        "pasos": [
            "Aparecerán dos arbustos con 51 frutos: 50 son iguales y 1 tiene un tono distinto.",
            "Haz clic sobre el fruto distinto lo más rápido y preciso que puedas.",
            "Tienes un solo clic por intento: un clic en otro fruto, en una rama o en el "
            "fondo cuenta como error.",
            "No hay límite de tiempo, pero se mide cuánto tardas. El color de los frutos "
            "cambia en cada intento.",
        ],
    },
    "caza": {
        "titulo": "Juego de Caza",
        "resumen": "Atrapa al ave\nen movimiento",
        "pasos": [
            "Un ave saldrá desde el pasto y volará hacia arriba, rebotando en los costados.",
            "Mueve el mouse para apuntar la lanza y haz clic sobre el ave para lanzarla.",
            "Tienes un solo disparo por intento. Si fallas, espera a que el ave salga "
            "por arriba de la pantalla.",
            "Si el ave escapa sin que dispares, el intento cuenta como error. Se mide el "
            "tiempo hasta tu disparo.",
        ],
    },
}


# --------------------------------------------------------------------------- dibujos
def dibujar_ejemplo_recoleccion(c, w, h, delta_e=DELTA_E_POR_DEFECTO):
    """Miniatura del juego de Recolección: frutos iguales y uno de tono distinto."""
    c.create_rectangle(0, 0, w, h, fill="#F5F2EB", outline="")
    rama = "#6D4C41"
    g = max(2, round(h / 28))
    c.create_line(w * 0.5, h + 5, w * 0.5, h * 0.55, width=g + 3, fill=rama, capstyle=tk.ROUND)
    for x0, y0, x1, y1 in (
        (0.5, 0.62, 0.22, 0.30), (0.5, 0.58, 0.80, 0.24), (0.5, 0.55, 0.48, 0.12),
        (0.22, 0.30, 0.10, 0.12), (0.80, 0.24, 0.92, 0.42), (0.36, 0.45, 0.30, 0.80),
        (0.66, 0.42, 0.72, 0.78),
    ):
        c.create_line(w * x0, h * y0, w * x1, h * y1, width=g, fill=rama, capstyle=tk.ROUND)

    r = max(6, round(min(w, h) / 13))
    # Mismo par de colores (morado) y misma diferencia que en el juego real
    _, distractor, objetivo = dict((p[0], p) for p in paleta(delta_e))["morado"]
    posiciones = [
        (0.22, 0.30), (0.10, 0.12), (0.36, 0.45), (0.30, 0.80), (0.48, 0.12),
        (0.80, 0.24), (0.92, 0.42), (0.66, 0.42), (0.72, 0.78), (0.58, 0.20),
    ]
    idx_obj = 7
    for i, (fx, fy) in enumerate(posiciones):
        x, y = w * fx, h * fy
        c.create_oval(
            x - r, y - r, x + r, y + r, outline="#2E2E2E", width=2,
            fill=objetivo if i == idx_obj else distractor,
        )
    return w * posiciones[idx_obj][0], h * posiciones[idx_obj][1], r


def dibujar_ejemplo_caza(c, w, h, escala=1.0):
    """Miniatura del juego de Caza: cielo, ave, trayectoria y lanza."""
    y_pasto = h * 0.80
    franjas = 14
    for i in range(franjas):
        c.create_rectangle(
            0, i * y_pasto / franjas, w, (i + 1) * y_pasto / franjas + 1,
            fill=_mezclar("#6DB6E8", "#D6EEF8", i / (franjas - 1)), outline="",
        )
    c.create_rectangle(0, y_pasto, w, h, fill="#58B85C", outline="")

    # Trayectoria del ave (punteada)
    bx, by = w * 0.66, h * 0.36
    c.create_line(
        w * 0.40, y_pasto, w * 0.58, h * 0.58, bx, by, w * 0.80, h * 0.05,
        dash=(4, 4), fill="white", width=2, smooth=True,
    )
    # Ave: misma silueta que el estímulo real
    s = 0.6 * escala
    pts = [0, 0, -15, -10, -20, -5, -40, -15, -30, 5, -50, 10, -25, 15, -10, 5]
    puntos = []
    for i in range(0, len(pts), 2):
        puntos += [bx + 20 * s + pts[i] * s, by + pts[i + 1] * s]
    c.create_polygon(puntos, fill="black", outline="black")

    # Lanza desde abajo al centro apuntando al ave
    ox, oy = w * 0.5, h
    dx, dy = bx - ox, by - oy
    largo = 0.42
    c.create_line(
        ox, oy, ox + dx * largo, oy + dy * largo, width=max(3, round(4 * escala)),
        fill="#4E342E", arrow=tk.LAST, capstyle=tk.ROUND,
        arrowshape=(12 * escala, 15 * escala, 5 * escala),
    )


# --------------------------------------------------------------------------- pantallas
class PantallaIntroFamiliarizacion(tk.Frame):
    """Presenta los dos modos de juego (en el orden en que se practicarán)."""

    def __init__(self, parent, orden, intentos, al_continuar, delta_e=DELTA_E_POR_DEFECTO):
        super().__init__(parent, bg=tema.FONDO)
        centro = tk.Frame(self, bg=tema.FONDO)
        centro.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(
            centro, text="Fase de familiarización", font=tema.fuente(28, "bold"),
            bg=tema.FONDO, fg=tema.TEXTO,
        ).pack()
        tk.Label(
            centro,
            text=f"Antes del experimento practicarás los dos juegos: {intentos} intentos en "
                 "cada uno.\nEstos intentos no se guardan ni cuentan para los resultados.",
            font=tema.fuente(13), bg=tema.FONDO, fg=tema.TEXTO_SUAVE, justify="center",
        ).pack(pady=(6, 26))

        fila = tk.Frame(centro, bg=tema.FONDO)
        fila.pack()
        for n, juego in enumerate(orden, start=1):
            info = INSTRUCCIONES[juego]
            card = tarjeta(fila)
            card.pack(side=tk.LEFT, padx=14)
            tk.Label(
                card, text=f"Juego {n}", font=tema.fuente(10, "bold"),
                bg=tema.TARJETA, fg=tema.TEXTO_SUAVE,
            ).pack(pady=(14, 0))
            tk.Label(
                card, text=info["titulo"], font=tema.fuente(15, "bold"),
                bg=tema.TARJETA, fg=tema.TEXTO,
            ).pack(pady=(2, 10))
            lienzo = tk.Canvas(card, width=260, height=150, highlightthickness=0, bg=tema.TARJETA)
            lienzo.pack(padx=20)
            if juego == "recoleccion":
                dibujar_ejemplo_recoleccion(lienzo, 260, 150, delta_e)
            else:
                dibujar_ejemplo_caza(lienzo, 260, 150)
            tk.Label(
                card, text=info["resumen"], font=tema.fuente(12),
                bg=tema.TARJETA, fg=tema.TEXTO, justify="center",
            ).pack(pady=(10, 16))

        Boton(centro, "Continuar", al_continuar).pack(pady=(30, 0))


class PantallaInstrucciones(tk.Frame):
    """Instrucciones detalladas de un juego antes de sus intentos de práctica."""

    def __init__(self, parent, juego, numero, total, intentos, al_comenzar,
                 delta_e=DELTA_E_POR_DEFECTO):
        super().__init__(parent, bg=tema.FONDO)
        info = INSTRUCCIONES[juego]
        centro = tk.Frame(self, bg=tema.FONDO)
        centro.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(
            centro, text=f"PRÁCTICA {numero} DE {total}", font=tema.fuente(11, "bold"),
            bg=tema.FONDO, fg=tema.VERDE,
        ).pack()
        tk.Label(
            centro, text=info["titulo"], font=tema.fuente(26, "bold"),
            bg=tema.FONDO, fg=tema.TEXTO,
        ).pack(pady=(2, 16))

        card = tarjeta(centro)
        card.pack()
        lienzo = tk.Canvas(card, width=560, height=170, highlightthickness=0, bg=tema.TARJETA)
        lienzo.pack(padx=24, pady=(20, 6))
        if juego == "recoleccion":
            x, y, r = dibujar_ejemplo_recoleccion(lienzo, 560, 170, delta_e)
            # Señala el fruto objetivo
            lienzo.create_oval(x - r - 6, y - r - 6, x + r + 6, y + r + 6, outline=tema.VERDE, width=3)
            lienzo.create_text(
                x + r + 12, y + r + 14, text="← fruto distinto", anchor="w",
                font=tema.fuente(11, "bold"), fill=tema.VERDE,
            )
        else:
            dibujar_ejemplo_caza(lienzo, 560, 170, escala=1.3)

        for i, paso in enumerate(info["pasos"], start=1):
            fila = tk.Frame(card, bg=tema.TARJETA)
            fila.pack(fill=tk.X, padx=28, pady=5)
            tk.Label(
                fila, text=str(i), font=tema.fuente(11, "bold"), width=2,
                bg=tema.VERDE, fg="white",
            ).pack(side=tk.LEFT, anchor="n", padx=(0, 12))
            tk.Label(
                fila, text=paso, font=tema.fuente(12), bg=tema.TARJETA, fg=tema.TEXTO,
                wraplength=500, justify="left", anchor="w",
            ).pack(side=tk.LEFT, fill=tk.X)
        tk.Frame(card, height=14, bg=tema.TARJETA).pack()

        tk.Label(
            centro, text=f"Harás {intentos} intentos de práctica. Al terminar cada uno verás si acertaste.",
            font=tema.fuente(11), bg=tema.FONDO, fg=tema.TEXTO_SUAVE,
        ).pack(pady=(14, 0))
        Boton(centro, "Comenzar práctica", al_comenzar).pack(pady=(12, 0))


class PantallaFeedback(tk.Frame):
    """Retroalimentación breve tras cada intento de práctica (solo en la práctica)."""

    def __init__(self, parent, acierto, intento, total):
        super().__init__(parent, bg=tema.FONDO)
        centro = tk.Frame(self, bg=tema.FONDO)
        centro.place(relx=0.5, rely=0.5, anchor="center")

        color = tema.VERDE if acierto else "#D9534F"
        icono = tk.Canvas(centro, width=96, height=96, bg=tema.FONDO, highlightthickness=0)
        icono.pack()
        icono.create_oval(4, 4, 92, 92, fill=color, outline="")
        # Dibujado a mano (✓ / ✗) para no depender de que la fuente tenga esos símbolos
        if acierto:
            icono.create_line(28, 50, 43, 65, 70, 33, fill="white", width=9,
                              capstyle=tk.ROUND, joinstyle=tk.ROUND)
        else:
            icono.create_line(32, 32, 64, 64, fill="white", width=9, capstyle=tk.ROUND)
            icono.create_line(64, 32, 32, 64, fill="white", width=9, capstyle=tk.ROUND)

        tk.Label(
            centro, text="¡Acierto!" if acierto else "Fallo", font=tema.fuente(28, "bold"),
            bg=tema.FONDO, fg=color,
        ).pack(pady=(14, 4))
        tk.Label(
            centro, text=f"Práctica · intento {intento} de {total}", font=tema.fuente(12),
            bg=tema.FONDO, fg=tema.TEXTO_SUAVE,
        ).pack()


# --------------------------------------------------------------------------- flujo
class SesionFamiliarizacion:
    DURACION_FEEDBACK_MS = 900

    def __init__(self, root, config, orden, al_terminar):
        self.root = root
        self.config = config  # los juegos leen tamaños y velocidad desde aquí
        self.orden = list(orden)
        self.al_terminar = al_terminar
        self.idx_juego = 0
        self.intento = 0
        self._feedback_id = None

    @property
    def _delta_e(self):
        return getattr(self.config, "delta_e_recoleccion", DELTA_E_POR_DEFECTO)

    @property
    def total_intentos(self):
        return self.config.intentos_familiarizacion

    def limpiar_pantalla(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def _mostrar(self, clase_pantalla, *args):
        # Primero se limpia y después se construye (si no, limpiar destruiría la nueva pantalla)
        self.limpiar_pantalla()
        clase_pantalla(self.root, *args).pack(expand=True, fill=tk.BOTH)

    def iniciar(self):
        # Semilla no determinista: los ensayos de práctica no repiten los del experimento.
        # El controlador vuelve a sembrar con la semilla del participante antes de empezar,
        # así que la práctica no altera el orden ni los estímulos del experimento.
        random.seed()
        self._mostrar(
            PantallaIntroFamiliarizacion, self.orden, self.total_intentos,
            self._mostrar_instrucciones, self._delta_e,
        )

    def _mostrar_instrucciones(self):
        juego = self.orden[self.idx_juego]
        self.intento = 0
        self._mostrar(
            PantallaInstrucciones, juego, self.idx_juego + 1, len(self.orden),
            self.total_intentos, self._lanzar_intento, self._delta_e,
        )

    def _lanzar_intento(self):
        self.limpiar_pantalla()
        vista = JUEGOS[self.orden[self.idx_juego]](self.root, self)
        vista.pack(expand=True, fill=tk.BOTH)
        vista.iniciar()

    # Llamado por los juegos al terminar cada intento (misma firma que el controlador)
    def registrar_resultado(self, precision, latencia, estimulo=None):
        self.intento += 1
        self._mostrar(PantallaFeedback, precision == 1, self.intento, self.total_intentos)
        self._feedback_id = self.root.after(self.DURACION_FEEDBACK_MS, self._siguiente)

    def _siguiente(self):
        self._feedback_id = None
        if self.intento < self.total_intentos:
            self._lanzar_intento()
            return
        self.idx_juego += 1
        if self.idx_juego < len(self.orden):
            self._mostrar_instrucciones()
        else:
            self.limpiar_pantalla()
            self.al_terminar()
