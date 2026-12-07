# OrbitalX

A Python simulator for a rocket flying straight up: it burns, goes supersonic, coasts to its highest point and falls back down. The equations of motion are solved step by step with 4th-order Runge-Kutta (RK4), with real air density and speed of sound from the standard atmosphere.

![Altitude, velocity and Mach number over a full flight](docs/flight.png)

## Running it

```bash
pip install -r requirements.txt
python main.py
```

```
OrbitalX flight summary
  Burnout        100.0 s at  19.0 km
  Top speed      433.0 m/s
  Max Mach        1.47 at  19.0 km
  Apogee          26.4 km at 137.6 s
  Landing        260.3 s, hitting the ground at 133 m/s
```

It saves the full time history to `data/orbitalx_flight_data.csv` and the plot to `data/flight_plot.png`.

To try a different rocket, change the numbers in `Rocket()` in `main.py`, like `Rocket(thrust_N=20000, area_m2=0.5)`.

## What's in the model

The default rocket starts at 1000 kg with 500 kg of propellant, burns 5 kg/s for 100 seconds and makes 15 kN of thrust. Every 0.01 s the simulator works out:

- **Thrust** while there's propellant left, then zero
- **Drag**, 0.5 * rho * v * |v| * Cd * A, which always pushes against the direction of motion
- **Gravity**, slightly weaker with altitude: g0 * (R / (R + h))^2
- **Air density and speed of sound** from the 1976 standard atmosphere, up to 47 km

A few things the flight shows:
- Top speed is right at burnout, at about 19 km, where it reaches Mach 1.47.
- On the way down it passes Mach 1 again around 170 to 200 s, because the air up high is too thin to slow it, then drag takes over lower down.
- It lands at about 133 m/s, close to the terminal velocity of a 500 kg body with this drag. There's no parachute in the model.

## Good to know

- The flight is perfectly vertical: no wind, no pitch-over, no rotation of the Earth.
- The drag coefficient is a constant 0.5. Real rockets have more drag near Mach 1.
- Thrust doesn't change with altitude (real engines gain a bit as the outside pressure drops).

## Tests

```bash
pip install -r requirements-dev.txt
python -m pytest
```

They check the atmosphere against published values from sea level to 47 km, the RK4 step against a known answer, that drag opposes the motion, and the whole flight: it goes supersonic, burns out at exactly 100 s, never loses more than its propellant, and lands at a believable speed. They run on GitHub on every push.

## How it's organized

```
main.py              runs a flight, prints the summary, saves the CSV and plot
simulation.py        flies from liftoff to landing, and summarizes the flight
rocket_dynamics.py   the rocket's numbers, the forces and the RK4 step
atmospheric.py       standard atmosphere up to 47 km
utils.py             CSV export and plotting
tests/               pytest tests
docs/flight.png      the plot above
```

## Ideas for later

- A parachute that opens after apogee
- Drag that changes with Mach number
- Pitching over, so the flight isn't purely vertical
- More than one stage

## License

MIT, see [LICENSE](LICENSE).
