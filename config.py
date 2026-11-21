# config.py


class Configuracion:
    def __init__(self):
        # Valores del protocolo experimental
        self.intentos_por_bloque = 25
        self.pausa_corta_ms = 60 * 1000  # 1 minuto (entre los dos bloques de un juego)
        self.pausa_larga_ms = 120 * 1000  # 2 minutos (entre un juego y el otro)
        self.color_fondo = "#FAFAFA"

        # Fase de familiarización: intentos de práctica por juego (no se registran en el CSV)
        self.intentos_familiarizacion = 10

        # Variables independientes de tamaño
        self.radio_pelota = 21  # Para Recolección
        self.tamaño_ave = 30  # Para Caza

        self.velocidad_pelota = 4  # velocidad base de movimiento

        # Recolección: diferencia percibida (CIEDE2000) entre el fruto objetivo y los
        # distractores; es la misma para los 5 colores (ver colores.py). Mayor = más fácil.
        self.delta_e_recoleccion = 9

        # Recolección: hojas decorativas en los arbustos (colores distintos a los de los frutos)
        self.hojas_recoleccion = True

    @property
    def total_intentos_por_juego(self):
        return self.intentos_por_bloque * 2
