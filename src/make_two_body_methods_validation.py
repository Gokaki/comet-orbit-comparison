import argparse
import importlib.util
import math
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
duration_years = 100.0
output_interval_years = 0.05
duration_days = duration_years * model.julian_year_days
output_interval_days = output_interval_years * model.julian_year_days

varpi = math.radians(model.initial_varpi_deg)
mean_anomaly = math.radians(model.initial_mean_anomaly_deg)
initial_state = model.kepler_state_from_elements(
    model.initial_a,
    model.initial_e,
    varpi,
    mean_anomaly,
)

dopri = model.integrate_dopri5(
    initial_state,
    duration_days,
    output_interval_days,
    False,
    False,
    0.0,
    0.0,
    1.0e-11,
    1.0e-13,
    1.0e-15,
)
verlet = model.integrate_velocity_verlet(
    initial_state,
    duration_days,
    output_interval_days,
    False,
    False,
    0.0,
    0.0,
)
exact_dopri = model.kepler_states(
    dopri["times_days"],
    model.initial_a,
    model.initial_e,
    varpi,
    mean_anomaly,
)
exact_verlet = model.kepler_states(
    verlet["times_days"],
    model.initial_a,
    model.initial_e,
    varpi,
    mean_anomaly,
)

dopri_error = np.linalg.norm(dopri["states"][:, :2] - exact_dopri[:, :2], axis=1)
verlet_error = np.linalg.norm(verlet["states"][:, :2] - exact_verlet[:, :2], axis=1)

np.savetxt(
    output_dir / "two_body_method_errors.csv",
    np.column_stack((
        dopri["times_days"] / model.julian_year_days,
        dopri_error,
        verlet["times_days"] / model.julian_year_days,
        verlet_error,
    )),
    delimiter=",",
    header="time_dopri_years,dopri_position_error_au,time_verlet_years,verlet_position_error_au",
    comments="",
)

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 15,
    "axes.titlesize": 18,
    "axes.labelsize": 16,
    "xtick.labelsize": 14,
    "ytick.labelsize": 14,
    "legend.fontsize": 12,
    "axes.edgecolor": "black",
    "axes.labelcolor": "black",
    "xtick.color": "black",
    "ytick.color": "black",
    "text.color": "black",
})
figure, axes = plt.subplots(1, 2, figsize=(14, 5.6), facecolor="white")
for axis in axes:
    axis.set_facecolor("white")
    for spine in axis.spines.values():
        spine.set_color("black")
    axis.grid(color="black", alpha=0.18)

axes[0].plot(
    exact_dopri[:, 0], exact_dopri[:, 1],
    color="#008000", linestyle=(0, (12, 8)), linewidth=1.8, alpha=0.95,
    zorder=1, label="Kepler exact",
)
axes[0].plot(
    dopri["states"][:, 0], dopri["states"][:, 1],
    color="#FF0000", linestyle="-", linewidth=2.2, alpha=0.78,
    zorder=2, label="Dormand–Prince",
)
axes[0].plot(
    verlet["states"][:, 0], verlet["states"][:, 1],
    color="#0000FF", linestyle="-", linewidth=2.2, alpha=0.78,
    zorder=3, label="Velocity Verlet",
)
axes[0].scatter((0.0,), (0.0,), color="black", s=18, label="Sun")
axes[0].set_aspect("equal", adjustable="box")
axes[0].set_xlabel("x [au]")
axes[0].set_ylabel("y [au]")
axes[0].legend(labelcolor="black", fontsize=9, frameon=False)

axes[1].plot(
    dopri["times_days"] / model.julian_year_days,
    dopri_error,
    color="#FF0000", linestyle="-", linewidth=2.4, label="Dormand–Prince − Kepler",
)
axes[1].plot(
    verlet["times_days"] / model.julian_year_days,
    verlet_error,
    color="#0000FF", linestyle="-", linewidth=2.4, label="Velocity Verlet − Kepler",
)
axes[1].set_xlabel("time [Julian year]")
axes[1].set_ylabel("position error [au]")
axes[1].set_yscale("log")
axes[1].legend(labelcolor="black", fontsize=9, frameon=False)

figure.tight_layout()
figure.savefig(output_dir / "two_body_methods_validation.png", dpi=220, facecolor=figure.get_facecolor())
plt.close(figure)

orbit_figure, orbit_axis = plt.subplots(1, 1, figsize=(7.6, 6.4), facecolor="white")
orbit_axis.set_facecolor("white")
for spine in orbit_axis.spines.values():
    spine.set_color("black")
