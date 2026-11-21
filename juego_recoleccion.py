# juego_recoleccion.py
import tkinter as tk
import random
import time
import math

from colores import DELTA_E_POR_DEFECTO, paleta


# Colores de hojas: tonos apagados (salvia, oliva claro, verde agua, caqui) elegidos para quedar
# lejos de TODOS los colores de frutos (rojo, azul, morado, naranja, verde) y del fondo.
# Con la paleta calibrada (colores.py), la distancia CIEDE2000 mínima entre una hoja y
# cualquier fruto es ΔE00 ≈ 15.6, más del doble que la diferencia objetivo-distractor (9).
COLORES_HOJA = ["#A8C3A0", "#C3CA94", "#8FB5A8", "#D9D1A0", "#B9C9B0", "#A5BFA3"]


class JuegoRecoleccion(tk.Frame):
    def __init__(self, parent, controlador):
        super().__init__(parent)
        self.controlador = controlador
        self.canvas = tk.Canvas(self, bg="#F5F2EB", highlightthickness=0)
        self.canvas.pack(expand=True, fill=tk.BOTH)
        self.start_time = 0
        self.posiciones_ramas = []
        self.segmentos_ramas = []
        self.estimulo = {}

    def iniciar(self):
        self.canvas.delete("all")
        self.canvas.update_idletasks()
        ancho = self.canvas.winfo_width()
        alto = self.canvas.winfo_height()

        if ancho <= 1 or alto <= 1:
            ancho, alto = 800, 600

        self.posiciones_ramas = []
        self.segmentos_ramas = []

        # 1. Generar 2 arbustos masivos que se expandan por toda la pantalla
        posiciones_base = [
            ancho * 0.3,
            ancho * 0.7,
        ]  # Distribuidos a la izquierda y derecha

        for x_base in posiciones_base:
            y_base = alto + 50
            angulo_base = -math.pi / 2 + random.uniform(-0.1, 0.1)

            self.dibujar_rama_fractal(
                x_base,
                y_base,
                angulo=angulo_base,
                longitud=alto * 0.28,  # Ramas iniciales muy largas
                profundidad=6,  # Mayor profundidad para más ramas
                grosor=14,  # Base gruesa
            )

        # Hojas: se dibujan antes que los frutos (quedan debajo) y con un RNG propio,
        # para no alterar la secuencia aleatoria global determinada por la semilla.
        if getattr(self.controlador.config, "hojas_recoleccion", True):
            self.dibujar_hojas()

        r = self.controlador.config.radio_pelota
        d = r * 2

        # Paleta calibrada: misma diferencia percibida (ΔE00) entre objetivo y distractor en
        # los cinco colores (ver colores.py). Son 5 opciones, igual que antes, así que
        # random.choice consume la secuencia aleatoria exactamente igual.
        delta_e = getattr(self.controlador.config, "delta_e_recoleccion", DELTA_E_POR_DEFECTO)
        nombre_color, color_distractor, color_target = random.choice(paleta(delta_e))
        # Se registra en el CSV para analizar el desempeño por color
        self.estimulo = {
            "color": nombre_color,
            "color_distractor": color_distractor,
            "color_objetivo": color_target,
        }

        # 2. Filtrado espacial para evitar superposición de los frutos
        posiciones_elegidas = []
        random.shuffle(self.posiciones_ramas)
        distancia_minima = d + 5  # Diámetro del fruto + 5px de separación obligatoria

        for pos in self.posiciones_ramas:
            # Evitar que se generen fuera de los límites visibles de la pantalla
            if pos[0] < d or pos[0] > ancho - d or pos[1] < d or pos[1] > alto - d:
                continue

            superpone = False
            for elegida in posiciones_elegidas:
                if (
                    math.hypot(pos[0] - elegida[0], pos[1] - elegida[1])
                    < distancia_minima
                ):
                    superpone = True
                    break

            if not superpone:
                posiciones_elegidas.append(pos)
                if len(posiciones_elegidas) >= 51:
                    break

        # Fallback de seguridad: Si la pantalla es muy pequeña o el radio muy grande,
        # forzar posiciones que no se superpongan demasiado
        intentos = 0
        while len(posiciones_elegidas) < 51 and intentos < 2000:
            nx = random.randint(d, ancho - d)
            ny = random.randint(d, alto - d)
            superpone = False
            for elegida in posiciones_elegidas:
                if math.hypot(nx - elegida[0], ny - elegida[1]) < distancia_minima:
                    superpone = True
                    break
            if not superpone:
                posiciones_elegidas.append((nx, ny))
            intentos += 1

        # Último recurso extremo si los parámetros del usuario son imposibles matemáticamente
        while len(posiciones_elegidas) < 51:
            posiciones_elegidas.append(
                (random.randint(d, ancho - d), random.randint(d, alto - d))
            )

        # 3. Distribuir los frutos incorrectos (distractores)
        for i in range(50):
            cx, cy = posiciones_elegidas[i]
            x = cx - r
            y = cy - r
            self.canvas.create_oval(
                x,
                y,
                x + d,
                y + d,
                fill=color_distractor,
                outline="#2E2E2E",
                width=2,
                tags="distractor",
            )

        # 4. Posicionar el fruto objetivo (Target)
        cx_obj, cy_obj = posiciones_elegidas[50]
        x_obj = cx_obj - r
        y_obj = cy_obj - r
        self.canvas.create_oval(
            x_obj,
            y_obj,
            x_obj + d,
            y_obj + d,
            fill=color_target,
            outline="#2E2E2E",
            width=2,
            tags="target",
        )

        self.canvas.tag_raise("distractor")
        self.canvas.tag_raise("target")

        self.canvas.tag_bind("target", "<Button-1>", self.acierto)
        self.canvas.tag_bind("distractor", "<Button-1>", self.fallo)
        self.canvas.bind("<Button-1>", self.clic_fondo)

        self.start_time = time.time()

    def dibujar_rama_fractal(self, x, y, angulo, longitud, profundidad, grosor):
        if profundidad == 0:
            return

        x_fin = x + longitud * math.cos(angulo)
        y_fin = y + longitud * math.sin(angulo)

        color_rama = random.choice(["#5D4037", "#4E342E", "#6D4C41", "#8D6E63"])
        self.canvas.create_line(
            x,
            y,
            x_fin,
            y_fin,
            fill=color_rama,
            width=grosor,
            tags="arbusto",
            capstyle=tk.ROUND,
        )

        self.segmentos_ramas.append((x, y, x_fin, y_fin, angulo, profundidad))

        # Extraemos múltiples puntos a lo largo de la rama para tener más opciones viables
        self.posiciones_ramas.append((x_fin, y_fin))
        self.posiciones_ramas.append((x + (x_fin - x) * 0.33, y + (y_fin - y) * 0.33))
        self.posiciones_ramas.append((x + (x_fin - x) * 0.66, y + (y_fin - y) * 0.66))

        # Ramificación: 2 a 3 ramas asegurando apertura expansiva
        num_sub_ramas = random.randint(2, 3)
        for _ in range(num_sub_ramas):
            # Ángulo muy ancho para cubrir toda la pantalla horizontalmente
            nuevo_angulo = angulo + random.uniform(-math.pi / 2.1, math.pi / 2.1)
            # Retención de longitud muy alta para llegar al techo
            nueva_longitud = longitud * random.uniform(0.65, 0.85)
            nuevo_grosor = max(1, grosor - 2)

            self.dibujar_rama_fractal(
                x_fin,
                y_fin,
                nuevo_angulo,
                nueva_longitud,
                profundidad - 1,
                nuevo_grosor,
            )

    def dibujar_hojas(self):
        # Semilla derivada de la geometría de los arbustos: mismo arbusto -> mismas hojas
        semilla = int(sum(s[2] + s[3] for s in self.segmentos_ramas) * 1000) % (2**32)
        rng = random.Random(semilla)

        for x, y, x_fin, y_fin, angulo, prof in self.segmentos_ramas:
            if prof > 4:  # solo en las ramas más finas / externas
                continue
            for _ in range(2):
                t = rng.uniform(0.35, 1.0)
                bx = x + (x_fin - x) * t
                by = y + (y_fin - y) * t
                ang = angulo + rng.choice([-1, 1]) * rng.uniform(0.5, 1.2)
                largo = rng.uniform(13, 22)
                ancho = largo * 0.45
                forma = [(0, 0), (0.3, -0.5), (0.7, -0.4), (1, 0), (0.7, 0.4), (0.3, 0.5)]
                ca, sa = math.cos(ang), math.sin(ang)
                pts = []
                for u, v in forma:
                    lx, ly = u * largo, v * ancho * 2
                    pts += [bx + lx * ca - ly * sa, by + lx * sa + ly * ca]
                self.canvas.create_polygon(
                    pts, fill=rng.choice(COLORES_HOJA), outline="", smooth=True,
                    tags=("arbusto", "hoja"),  # clic en una hoja cuenta como fallo, igual que una rama
                )

    def acierto(self, event):
        latencia = (time.time() - self.start_time) * 1000
        self.canvas.unbind("<Button-1>")
        self.controlador.registrar_resultado(1, latencia, self.estimulo)

    def fallo(self, event):
        latencia = (time.time() - self.start_time) * 1000
        self.canvas.unbind("<Button-1>")
        self.controlador.registrar_resultado(0, latencia, self.estimulo)

    def clic_fondo(self, event):
        items = self.canvas.find_withtag("current")
        if not items or "arbusto" in self.canvas.gettags(items[0]):
            self.fallo(event)
