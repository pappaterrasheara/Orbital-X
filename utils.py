"""Saving the flight data and plotting it."""

import csv
import os


def export_csv(filename, results):
    """Write the time history to a CSV file (one row per time step)."""
    folder = os.path.dirname(filename)
    if folder:
        os.makedirs(folder, exist_ok=True)
    columns = ["time", "altitude", "velocity", "mach", "mass"]
    header = ["Time (s)", "Altitude (m)", "Velocity (m/s)", "Mach number", "Mass (kg)"]
    with open(filename, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(zip(*(results[c] for c in columns)))


def plot_flight_data(results, summary, save_path=None, show=True):
    """Altitude, velocity and Mach number over the flight, with burnout and
    apogee marked, and a line at Mach 1."""
    import matplotlib.pyplot as plt   # only needed for plotting

    t = results["time"]
    fig, axes = plt.subplots(3, 1, figsize=(10, 8), sharex=True)
    panels = [("altitude", "Altitude (km)", 1e-3), ("velocity", "Velocity (m/s)", 1.0), ("mach", "Mach number", 1.0)]
    for ax, (key, label, scale) in zip(axes, panels):
        ax.plot(t, results[key] * scale, linewidth=2)
        ax.axvline(summary["burnout_time"], color="gray", linestyle="--", linewidth=1)
        ax.axvline(summary["apogee_time"], color="gray", linestyle=":", linewidth=1)
        ax.set_ylabel(label)
        ax.grid(alpha=0.3)

    axes[0].text(summary["burnout_time"], 0, " burnout", color="gray", va="bottom")
    axes[0].text(summary["apogee_time"], 0, " apogee", color="gray", va="bottom")
    axes[2].axhline(1.0, color="red", linestyle="--", linewidth=1)
    axes[2].text(t[-1], 1.0, "Mach 1 ", color="red", ha="right", va="bottom")
    axes[-1].set_xlabel("Time (s)")
    fig.suptitle("OrbitalX: vertical flight, liftoff to landing")
    fig.tight_layout()

    if save_path:
        fig.savefig(save_path, dpi=150)
    if show:
        plt.show()
    plt.close(fig)
