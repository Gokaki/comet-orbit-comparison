import argparse
import csv
import importlib.util
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


code_path = Path(__file__).with_name("comet_dopri.py")
spec = importlib.util.spec_from_file_location("comet_dopri", code_path)
model = importlib.util.module_from_spec(spec)
spec.loader.exec_module(model)

parser = argparse.ArgumentParser()
parser.add_argument("--output-dir", type=Path, default=code_path.parent.parent / "results" / "generated")
arguments = parser.parse_args()
output_dir = arguments.output_dir
output_dir.mkdir(parents=True, exist_ok=True)
csv_path = output_dir / "dopri5_sun_jupiter_saturn.csv"

with csv_path.open(encoding="utf-8", newline="") as file:
    rows = list(csv.DictReader(file))

time_years = np.array([float(row["time_years"]) for row in rows])
comet = np.array(
    [[float(row["x_au"]), float(row["y_au"])] for row in rows]
)
jupiter_distance = np.array(
    [float(row["jupiter_distance_au"]) for row in rows]
)
saturn_distance = np.array(
    [float(row["saturn_distance_au"]) for row in rows]
)

index = int(np.nanargmin(jupiter_distance))
time_days = time_years[index] * model.julian_year_days
jupiter = model.circular_planet_position(
    time_days,
    model.jupiter_circular_radius,
    np.deg2rad(model.jupiter_phase_deg),
)
saturn = model.circular_planet_position(
    time_days,
    model.saturn_circular_radius,
    np.deg2rad(model.saturn_phase_deg),
)
sun = np.array((0.0, 0.0))

figure, axes = plt.subplots(1, 2, figsize=(12.0, 5.4), facecolor="white")
for axis in axes:
    axis.set_facecolor("white")
    axis.grid(color="black", alpha=0.18)
    for spine in axis.spines.values():
        spine.set_color("black")

points = {
    "Sun": (sun, "#000000", 55),
    "Comet": (comet[index], "#FF0000", 45),
    "Jupiter": (jupiter, "#008000", 45),
    "Saturn": (saturn, "#00008B", 45),
}

for axis in axes:
    for label, (position, color, size) in points.items():
        axis.scatter(
            position[0],
            position[1],
            color=color,
            s=size,
            label=label,
            zorder=3,
        )
    axis.set_aspect("equal", adjustable="box")
    axis.set_xlabel("x [au]")
    axis.set_ylabel("y [au]")

axes[0].set_title("Closest approach: full view")
axes[0].set_xlim(-16.0, 16.0)
axes[0].set_ylim(-16.0, 16.0)
axes[0].legend(loc="upper right", fontsize=9, frameon=False)

center = 0.5 * (comet[index] + jupiter)
half_width = max(0.35, 2.8 * jupiter_distance[index])
axes[1].set_title("Closest approach: comet and Jupiter")
axes[1].set_xlim(center[0] - half_width, center[0] + half_width)
axes[1].set_ylim(center[1] - half_width, center[1] + half_width)
axes[1].text(
    0.03,
    0.97,
    f"t = {time_years[index]:.2f} yr\n"
    f"d(comet, Jupiter) = {jupiter_distance[index]:.3f} au\n"
    f"d(comet, Saturn) = {saturn_distance[index]:.3f} au",
    transform=axes[1].transAxes,
    va="top",
    ha="left",
    fontsize=10,
    color="black",
)

figure.tight_layout()
figure.savefig(output_dir / "closest_approach_snapshot.png", dpi=220, facecolor="white")
plt.close(figure)

print(f"closest_approach_time_years={time_years[index]:.12e}")
print(f"closest_jupiter_distance_au={jupiter_distance[index]:.12e}")
print(f"closest_saturn_distance_au={saturn_distance[index]:.12e}")