orbit_axis.grid(color="black", alpha=0.18)
orbit_axis.plot(
    exact_dopri[:, 0], exact_dopri[:, 1],
    color="#008000", linestyle=(0, (12, 8)), linewidth=1.8, alpha=0.95,
    zorder=1, label="Kepler exact",
)
orbit_axis.plot(
    dopri["states"][:, 0], dopri["states"][:, 1],
    color="#FF0000", linestyle="-", linewidth=2.2, alpha=0.78,
    zorder=2, label="Dormand–Prince",
)
orbit_axis.plot(
    verlet["states"][:, 0], verlet["states"][:, 1],
    color="#0000FF", linestyle="-", linewidth=2.2, alpha=0.78,
    zorder=3, label="Velocity Verlet",
)
orbit_axis.scatter((0.0,), (0.0,), color="black", s=24, label="Sun")
orbit_axis.set_aspect("equal", adjustable="box")
orbit_axis.set_xlabel("x [au]")
orbit_axis.set_ylabel("y [au]")
orbit_axis.legend(frameon=False, loc="lower right")
orbit_figure.tight_layout()
orbit_figure.savefig(
    output_dir / "two_body_orbit_overlay.png",
    dpi=220,
    facecolor=orbit_figure.get_facecolor(),
)
plt.close(orbit_figure)

dopri_figure, dopri_axis = plt.subplots(1, 1, figsize=(7.6, 6.4), facecolor="white")
dopri_axis.set_facecolor("white")
for spine in dopri_axis.spines.values():
    spine.set_color("black")
dopri_axis.grid(color="black", alpha=0.18)
dopri_axis.plot(
    dopri["states"][:, 0], dopri["states"][:, 1],
    color="#FF0000", linestyle="-", linewidth=2.4, alpha=0.82,
    zorder=1, label="Dormand–Prince",
)
dopri_axis.plot(
    exact_dopri[:, 0], exact_dopri[:, 1],
    color="#008000", linestyle=(0, (12, 8)), linewidth=2.0, alpha=0.95,
    zorder=2, label="Kepler exact",
)
dopri_axis.scatter((0.0,), (0.0,), color="black", s=24, label="Sun")
dopri_axis.set_aspect("equal", adjustable="box")
dopri_axis.set_xlabel("x [au]")
dopri_axis.set_ylabel("y [au]")
dopri_axis.legend(frameon=False, loc="lower right")
dopri_figure.tight_layout()
dopri_figure.savefig(
    output_dir / "two_body_orbit_dopri.png",
    dpi=220,
    facecolor=dopri_figure.get_facecolor(),
    bbox_inches="tight",
    pad_inches=0.05,
)
plt.close(dopri_figure)

verlet_figure, verlet_axis = plt.subplots(1, 1, figsize=(7.6, 6.4), facecolor="white")
verlet_axis.set_facecolor("white")
for spine in verlet_axis.spines.values():
    spine.set_color("black")
verlet_axis.grid(color="black", alpha=0.18)
verlet_axis.plot(
    verlet["states"][:, 0], verlet["states"][:, 1],
    color="#0000FF", linestyle="-", linewidth=2.4, alpha=0.82,
    zorder=1, label="Velocity Verlet",
)
verlet_axis.plot(
    exact_verlet[:, 0], exact_verlet[:, 1],
    color="#008000", linestyle=(0, (12, 8)), linewidth=2.0, alpha=0.95,
    zorder=2, label="Kepler exact",
)
verlet_axis.scatter((0.0,), (0.0,), color="black", s=24, label="Sun")
verlet_axis.set_aspect("equal", adjustable="box")
verlet_axis.set_xlabel("x [au]")
verlet_axis.set_ylabel("y [au]")
verlet_axis.legend(frameon=False, loc="lower right")
verlet_figure.tight_layout()
verlet_figure.savefig(
    output_dir / "two_body_orbit_verlet.png",
    dpi=220,
    facecolor=verlet_figure.get_facecolor(),
    bbox_inches="tight",
    pad_inches=0.05,
)
plt.close(verlet_figure)

error_figure, error_axis = plt.subplots(1, 1, figsize=(8.2, 4.8), facecolor="white")
error_axis.set_facecolor("white")
for spine in error_axis.spines.values():
    spine.set_color("black")
error_axis.grid(color="black", alpha=0.18)
error_axis.plot(
    dopri["times_days"] / model.julian_year_days,
    dopri_error,
    color="#FF0000", linestyle="-", linewidth=2.5,
    label="Dormand–Prince − Kepler",
)
error_axis.plot(
    verlet["times_days"] / model.julian_year_days,
    verlet_error,
    color="#0000FF", linestyle="-", linewidth=2.5,
    label="Velocity Verlet − Kepler",
)
error_axis.set_xlabel("time [Julian year]")
error_axis.set_ylabel("position error [au]")
error_axis.set_yscale("log")
error_axis.legend(frameon=False, loc="lower right")
error_figure.tight_layout()
error_figure.savefig(
    output_dir / "two_body_error.png",
    dpi=220,
    facecolor=error_figure.get_facecolor(),
    bbox_inches="tight",
    pad_inches=0.05,
)
plt.close(error_figure)

print(f"dopri_max_error_au={np.max(dopri_error):.12e}")
print(f"verlet_max_error_au={np.max(verlet_error):.12e}")
print(f"dopri_rmse_au={np.sqrt(np.mean(dopri_error**2)):.12e}")
print(f"verlet_rmse_au={np.sqrt(np.mean(verlet_error**2)):.12e}")
