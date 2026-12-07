"""Tests for OrbitalX. Run with:  python -m pytest"""

import math

import numpy as np
import pytest

from atmospheric import atmosphere, temperature_pressure
from rocket_dynamics import Rocket, drag_force, rk4_step
from simulation import simulate_rocket, summarize
from utils import export_csv


# --- atmosphere: published 1976 standard atmosphere values
@pytest.mark.parametrize("h, T_expected, P_expected", [
    (0, 288.15, 101325),
    (11000, 216.65, 22632),
    (20000, 216.65, 5475),
    (32000, 228.65, 868),
    (47000, 270.65, 111),
])
def test_standard_atmosphere(h, T_expected, P_expected):
    T, P = temperature_pressure(h)
    assert T == pytest.approx(T_expected, abs=0.01)
    assert P == pytest.approx(P_expected, rel=0.005)


def test_speed_of_sound_at_sea_level():
    _, a = atmosphere(0)
    assert a == pytest.approx(340.3, abs=0.1)


# --- drag always pushes against the motion
def test_drag_opposes_motion():
    assert drag_force(1.0, 100.0, 0.5, 1.0) > 0      # going up, drag points down
    assert drag_force(1.0, -100.0, 0.5, 1.0) < 0     # coming down, drag points up


# --- the integrator itself: dy/dt = y from 0 to 1 should give e
def test_rk4_is_accurate():
    y, t, dt = np.array([1.0]), 0.0, 0.01
    for _ in range(100):
        y = rk4_step(t, y, dt, lambda t, y: y)
        t += dt
    assert y[0] == pytest.approx(math.e, rel=1e-9)


# --- whole flight
@pytest.fixture(scope="module")
def flight():
    results = simulate_rocket(Rocket())
    return results, summarize(results)


def test_goes_supersonic(flight):
    _, s = flight
    assert s["max_mach"] > 1.0


def test_comes_back_down_at_a_realistic_speed(flight):
    # with the old drag sign the rocket sped up on the way down, past 70 km/s
    _, s = flight
    assert 0 < s["landing_speed"] < 500


def test_burnout_happens_on_time(flight):
    _, s = flight
    assert s["burnout_time"] == pytest.approx(100.0, abs=0.02)


def test_mass_never_drops_below_dry_mass(flight):
    results, _ = flight
    assert results["mass"].min() == pytest.approx(500.0, abs=1e-6)


def test_too_heavy_to_lift_off():
    with pytest.raises(ValueError):
        simulate_rocket(Rocket(thrust_N=5000.0))


def test_csv_export(tmp_path, flight):
    results, _ = flight
    path = tmp_path / "flight.csv"
    export_csv(str(path), results)
    lines = path.read_text().splitlines()
    assert lines[0].startswith("Time (s)")
    assert len(lines) == len(results["time"]) + 1
