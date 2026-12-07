"""Equations of motion for a rocket flying straight up, and the RK4 step.

State: y = [altitude (m), velocity (m/s, up is positive), mass (kg)]
Forces: thrust while there's propellant, drag, and gravity that weakens
slightly with altitude.
"""

from dataclasses import dataclass

import numpy as np

from atmospheric import atmosphere

g0 = 9.80665           # m/s^2
EARTH_RADIUS = 6.371e6  # m


@dataclass
class Rocket:
    initial_mass_kg: float = 1000.0   # with propellant
    dry_mass_kg: float = 500.0        # once the propellant is gone
    thrust_N: float = 15000.0         # constant while burning
    mass_flow_kg_s: float = 5.0       # propellant burned per second
    drag_coefficient: float = 0.5
    area_m2: float = 1.0              # frontal area

    @property
    def burn_time(self):
        return (self.initial_mass_kg - self.dry_mass_kg) / self.mass_flow_kg_s


def gravity(h):
    """Gravity at altitude h, a bit weaker than g0 as you go up."""
    return g0 * (EARTH_RADIUS / (EARTH_RADIUS + max(h, 0.0))) ** 2


def drag_force(rho, v, Cd, A):
    """Drag, with a sign that always opposes the motion.

    Using v*|v| instead of v**2 matters on the way down: v**2 is always
    positive, which would make "drag" pull the rocket down even faster.
    """
    return 0.5 * rho * v * abs(v) * Cd * A


def derivatives(t, y, rocket, burning):
    """dy/dt for the state y. `burning` is decided once per time step by the
    simulation, so a single RK4 step never mixes engine-on and engine-off."""
    h, v, m = y
    rho, _ = atmosphere(h)

    thrust = rocket.thrust_N if burning else 0.0
    drag = drag_force(rho, v, rocket.drag_coefficient, rocket.area_m2)

    dhdt = v
    dvdt = (thrust - drag) / m - gravity(h)
    dmdt = -rocket.mass_flow_kg_s if burning else 0.0
    return np.array([dhdt, dvdt, dmdt])


def rk4_step(t, y, dt, deriv):
    """One 4th-order Runge-Kutta step. deriv(t, y) returns dy/dt."""
    k1 = deriv(t, y)
    k2 = deriv(t + dt / 2, y + dt * k1 / 2)
    k3 = deriv(t + dt / 2, y + dt * k2 / 2)
    k4 = deriv(t + dt, y + dt * k3)
    return y + (dt / 6) * (k1 + 2 * k2 + 2 * k3 + k4)
