"""Run a whole flight, from liftoff until the rocket comes back down."""

import numpy as np

from atmospheric import atmosphere
from rocket_dynamics import Rocket, derivatives, gravity, rk4_step


def simulate_rocket(rocket=None, dt=0.01, t_max=2000.0):
    """Fly the rocket and return the time history as numpy arrays.

    Stops when the rocket hits the ground (or at t_max, as a safety net).
    """
    rocket = rocket or Rocket()
    if rocket.dry_mass_kg >= rocket.initial_mass_kg:
        raise ValueError("Dry mass has to be less than the starting mass.")
    weight = rocket.initial_mass_kg * gravity(0.0)
    if rocket.thrust_N <= weight:
        raise ValueError(f"Thrust {rocket.thrust_N:.0f} N can't lift a {weight:.0f} N rocket off the pad.")

    burn_time = rocket.burn_time
    t = 0.0
    y = np.array([0.0, 0.0, rocket.initial_mass_kg])
    rows = []
    while t <= t_max:
        _, a = atmosphere(y[0])
        rows.append((t, y[0], y[1], abs(y[1]) / a, y[2]))

        burning = t < burn_time - 1e-9
        step = min(dt, burn_time - t) if burning else dt   # land exactly on burnout
        y = rk4_step(t, y, step, lambda tt, yy: derivatives(tt, yy, rocket, burning))
        t = burn_time if (burning and step < dt) else t + step

        if y[0] < 0:          # back on the ground
            break

    t, h, v, mach, m = (np.array(col) for col in zip(*rows))
    return {"time": t, "altitude": h, "velocity": v, "mach": mach, "mass": m,
            "burn_time": rocket.burn_time}


def summarize(results):
    """The numbers worth printing: apogee, top speed, max Mach and so on."""
    t, h, v, mach = results["time"], results["altitude"], results["velocity"], results["mach"]
    i_apogee = int(np.argmax(h))
    i_vmax = int(np.argmax(v))
    i_burnout = min(int(np.searchsorted(t, results["burn_time"])), len(t) - 1)
    return {
        "burnout_time": t[i_burnout],
        "burnout_altitude": h[i_burnout],
        "max_velocity": v[i_vmax],
        "max_mach": float(np.max(mach)),
        "max_mach_altitude": h[int(np.argmax(mach))],
        "apogee": h[i_apogee],
        "apogee_time": t[i_apogee],
        "flight_time": t[-1],
        "landing_speed": abs(v[-1]),
    }
