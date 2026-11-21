# vistas_ui.py
import os
import subprocess
import sys
import time
import tkinter as tk

import tema
from tema import Boton, CampoTexto, Segmentado, tarjeta


class PantallaBienvenida(tk.Frame):
    def __init__(self, root, controlador, config_app):
        super().__init__(root, bg=tema.FONDO)
        self.controlador = controlador
        self.config_app = config_app
        # Sin valores por defecto: el participante debe elegir explícitamente
        self.sexo_var = tk.StringVar(value="")
        self.dispositivo_var = tk.StringVar(value="")
        self.construir_ui()

    def construir_ui(self):
        # Contenedor central: queda centrado aunque se redimensione la ventana
        centro = tk.Frame(self, bg=tema.FONDO)
        centro.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(
            centro, text="Caza vs Recolección", font=tema.fuente(30, "bold"),
            bg=tema.FONDO, fg=tema.TEXTO,
        ).pack()
        tk.Label(
            centro, text="Experimento de cognición visoespacial",
            font=tema.fuente(13), bg=tema.FONDO, fg=tema.TEXTO_SUAVE,
        ).pack(pady=(4, 20))

        card = tarjeta(centro)
        card.pack(ipadx=40, ipady=16)

        tk.Label(
            card, text="ID del participante", font=tema.fuente(11),
            bg=tema.TARJETA, fg=tema.TEXTO_SUAVE,
        ).pack(pady=(14, 2))
        self.campo_nombre = CampoTexto(card)
        self.campo_nombre.pack(pady=(0, 18))
        self.campo_nombre.entry.bind("<Return>", lambda e: self.iniciar())
        self.campo_nombre.focus()

        tk.Label(
            card, text="Sexo biológico", font=tema.fuente(11),
            bg=tema.TARJETA, fg=tema.TEXTO_SUAVE,
        ).pack(pady=(0, 6))
        Segmentado(
            card, self.sexo_var, [("Femenino", "F"), ("Masculino", "M")]
        ).pack(pady=(0, 18))
        self.sexo_var.trace_add("write", lambda *a: self.error.config(text=""))

        tk.Label(
            card, text="Horas semanales de videojuegos (computador y celular)",
            font=tema.fuente(11), bg=tema.TARJETA, fg=tema.TEXTO_SUAVE,
        ).pack(pady=(0, 2))
        self.campo_horas = CampoTexto(card, ancho=8)
        self.campo_horas.pack(pady=(0, 18))
        self.campo_horas.entry.bind("<Return>", lambda e: self.iniciar())
        self.campo_horas.entry.bind("<Key>", lambda e: self.error.config(text=""), add="+")

        # Covariable: el dispositivo de entrada influye en la latencia (sobre todo en Caza)
        tk.Label(
            card, text="¿Con qué jugarás?", font=tema.fuente(11),
            bg=tema.TARJETA, fg=tema.TEXTO_SUAVE,
        ).pack(pady=(0, 6))
        Segmentado(
            card, self.dispositivo_var, [("Mouse", "mouse"), ("Touchpad", "touchpad")]
        ).pack()
        self.dispositivo_var.trace_add("write", lambda *a: self.error.config(text=""))

        self.error = tk.Label(
            card, text="", font=tema.fuente(10), bg=tema.TARJETA, fg="#D9534F",
            justify="center",
        )
        self.error.pack(pady=(6, 8))

        Boton(card, "Iniciar experimento", self.iniciar).pack(pady=(0, 6))

        enlace = tk.Label(
            centro, text="Configuraciones", font=tema.fuente(10),
            bg=tema.FONDO, fg=tema.TEXTO_SUAVE, cursor="hand2",
        )
        enlace.pack(pady=(18, 0))
        enlace.bind("<Button-1>", lambda e: self.abrir_configuraciones())
        enlace.bind("<Enter>", lambda e: enlace.config(fg=tema.TEXTO))
        enlace.bind("<Leave>", lambda e: enlace.config(fg=tema.TEXTO_SUAVE))

    def iniciar(self):
        nombre = self.campo_nombre.get().strip()
        sexo = self.sexo_var.get()
        horas = self._leer_horas()
        dispositivo = self.dispositivo_var.get()
        errores = []
        if not nombre:
            self.campo_nombre.marcar_error()
        if horas is None:
            self.campo_horas.marcar_error()
            errores.append("Horas: ingresa un número entre 0 y 168 (ej: 10 o 7,5)")
        if not sexo:
            errores.append("Indica tu sexo biológico")
        if not dispositivo:
            errores.append("Indica si jugarás con mouse o touchpad")
        self.error.config(text="\n".join(errores))
        if not nombre or horas is None or not sexo or not dispositivo:
            return
        self.pack_forget()
        self.controlador.iniciar_participante(
            nombre, sexo, self.config_app, horas, dispositivo
        )

    def _leer_horas(self):
        """Devuelve las horas como número (acepta coma decimal) o None si no es válido."""
        texto = self.campo_horas.get().strip().replace(",", ".")
        try:
            horas = float(texto)
        except ValueError:
            return None
        if not (0 <= horas <= 168) or horas != horas:  # rango razonable; descarta NaN
            return None
        return int(horas) if horas.is_integer() else round(horas, 2)

    def abrir_configuraciones(self):
        VentanaConfiguracion(self, self.config_app)


