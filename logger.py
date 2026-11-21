# logger.py
import csv
import os
import re
import sys

NOMBRE_CARPETA_EXE = "Resultados Caza-Recoleccion"


def es_ejecutable():
    """True cuando corre como .exe generado con PyInstaller."""
    return getattr(sys, "frozen", False)


def _carpeta_documentos():
    """Carpeta Documentos real del usuario (respeta redirecciones a OneDrive en Windows)."""
    if sys.platform == "win32":
        try:
            import ctypes
            from ctypes import wintypes

            buf = ctypes.create_unicode_buffer(wintypes.MAX_PATH)
            # CSIDL_PERSONAL = 5 -> "Documentos"
            if ctypes.windll.shell32.SHGetFolderPathW(None, 5, None, 0, buf) == 0 and buf.value:
                return buf.value
        except Exception:
            pass
    docs = os.path.join(os.path.expanduser("~"), "Documents")
    return docs if os.path.isdir(docs) else None


def carpeta_resultados():
    """Carpeta donde se guardan los CSV.

    - Con Python (python main.py): el directorio actual, igual que antes.
    - Como .exe: Documentos/Resultados Caza-Recoleccion. Así el participante encuentra el
      archivo aunque haya abierto el .exe directamente desde el .zip (que Windows ejecuta
      en una carpeta temporal que luego se borra).
    """
    if not es_ejecutable():
        return os.getcwd()
    candidatos = [
        _carpeta_documentos(),
        os.path.expanduser("~"),
        os.path.dirname(sys.executable),
    ]
    for base in candidatos:
        if not base:
            continue
        carpeta = os.path.join(base, NOMBRE_CARPETA_EXE)
        try:
            os.makedirs(carpeta, exist_ok=True)
            return carpeta
        except OSError:
            continue
    return os.getcwd()


def _nombre_seguro(texto):
    """Quita caracteres no válidos en nombres de archivo de Windows (\\ / : * ? " < > |)."""
    limpio = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", str(texto)).strip(" .")
    return limpio or "participante"


ENCABEZADO = [
    "ID_Participante", "Sexo_Biologico", "Semilla", "Juego", "Bloque", "Intento", "Precision",
    "Latencia_ms", "Horas_Juego_Semana",
    "Dispositivo",  # mouse / touchpad
    "Practica",  # 1 = completó la fase de familiarización, 0 = no la hizo
    # Estímulo de cada intento (vacío en las filas del otro juego)
    "Color", "Color_Distractor", "Color_Objetivo",  # Recolección
    "Velocidad_px_s", "Vel_X_px_s", "Vel_Y_px_s",  # Caza (velocidad inicial del ave)
]

CAMPOS_ESTIMULO = ["color", "color_distractor", "color_objetivo", "velocidad", "vel_x", "vel_y"]


def _leer_encabezado(ruta):
    try:
        with open(ruta, newline='', encoding='utf-8', errors='replace') as f:
            return next(csv.reader(f), None)
    except OSError:
        return None


class Logger:
    def __init__(self):
        self.filename = ""

    def set_participante(self, p_id):
        # Crea un archivo único para cada participante
        base = os.path.join(carpeta_resultados(), f"resultados_{_nombre_seguro(p_id)}")
        self.filename = base + ".csv"
        # Si ya existe un archivo de ese ID con otras columnas (versión anterior del
        # programa), no se mezclan formatos: se usa resultados_ID_2.csv, _3, ...
        n = 2
        while os.path.exists(self.filename) and _leer_encabezado(self.filename) != ENCABEZADO:
            self.filename = f"{base}_{n}.csv"
            n += 1

        if not os.path.exists(self.filename):
            with open(self.filename, mode='w', newline='', encoding='utf-8') as file:
                csv.writer(file).writerow(ENCABEZADO)

    def registrar(self, p_id, sexo, semilla, juego, bloque, intento, precision, latencia,
                  horas_juego="", dispositivo="", practica="", estimulo=None):
        estimulo = estimulo or {}
        with open(self.filename, mode='a', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow([p_id, sexo, semilla, juego, bloque, intento, precision,
                             round(latencia, 2), horas_juego, dispositivo, practica]
                            + [estimulo.get(campo, "") for campo in CAMPOS_ESTIMULO])
