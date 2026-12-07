"""Fly the default rocket, print the key numbers, save the data and plot it."""

from rocket_dynamics import Rocket
from simulation import simulate_rocket, summarize
from utils import export_csv, plot_flight_data


def main():
    rocket = Rocket()   # change the numbers in Rocket() to try a different design
    results = simulate_rocket(rocket)
    s = summarize(results)

    print("OrbitalX flight summary")
    print(f"  Burnout       {s['burnout_time']:6.1f} s at {s['burnout_altitude'] / 1000:5.1f} km")
    print(f"  Top speed     {s['max_velocity']:6.1f} m/s")
    print(f"  Max Mach      {s['max_mach']:6.2f} at {s['max_mach_altitude'] / 1000:5.1f} km")
    print(f"  Apogee        {s['apogee'] / 1000:6.1f} km at {s['apogee_time']:.1f} s")
    print(f"  Landing       {s['flight_time']:6.1f} s, hitting the ground at {s['landing_speed']:.0f} m/s")

    export_csv("data/orbitalx_flight_data.csv", results)
    print("\nData saved to data/orbitalx_flight_data.csv")
    plot_flight_data(results, s, save_path="data/flight_plot.png")


if __name__ == "__main__":
    main()