class VentanaConfiguracion(tk.Toplevel):
    # (etiqueta, atributo de Configuracion, mínimo, máximo, divisor ms -> s)
    CAMPOS = [
        ("Intentos por bloque", "intentos_por_bloque", 2, 100, None),
        ("Intentos de práctica por juego", "intentos_familiarizacion", 1, 50, None),
        ("Pausa corta (segundos)", "pausa_corta_ms", 1, 300, 1000),
        ("Pausa larga (segundos)", "pausa_larga_ms", 1, 600, 1000),
        ("Tamaño frutos · Recolección", "radio_pelota", 5, 100, None),
        ("Diferencia de color · Recolección (ΔE)", "delta_e_recoleccion", 3, 15, None),
        ("Tamaño objetivo · Caza", "tamaño_ave", 5, 100, None),
        ("Velocidad · Caza", "velocidad_pelota", 1, 30, None),
    ]

    def __init__(self, parent, config_app):
        super().__init__(parent, bg=tema.FONDO)
        self.title("Configuraciones")
        self.resizable(False, False)
        self.config_app = config_app
        self.spins = {}

        tk.Label(
            self, text="Configuraciones", font=tema.fuente(18, "bold"),
            bg=tema.FONDO, fg=tema.TEXTO,
        ).pack(pady=(20, 12))

        card = tarjeta(self)
        card.pack(padx=28, fill=tk.X)
        card.columnconfigure(0, weight=1)

        for fila, (etiqueta, attr, minimo, maximo, factor) in enumerate(self.CAMPOS):
            tk.Label(
                card, text=etiqueta, font=tema.fuente(11), bg=tema.TARJETA,
                fg=tema.TEXTO, anchor="w",
            ).grid(row=fila, column=0, sticky="w", padx=(18, 10), pady=7)
            spin = tk.Spinbox(
                card, from_=minimo, to=maximo, width=6, font=tema.fuente(11),
                justify="center", relief=tk.FLAT, bg=tema.GRIS, buttonbackground=tema.GRIS,
            )
            spin.delete(0, tk.END)
            spin.insert(0, self._valor_visible(attr, factor))
            spin.grid(row=fila, column=1, padx=(0, 18), pady=7)
            self.spins[attr] = (spin, minimo, maximo, factor)

        Boton(self, "Guardar", self.guardar, tam=12, padx=28, pady=9).pack(pady=18)

        # Ventana modal centrada sobre la principal
        self.update_idletasks()
        raiz = parent.winfo_toplevel()
        x = raiz.winfo_x() + (raiz.winfo_width() - self.winfo_width()) // 2
        y = raiz.winfo_y() + (raiz.winfo_height() - self.winfo_height()) // 2
        self.geometry(f"+{max(0, x)}+{max(0, y)}")
        self.transient(raiz)
        self.grab_set()

    def _valor_visible(self, attr, factor):
        valor = getattr(self.config_app, attr)
        return int(valor / factor) if factor else valor

    def guardar(self):
        for attr, (spin, minimo, maximo, factor) in self.spins.items():
            try:
                valor = int(spin.get())
            except ValueError:
                valor = self._valor_visible(attr, factor)  # entrada inválida: conserva el actual
            valor = max(minimo, min(maximo, valor))  # mantiene el valor dentro de rango
            setattr(self.config_app, attr, valor * factor if factor else valor)
        self.destroy()


