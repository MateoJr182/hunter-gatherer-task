# colores.py
"""Paleta calibrada del juego de Recolección.

Los cinco colores comparten la misma luminosidad (L* = 62) y la misma croma (C* = 50) en
CIELAB; solo cambia el tono. El fruto objetivo es el mismo color pero MÁS OSCURO, con la
diferencia de luminosidad necesaria para que la diferencia percibida CIEDE2000 (ΔE00) sea
idéntica en los cinco colores.

¿Por qué solo luminosidad?
  - Con a* y b* iguales, ΔE00 depende solo de la luminosidad, así que los cinco colores
    tienen exactamente la misma dificultad teórica.
  - En objetos pequeños (frutos de ~40 px) las diferencias de tono o saturación, sobre todo
    en azules, se perciben mucho peor de lo que indica ΔE00; las de luminosidad no.
  - Las personas con daltonismo (más frecuente en hombres) distinguen la luminosidad igual
    que el resto, así que no se confunde con la variable sexo biológico.

La paleta anterior tenía ΔE00 muy desiguales (morado 9.2, rojo 11.8, azul 19.8 casi sin
cambio de luminosidad, naranja 28.1 y verde 29.7).
"""
import math

L_DISTRACTOR = 62
CROMA = 50
DELTA_E_POR_DEFECTO = 9  # ≈ dificultad del antiguo par morado

# (nombre, tono h en grados CIELAB). Se mantiene el orden de la paleta anterior
# (rojo, azul, morado, naranja, verde): la misma semilla elige la misma familia de color.
TONOS = [("rojo", 32), ("azul", 278), ("morado", 318), ("naranja", 62), ("verde", 142)]


def _lab_a_hex(L, a, b):
    """CIELAB (D65) -> sRGB en formato #RRGGBB."""
    fy = (L + 16) / 116
    fx, fz = fy + a / 500, fy - b / 200

    def finv(t):
        return t ** 3 if t ** 3 > 0.008856 else (t - 16 / 116) / 7.787

    X, Y, Z = 0.95047 * finv(fx), finv(fy), 1.08883 * finv(fz)
    lineal = (
        3.2404542 * X - 1.5371385 * Y - 0.4985314 * Z,
        -0.9692660 * X + 1.8760108 * Y + 0.0415560 * Z,
        0.0556434 * X - 0.2040259 * Y + 1.0572252 * Z,
    )

    def gamma(v):
        v = min(1.0, max(0.0, v))
        return 12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055

    return "#%02X%02X%02X" % tuple(round(255 * gamma(v)) for v in lineal)


def _sl(l_medio):
    """Ponderación de luminosidad de CIEDE2000."""
    return 1 + 0.015 * (l_medio - 50) ** 2 / math.sqrt(20 + (l_medio - 50) ** 2)


def delta_l(delta_e, l_distractor=L_DISTRACTOR):
    """ΔL* que produce el ΔE00 pedido cuando solo cambia la luminosidad (objetivo más oscuro)."""
    lo, hi = 0.0, 60.0
    for _ in range(60):  # bisección
        m = (lo + hi) / 2
        if m / _sl(l_distractor - m / 2) > delta_e:
            hi = m
        else:
            lo = m
    return lo


def paleta(delta_e=DELTA_E_POR_DEFECTO):
    """Lista de (nombre, hex_distractor, hex_objetivo), en el orden de TONOS."""
    dl = delta_l(delta_e)
    resultado = []
    for nombre, h in TONOS:
        a = CROMA * math.cos(math.radians(h))
        b = CROMA * math.sin(math.radians(h))
        resultado.append((nombre, _lab_a_hex(L_DISTRACTOR, a, b), _lab_a_hex(L_DISTRACTOR - dl, a, b)))
    return resultado
