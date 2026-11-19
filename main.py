# main.py
import os
import time
import tkinter as tk
import traceback
from tkinter import messagebox

import tema
from config import Configuracion
from controlador import ExperimentController
from logger import carpeta_resultados
from vistas_ui import PantallaBienvenida


def instalar_manejador_errores(root):
    """En el .exe no hay consola: si algo falla, se avisa en pantalla y se guarda un registro."""

    def reportar(tipo, valor, tb):
        texto = "".join(traceback.format_exception(tipo, valor, tb))
        ruta = os.path.join(carpeta_resultados(), "registro_errores.txt")
        try:
            with open(ruta, "a", encoding="utf-8") as f:
                f.write(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} ---\n{texto}\n")
        except OSError:
            ruta = "(no se pudo guardar)"
        messagebox.showerror(
            "Error inesperado",
            "Ocurrió un error en el programa. Por favor avisa al investigador y envíale "
            f"este archivo:\n\n{ruta}",
        )

    root.report_callback_exception = reportar


if __name__ == "__main__":
    root = tk.Tk()
    root.title("Caza vs Recolección")
    root.configure(bg=tema.FONDO)
    # Mismo tamaño que antes (1000x700): el área de juego condiciona el estímulo.
    tema.centrar_ventana(root, 1000, 700)
    # Tamaño fijo: si el participante maximiza la ventana cambiaría el área de juego
    # (distribución de frutos, recorrido del ave) y con ello el estímulo.
    root.resizable(False, False)
    instalar_manejador_errores(root)

    # Inicializar estado global y controlador
    config_app = Configuracion()
    controlador = ExperimentController(root)

    # Mostrar la primera pantalla
    pantalla_inicio = PantallaBienvenida(root, controlador, config_app)
    pantalla_inicio.pack(expand=True, fill=tk.BOTH)

    root.mainloop()