class PantallaPregunta(tk.Frame):
    """Pregunta de sí/no a pantalla completa, con el mismo estilo que el resto de menús."""

    def __init__(self, parent, pregunta, detalle, al_si, al_no):
        super().__init__(parent, bg=tema.FONDO)
        centro = tk.Frame(self, bg=tema.FONDO)
        centro.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(
            centro, text=pregunta, font=tema.fuente(26, "bold"), bg=tema.FONDO,
            fg=tema.TEXTO, wraplength=760, justify="center",
        ).pack()
        tk.Label(
            centro, text=detalle, font=tema.fuente(13), bg=tema.FONDO,
            fg=tema.TEXTO_SUAVE, wraplength=640, justify="center",
        ).pack(pady=(8, 34))

        fila = tk.Frame(centro, bg=tema.FONDO)
        fila.pack()
        # Mismo estilo para ambas opciones, para no inducir la respuesta
        for texto, comando in (("Sí", al_si), ("No", al_no)):
            boton = Boton(fila, texto, comando, tam=16, padx=10, pady=12)
            boton.config(width=7)
            boton.pack(side=tk.LEFT, padx=14)


class PantallaInicioExperimento(tk.Frame):
    """Aviso previo al experimento real: desde aquí las respuestas se registran."""

    def __init__(self, parent, titulo, config, al_comenzar):
        super().__init__(parent, bg=tema.FONDO)
        centro = tk.Frame(self, bg=tema.FONDO)
        centro.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(
            centro, text=titulo, font=tema.fuente(28, "bold"), bg=tema.FONDO, fg=tema.TEXTO,
        ).pack()
        tk.Label(
            centro, text="Ahora comienza el experimento", font=tema.fuente(14),
            bg=tema.FONDO, fg=tema.TEXTO_SUAVE,
        ).pack(pady=(6, 24))

        card = tarjeta(centro)
        card.pack(ipadx=30)
        tk.Frame(card, height=14, bg=tema.TARJETA).pack()
        puntos = [
            f"Jugarás los 2 juegos, {config.total_intentos_por_juego} intentos cada uno.",
            "Habrá descansos automáticos entre bloques y entre juegos.",
            "Desde ahora tus respuestas se registran.",
            "Responde lo más rápido y preciso que puedas.",
        ]
        for texto in puntos:
            tk.Label(
                card, text="•  " + texto, font=tema.fuente(13), bg=tema.TARJETA,
                fg=tema.TEXTO, anchor="w", justify="left",
            ).pack(fill=tk.X, padx=26, pady=5)
        tk.Frame(card, height=14, bg=tema.TARJETA).pack()

        Boton(centro, "Comenzar experimento", al_comenzar).pack(pady=(30, 0))


def abrir_en_explorador(ruta):
    """Abre la carpeta del archivo (en Windows, con el archivo seleccionado)."""
    try:
        if sys.platform == "win32":
            subprocess.Popen(["explorer", "/select,", os.path.normpath(ruta)])
        elif sys.platform == "darwin":
            subprocess.Popen(["open", "-R", ruta])
        else:
            subprocess.Popen(["xdg-open", os.path.dirname(ruta) or "."])
    except OSError:
        pass


class PantallaDescanso(tk.Frame):
    ANCHO_BARRA = 380

    def __init__(self, parent, milisegundos, callback_fin_pausa):
        super().__init__(parent, bg=tema.FONDO)
        self.callback = callback_fin_pausa
        self.segundos_restantes = milisegundos // 1000
        self.duracion_ms = max(1, milisegundos)

        centro = tk.Frame(self, bg=tema.FONDO)
        centro.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(
            centro, text="Tiempo de descanso", font=tema.fuente(26, "bold"),
            bg=tema.FONDO, fg=tema.TEXTO,
        ).pack()
        tk.Label(
            centro, text="Relájate y descansa la vista unos instantes",
            font=tema.fuente(13), bg=tema.FONDO, fg=tema.TEXTO_SUAVE,
        ).pack(pady=(4, 30))

        self.label_tiempo = tk.Label(
            centro, text=f"{self.segundos_restantes}", font=tema.fuente(64, "bold"),
            bg=tema.FONDO, fg=tema.VERDE,
        )
        self.label_tiempo.pack()
        self.label_unidad = tk.Label(
            centro, text="segundos", font=tema.fuente(12),
            bg=tema.FONDO, fg=tema.TEXTO_SUAVE,
        )
        self.label_unidad.pack()

        # Barra de progreso dibujada a mano (se llena de forma continua)
        self.barra = tk.Canvas(
            centro, width=self.ANCHO_BARRA, height=10, bg=tema.FONDO, highlightthickness=0
        )
        self.barra.pack(pady=26)
        self.barra.create_rectangle(0, 0, self.ANCHO_BARRA, 10, fill=tema.GRIS, outline="")
        self.relleno = self.barra.create_rectangle(0, 0, 0, 10, fill=tema.VERDE, outline="")

        self.boton_continuar = Boton(centro, "Continuar", self.finalizar_pausa, estilo="azul")

        self.t_inicio = time.time()
        self.animar_barra()
        self.actualizar_reloj()

    def animar_barra(self):
        if not self.winfo_exists():
            return
        frac = min(1.0, (time.time() - self.t_inicio) * 1000 / self.duracion_ms)
        self.barra.coords(self.relleno, 0, 0, self.ANCHO_BARRA * frac, 10)
        if frac < 1.0:
            self.after(33, self.animar_barra)

    def actualizar_reloj(self):
        if not self.winfo_exists():
            return
        if self.segundos_restantes > 0:
            self.label_tiempo.config(text=f"{self.segundos_restantes}")
            self.segundos_restantes -= 1
            self.after(1000, self.actualizar_reloj)
        else:
            self.label_tiempo.config(text="¡Listo!", font=tema.fuente(48, "bold"))
            self.label_unidad.config(text="")
            self.boton_continuar.pack(pady=(4, 0))

    def finalizar_pausa(self):
        self.pack_forget()
        self.callback()


