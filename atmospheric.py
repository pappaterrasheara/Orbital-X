"""1976 US Standard Atmosphere, from sea level to 47 km.

Four layers, each with its own temperature trend:
  0-11 km   cools 6.5 K per km (troposphere)
  11-20 km  constant 216.65 K
  20-32 km  warms 1.0 K per km
  32-47 km  warms 2.8 K per km
Above 47 km the temperature is held at 270.65 K. The air there is so thin
(under 0.1% of sea level) that it barely matters for drag.
"""

import math

g0 = 9.80665      # standard gravity, m/s^2
R = 287.05        # gas constant for air, J/(kg K)
gamma = 1.4       # ratio of specific heats for air

# (base altitude m, base temperature K, lapse rate K/m)
_LAYERS = [
    (0.0,     288.15, -0.0065),
    (11000.0, 216.65,  0.0),
    (20000.0, 216.65,  0.0010),
    (32000.0, 228.65,  0.0028),
    (47000.0, 270.65,  0.0),
]


def _layer_pressure(h, base_h, base_T, lapse, base_P):
    if lapse == 0.0:
        return base_P * math.exp(-g0 * (h - base_h) / (R * base_T))
    T = base_T + lapse * (h - base_h)
    return base_P * (T / base_T) ** (-g0 / (R * lapse))


# pressure at the bottom of each layer, worked out once
_BASE_P = [101325.0]
for (h0, T0, L0), (h1, _, _) in zip(_LAYERS, _LAYERS[1:]):
    _BASE_P.append(_layer_pressure(h1, h0, T0, L0, _BASE_P[-1]))


def temperature_pressure(h):
    """Temperature (K) and pressure (Pa) at altitude h (m). Below 0 counts as 0."""
    h = max(h, 0.0)
    i = max(k for k, layer in enumerate(_LAYERS) if h >= layer[0])
    base_h, base_T, lapse = _LAYERS[i]
    T = base_T + lapse * (h - base_h)
    P = _layer_pressure(h, base_h, base_T, lapse, _BASE_P[i])
    return T, P


def atmosphere(h):
    """Air density (kg/m^3) and speed of sound (m/s) at altitude h (m)."""
    T, P = temperature_pressure(h)
    rho = P / (R * T)
    a = math.sqrt(gamma * R * T)
    return rho, a