class PantallaFin(tk.Frame):
    NOMBRES = {"recoleccion": "Recolección", "caza": "Caza"}

    def __init__(self, parent, callback_reinicio, resumen, ruta_csv=None, pedir_envio=False):
        super().__init__(parent, bg=tema.FONDO)

        centro = tk.Frame(self, bg=tema.FONDO)
        centro.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(
            centro, text="¡Experimento finalizado!", font=tema.fuente(28, "bold"),
            bg=tema.FONDO, fg=tema.TEXTO,
        ).pack()
        tk.Label(
            centro, text="Los datos fueron guardados en formato CSV. ¡Gracias por participar!",
            font=tema.fuente(12), bg=tema.FONDO, fg=tema.TEXTO_SUAVE,
        ).pack(pady=(4, 28 if not ruta_csv else 16))

        if ruta_csv:
            # Ruta visible y botón para abrir la carpeta: el participante debe poder
            # encontrar el archivo para enviarlo junto a su consentimiento.
            if pedir_envio:
                tk.Label(
                    centro,
                    text="Envía este archivo al investigador junto con tu consentimiento informado:",
                    font=tema.fuente(12, "bold"), bg=tema.FONDO, fg=tema.TEXTO,
                ).pack()
            tk.Label(
                centro, text=os.path.basename(ruta_csv), font=tema.fuente(13, "bold"),
                bg=tema.FONDO, fg=tema.AZUL,
            ).pack(pady=(4, 0))
            tk.Label(
                centro, text=os.path.dirname(ruta_csv), font=tema.fuente(10),
                bg=tema.FONDO, fg=tema.TEXTO_SUAVE, wraplength=760,
            ).pack()
            Boton(
                centro, "Abrir carpeta de resultados", lambda: abrir_en_explorador(ruta_csv),
                estilo="suave", tam=11, padx=18, pady=7,
            ).pack(pady=(8, 22))

        fila = tk.Frame(centro, bg=tema.FONDO)
        fila.pack()
        for modo, stats in resumen.items():
            card = tarjeta(fila)
            card.pack(side=tk.LEFT, padx=12, ipadx=34, ipady=16)
            tk.Label(
                card, text=self.NOMBRES.get(modo, modo.capitalize()),
                font=tema.fuente(14, "bold"), bg=tema.TARJETA, fg=tema.TEXTO,
            ).pack(pady=(10, 8))
            tk.Label(
                card, text=f"{stats['acc']:.0f}%", font=tema.fuente(40, "bold"),
                bg=tema.TARJETA, fg=tema.VERDE,
            ).pack()
            tk.Label(
                card, text="aciertos", font=tema.fuente(11),
                bg=tema.TARJETA, fg=tema.TEXTO_SUAVE,
            ).pack()
            tk.Frame(card, height=1, bg=tema.BORDE).pack(fill=tk.X, padx=14, pady=12)
            tk.Label(
                card, text=f"{stats['avg_time']:.0f} ms", font=tema.fuente(22, "bold"),
                bg=tema.TARJETA, fg=tema.AZUL,
            ).pack()
            tk.Label(
                card, text="tiempo medio", font=tema.fuente(11),
                bg=tema.TARJETA, fg=tema.TEXTO_SUAVE,
            ).pack(pady=(0, 6))

        Boton(centro, "Volver al menú principal", callback_reinicio, estilo="azul").pack(pady=34)
