import argparse
import csv
import json
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


# Set the model parameters here. Units are au, days and solar masses.
include_jupiter = True
include_saturn = True
velocity_verlet_step_days = 1.0
plot_alpha = 0.75

project_root = Path(__file__).resolve().parents[1]
default_output_dir = project_root / "results" / "generated"
julian_year_days = 365.25

mu_sun = 0.0002959122082841195
mu_jupiter = 2.825345825225792e-7
mu_saturn = 8.458960684356836e-8

jupiter_circular_radius = 5.2044
saturn_circular_radius = 9.5826
jupiter_phase_deg = 156.5448210124592
saturn_phase_deg = 0.0

initial_a = 9.0
initial_e = 0.6
initial_varpi_deg = 0.0
initial_mean_anomaly_deg = 180.0


def solve_kepler(mean_anomaly, eccentricity, iterations=20):
    # Solve Kepler's equation M = E - e sin(E) with Newton's method.
    mean = np.asarray(mean_anomaly, dtype=float)
    reduced = np.remainder(mean, 2.0 * np.pi)
    eccentric_anomaly = np.full_like(reduced, np.pi)
    if eccentricity < 0.8:
        eccentric_anomaly = reduced.copy()
    for _ in range(iterations):
        eccentric_anomaly -= (
            eccentric_anomaly
            - eccentricity * np.sin(eccentric_anomaly)
            - reduced
        ) / (1.0 - eccentricity * np.cos(eccentric_anomaly))
    if np.ndim(mean_anomaly) == 0:
        return float(eccentric_anomaly)
    return eccentric_anomaly


def kepler_state_from_elements(a, eccentricity, varpi, mean_anomaly):
    # Convert the orbital elements into a heliocentric state at t = 0.
    mean_motion = math.sqrt(mu_sun / a**3)
    eccentric_anomaly = solve_kepler(mean_anomaly, eccentricity)
    position_orbit = np.array(
        (
            a * (math.cos(eccentric_anomaly) - eccentricity),
            a
            * math.sqrt(1.0 - eccentricity**2)
            * math.sin(eccentric_anomaly),
        )
    )
    velocity_orbit = (
        a
        * mean_motion
        / (1.0 - eccentricity * math.cos(eccentric_anomaly))
        * np.array(
            (
                -math.sin(eccentric_anomaly),
                math.sqrt(1.0 - eccentricity**2)
                * math.cos(eccentric_anomaly),
            )
        )
    )
    cosine = math.cos(varpi)
    sine = math.sin(varpi)
    position = np.array(
        (
            cosine * position_orbit[0] - sine * position_orbit[1],
            sine * position_orbit[0] + cosine * position_orbit[1],
        )
    )
    velocity = np.array(
        (
            cosine * velocity_orbit[0] - sine * velocity_orbit[1],
            sine * velocity_orbit[0] + cosine * velocity_orbit[1],
        )
    )
    return np.concatenate((position, velocity))


def kepler_states(times_days, a, eccentricity, varpi, mean_anomaly):
    # Evaluate the analytic Sun-comet two-body solution at the requested times.
    times = np.asarray(times_days, dtype=float)
    mean_motion = math.sqrt(mu_sun / a**3)
    eccentric_anomaly = solve_kepler(
        mean_anomaly + mean_motion * times, eccentricity
    )
    position_orbit = np.column_stack(
        (
            a * (np.cos(eccentric_anomaly) - eccentricity),
            a
            * math.sqrt(1.0 - eccentricity**2)
            * np.sin(eccentric_anomaly),
        )
    )
    velocity_orbit = (
        a
        * mean_motion
        / (1.0 - eccentricity * np.cos(eccentric_anomaly))[:, None]
        * np.column_stack(
            (
                -np.sin(eccentric_anomaly),
                math.sqrt(1.0 - eccentricity**2)
                * np.cos(eccentric_anomaly),
            )
        )
    )
    cosine = math.cos(varpi)
    sine = math.sin(varpi)
    position = np.column_stack(
        (
            cosine * position_orbit[:, 0] - sine * position_orbit[:, 1],
            sine * position_orbit[:, 0] + cosine * position_orbit[:, 1],
        )
    )
    velocity = np.column_stack(
        (
            cosine * velocity_orbit[:, 0] - sine * velocity_orbit[:, 1],
            sine * velocity_orbit[:, 0] + cosine * velocity_orbit[:, 1],
        )
    )
    return np.column_stack((position, velocity))


def circular_planet_position(time_days, radius, phase):
    # Calculate a planet position on a circular orbit centered on the Sun.
    mean_motion = math.sqrt(mu_sun / radius**3)
    angle = phase + mean_motion * time_days
    return radius * np.array((math.cos(angle), math.sin(angle)))


def circular_planet_positions(times_days, radius, phase):
    # Evaluate the circular planet orbit at multiple output times.
    times = np.asarray(times_days, dtype=float)
    mean_motion = math.sqrt(mu_sun / radius**3)
    angles = phase + mean_motion * times
    return radius * np.column_stack((np.cos(angles), np.sin(angles)))


def gravitational_acceleration(
    time_days,
    position,
    use_jupiter,
    use_saturn,
    jupiter_phase,
    saturn_phase,
):
    # Sum the solar and selected planet accelerations acting on the comet.
    radius = np.linalg.norm(position)
    acceleration = -mu_sun * position / radius**3
    if use_jupiter:
        displacement = (
            circular_planet_position(
                time_days, jupiter_circular_radius, jupiter_phase
            )
            - position
        )
        distance = np.linalg.norm(displacement)
        acceleration += mu_jupiter * displacement / distance**3
    if use_saturn:
        displacement = (
            circular_planet_position(
                time_days, saturn_circular_radius, saturn_phase
            )
            - position
        )
        distance = np.linalg.norm(displacement)
        acceleration += mu_saturn * displacement / distance**3
    return acceleration


def right_hand_side(
    time_days,
    state,
    use_jupiter,
    use_saturn,
    jupiter_phase,
    saturn_phase,
):
    # Return the time derivative of the state (x, y, vx, vy).
    acceleration = gravitational_acceleration(
        time_days,
        state[:2],
        use_jupiter,
        use_saturn,
        jupiter_phase,
        saturn_phase,
    )
    return np.array((state[2], state[3], acceleration[0], acceleration[1]))


def dopri5_step(
    time_days,
    state,
    step_days,
    use_jupiter,
    use_saturn,
    jupiter_phase,
    saturn_phase,
):
    # Calculate the seven stages of Dormand-Prince RK5(4)7M.
    rhs = lambda time, value: right_hand_side(
        time,
        value,
        use_jupiter,
        use_saturn,
        jupiter_phase,
        saturn_phase,
    )
    k1 = rhs(time_days, state)
    k2 = rhs(
        time_days + step_days / 5.0,
        state + step_days * k1 / 5.0,
    )
    k3 = rhs(
        time_days + 3.0 * step_days / 10.0,
        state + step_days * (3.0 * k1 + 9.0 * k2) / 40.0,
    )
    k4 = rhs(
        time_days + 4.0 * step_days / 5.0,
        state
        + step_days
        * (44.0 * k1 / 45.0 - 56.0 * k2 / 15.0 + 32.0 * k3 / 9.0),
    )
    k5 = rhs(
        time_days + 8.0 * step_days / 9.0,
        state
        + step_days
        * (
            19372.0 * k1 / 6561.0
            - 25360.0 * k2 / 2187.0
            + 64448.0 * k3 / 6561.0
            - 212.0 * k4 / 729.0
        ),
    )
    k6 = rhs(
        time_days + step_days,
        state
        + step_days
        * (
            9017.0 * k1 / 3168.0
            - 355.0 * k2 / 33.0
            + 46732.0 * k3 / 5247.0
            + 49.0 * k4 / 176.0
            - 5103.0 * k5 / 18656.0
        ),
    )
    k7 = rhs(
        time_days + step_days,
        state
        + step_days
        * (
            35.0 * k1 / 384.0
            + 500.0 * k3 / 1113.0
            + 125.0 * k4 / 192.0
            - 2187.0 * k5 / 6784.0
            + 11.0 * k6 / 84.0
        ),
    )
    fifth = state + step_days * (
        35.0 * k1 / 384.0
        + 500.0 * k3 / 1113.0
        + 125.0 * k4 / 192.0
        - 2187.0 * k5 / 6784.0
        + 11.0 * k6 / 84.0
    )
    fourth = state + step_days * (
        5179.0 * k1 / 57600.0
        + 7571.0 * k3 / 16695.0
        + 393.0 * k4 / 640.0
        - 92097.0 * k5 / 339200.0
        + 187.0 * k6 / 2100.0
        + k7 / 40.0
    )
    return fifth, fifth - fourth


def velocity_verlet_step(
    time_days,
    state,
    step_days,
    use_jupiter,
    use_saturn,
    jupiter_phase,
    saturn_phase,
):
    # Update position, then velocity using the average of the old and new accelerations.
    acceleration_now = gravitational_acceleration(
        time_days,
        state[:2],
        use_jupiter,
        use_saturn,
        jupiter_phase,
        saturn_phase,
    )
    position = (
        state[:2]
        + step_days * state[2:4]
        + 0.5 * step_days**2 * acceleration_now
    )
    acceleration_next = gravitational_acceleration(
        time_days + step_days,
        position,
        use_jupiter,
        use_saturn,
        jupiter_phase,
        saturn_phase,
    )
    velocity = state[2:4] + 0.5 * step_days * (
        acceleration_now + acceleration_next
    )
    return np.concatenate((position, velocity))


def integrate_dopri5(
    initial_state,
    duration_days,
    output_interval_days,
    use_jupiter,
    use_saturn,
    jupiter_phase,
    saturn_phase,
    rtol,
    atol_position,
    atol_velocity,
):
    # Advance adaptive DOPRI steps while landing on requested output times.
    state = np.asarray(initial_state, dtype=float).copy()
    time_days = 0.0
    next_output = 0.0
    step_days = 1.0
    maximum_step_days = 30.0
    accepted = 0
    rejected = 0
    rhs_calls = 0
    times = []
    states = []
    time_tolerance = 1.0e-10 * max(1.0, duration_days)
    atol = np.array(
        (atol_position, atol_position, atol_velocity, atol_velocity)
    )

    while True:
        if time_days >= next_output - time_tolerance:
            times.append(min(next_output, duration_days))
            states.append(state.copy())
            next_output += output_interval_days
        if time_days >= duration_days - time_tolerance:
            break

        target = min(next_output, duration_days)
        step_days = min(step_days, target - time_days, maximum_step_days)
        candidate, error = dopri5_step(
            time_days,
            state,
            step_days,
            use_jupiter,
            use_saturn,
            jupiter_phase,
            saturn_phase,
        )
        rhs_calls += 7
        scale = atol + rtol * np.maximum(np.abs(state), np.abs(candidate))
        error_norm = float(np.max(np.abs(error) / scale))

        if error_norm <= 1.0:
            state = candidate
            time_days += step_days
            accepted += 1
            factor = 5.0 if error_norm == 0.0 else min(
                5.0, max(0.2, 0.9 * error_norm ** (-0.2))
            )
            step_days = min(maximum_step_days, step_days * factor)
        else:
            rejected += 1
            step_days *= max(0.1, 0.9 * error_norm ** (-0.2))

    return {
        "times_days": np.asarray(times),
        "states": np.asarray(states),
        "accepted_steps": accepted,
        "rejected_steps": rejected,
        "rhs_calls": rhs_calls,
    }


def integrate_velocity_verlet(
    initial_state,
    duration_days,
    output_interval_days,
    use_jupiter,
    use_saturn,
    jupiter_phase,
    saturn_phase,
):
    # Advance velocity Verlet with a nominal one-day step and record requested times.
    state = np.asarray(initial_state, dtype=float).copy()
    time_days = 0.0
    next_output = output_interval_days
    accepted = 0
    rhs_calls = 0
    times = [0.0]
    states = [state.copy()]
    time_tolerance = 1.0e-10 * max(1.0, duration_days)

    while time_days < duration_days - time_tolerance:
        target = min(next_output, duration_days)
        step_days = min(
            velocity_verlet_step_days,
            target - time_days,
        )
        state = velocity_verlet_step(
            time_days,
            state,
            step_days,
            use_jupiter,
            use_saturn,
            jupiter_phase,
            saturn_phase,
        )
        time_days += step_days
        accepted += 1
        rhs_calls += 2
        if time_days >= target - time_tolerance:
            times.append(target)
            states.append(state.copy())
            next_output += output_interval_days

    return {
        "times_days": np.asarray(times),
        "states": np.asarray(states),
        "accepted_steps": accepted,
        "rejected_steps": 0,
        "rhs_calls": rhs_calls,
    }


def orbital_elements(states):
    # Calculate a, e, q, periapsis direction and specific angular momentum.
    positions = states[:, :2]
    velocities = states[:, 2:4]
    radius = np.linalg.norm(positions, axis=1)
    speed_squared = np.sum(velocities**2, axis=1)
    radial_product = np.sum(positions * velocities, axis=1)
    h = positions[:, 0] * velocities[:, 1] - positions[:, 1] * velocities[:, 0]
    energy_sun = 0.5 * speed_squared - mu_sun / radius
    semimajor_axis = -mu_sun / (2.0 * energy_sun)
    eccentricity_vector = (
        (speed_squared - mu_sun / radius)[:, None] * positions
        - radial_product[:, None] * velocities
    ) / mu_sun
    eccentricity = np.linalg.norm(eccentricity_vector, axis=1)
    periapsis_distance = h**2 / (mu_sun * (1.0 + eccentricity))
    periapsis_direction = np.unwrap(
        np.arctan2(eccentricity_vector[:, 1], eccentricity_vector[:, 0])
    )
    return {
        "a": semimajor_axis,
        "e": eccentricity,
        "q": periapsis_distance,
        "varpi": periapsis_direction,
        "e_vector": eccentricity_vector,
        "h": h,
        "energy_sun": energy_sun,
    }


def system_diagnostics(
    result,
    use_jupiter,
    use_saturn,
    jupiter_phase,
    saturn_phase,
):
    # Collect orbital elements, planet distances and energy diagnostics for output.
    times_days = result["times_days"]
    states = result["states"]
    elements = orbital_elements(states)

    if use_jupiter:
        jupiter_positions = circular_planet_positions(
            times_days, jupiter_circular_radius, jupiter_phase
        )
        distance_jupiter = np.linalg.norm(
            states[:, :2] - jupiter_positions, axis=1
        )
    else:
        jupiter_positions = np.full((times_days.size, 2), np.nan)
        distance_jupiter = np.full(times_days.size, np.nan)

    if use_saturn:
        saturn_positions = circular_planet_positions(
            times_days, saturn_circular_radius, saturn_phase
        )
        distance_saturn = np.linalg.norm(
            states[:, :2] - saturn_positions, axis=1
        )
    else:
        saturn_positions = np.full((times_days.size, 2), np.nan)
        distance_saturn = np.full(times_days.size, np.nan)

    energy_total = elements["energy_sun"].copy()
    if use_jupiter:
        energy_total -= mu_jupiter / distance_jupiter
    if use_saturn:
        energy_total -= mu_saturn / distance_saturn

    if use_jupiter and not use_saturn:
        jupiter_mean_motion = math.sqrt(
            mu_sun / jupiter_circular_radius**3
        )
        rotating_integral = energy_total - jupiter_mean_motion * elements["h"]
    else:
        rotating_integral = np.full(times_days.size, np.nan)

    return {
        "times_days": times_days,
        "times_years": times_days / julian_year_days,
        "states": states,
        "accepted_steps": result["accepted_steps"],
        "rejected_steps": result["rejected_steps"],
        "rhs_calls": result["rhs_calls"],
        "jupiter_positions": jupiter_positions,
        "saturn_positions": saturn_positions,
        "distance_jupiter": distance_jupiter,
        "distance_saturn": distance_saturn,
        "energy_total": energy_total,
        "rotating_integral": rotating_integral,
        **elements,
    }


def write_csv(file_path, columns):
    # Write the dictionary columns to CSV in their shared time order.
    names = list(columns)
    rows = zip(*(np.asarray(columns[name]).tolist() for name in names))
    with file_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(names)
        writer.writerows(rows)


def save_run(name, diagnostic, output_dir):
    # Save state, orbital elements, distances and diagnostics to a time-series CSV.
    write_csv(
        output_dir / f"{name}.csv",
        {
            "time_years": diagnostic["times_years"],
            "x_au": diagnostic["states"][:, 0],
            "y_au": diagnostic["states"][:, 1],
            "vx_au_day": diagnostic["states"][:, 2],
            "vy_au_day": diagnostic["states"][:, 3],
            "a_au": diagnostic["a"],
            "e": diagnostic["e"],
            "q_au": diagnostic["q"],
            "varpi_deg": np.degrees(diagnostic["varpi"]),
            "jupiter_distance_au": diagnostic["distance_jupiter"],
            "saturn_distance_au": diagnostic["distance_saturn"],
            "energy_sun_au2_day2": diagnostic["energy_sun"],
            "energy_total_au2_day2": diagnostic["energy_total"],
            "h_au2_day": diagnostic["h"],
            "rotating_integral_au2_day2": diagnostic["rotating_integral"],
        },
    )


def run_kepler_validation(
    initial_state,
    a,
    eccentricity,
    varpi,
    mean_anomaly,
    duration_years,
    output_interval_years,
    output_dir,
):
    # Compare DOPRI with the analytic Kepler solution for the Sun-only problem.
    rows = []
    for rtol, atol_position, atol_velocity in (
        (1.0e-8, 1.0e-10, 1.0e-12),
        (1.0e-10, 1.0e-12, 1.0e-14),
        (1.0e-12, 1.0e-14, 1.0e-16),
    ):
        result = integrate_dopri5(
            initial_state,
            duration_years * julian_year_days,
            output_interval_years * julian_year_days,
            False,
            False,
            0.0,
            0.0,
            rtol,
            atol_position,
            atol_velocity,
        )
        exact = kepler_states(
            result["times_days"],
            a,
            eccentricity,
            varpi,
            mean_anomaly,
        )
        difference = result["states"] - exact
        elements = orbital_elements(result["states"])
        energy_start = elements["energy_sun"][0]
        h_start = elements["h"][0]
        rows.append(
            {
                "rtol": rtol,
                "atol_position_au": atol_position,
                "atol_velocity_au_day": atol_velocity,
                "max_position_error_au": np.max(
                    np.linalg.norm(difference[:, :2], axis=1)
                ),
                "rmse_position_error_au": np.sqrt(
                    np.mean(np.sum(difference[:, :2] ** 2, axis=1))
                ),
                "max_velocity_error_au_day": np.max(
                    np.linalg.norm(difference[:, 2:4], axis=1)
                ),
                "relative_energy_drift": np.max(
                    np.abs(elements["energy_sun"] - energy_start)
                )
                / abs(energy_start),
                "relative_angular_momentum_drift": np.max(
                    np.abs(elements["h"] - h_start)
                )
                / abs(h_start),
                "accepted_steps": result["accepted_steps"],
                "rejected_steps": result["rejected_steps"],
                "rhs_calls": result["rhs_calls"],
            }
        )
    write_csv(
        output_dir / "validation_kepler.csv",
        {name: [row[name] for row in rows] for name in rows[0]},
    )
    return rows


def make_comparison_plots(results, output_dir):
    # Use separate gravity panels, colors for conditions and line styles for methods.
    condition_labels = {
        "sun_only": "Sun only",
        "sun_jupiter": "Sun + Jupiter",
        "sun_jupiter_saturn": "Sun + Jupiter + Saturn",
    }
    condition_colors = {
        "sun_only": "#FF0000",
        "sun_jupiter": "#008000",
        "sun_jupiter_saturn": "#00008B",
    }
    method_labels = {
        "dopri5": "Dormand–Prince",
        "velocity_verlet": "Velocity Verlet",
    }
    conditions = list(results["dopri5"])

    figure, axes = plt.subplots(
        1,
        len(conditions),
        figsize=(15.0, 5.2),
        sharex=True,
        sharey=True,
    )
    axes = np.atleast_1d(axes)
    for axis, condition in zip(axes, conditions):
        dopri = results["dopri5"][condition]
        verlet = results["velocity_verlet"][condition]
        color = condition_colors[condition]
        axis.plot(
            dopri["states"][:, 0],
            dopri["states"][:, 1],
            color=color,
            linestyle="-",
            linewidth=2.0,
            alpha=plot_alpha,
            label=method_labels["dopri5"],
        )
        axis.plot(
            verlet["states"][:, 0],
            verlet["states"][:, 1],
            color=color,
            linestyle="--",
            linewidth=2.0,
            alpha=plot_alpha,
            label=method_labels["velocity_verlet"],
        )
        if condition != "sun_only":
            axis.plot(
                dopri["jupiter_positions"][:, 0],
                dopri["jupiter_positions"][:, 1],
                color="#808080",
                linestyle=(0, (5, 3)),
                linewidth=1.4,
                alpha=0.85,
            )
        if condition == "sun_jupiter_saturn":
            axis.plot(
                dopri["saturn_positions"][:, 0],
                dopri["saturn_positions"][:, 1],
                color="#808080",
                linestyle=(0, (2, 2)),
                linewidth=1.4,
                alpha=0.85,
            )
        axis.scatter((0.0,), (0.0,), color="black", s=25, zorder=4)
        axis.set_title(condition_labels[condition])
        axis.set_xlabel("x [au]")
        axis.set_xlim(-16.0, 16.0)
        axis.set_ylim(-16.0, 16.0)
        axis.set_aspect("equal", adjustable="box")
        axis.grid(alpha=0.25)
    axes[0].set_ylabel("y [au]")
    condition_handles = [
        plt.Line2D(
            [0],
            [0],
            color=condition_colors[name],
            linewidth=2.0,
            label=condition_labels[name],
        )
        for name in conditions
    ]
    orbit_method_handles = [
        plt.Line2D(
            [0],
            [0],
            color="black",
            linestyle="-" if name == "dopri5" else "--",
            linewidth=2.0,
            label=method_labels[name],
        )
        for name in ("dopri5", "velocity_verlet")
    ]
    planet_handle = plt.Line2D(
        [0],
        [0],
        color="#808080",
        linestyle=(0, (5, 3)),
        linewidth=1.4,
        label="Planet circular orbit",
    )
    figure.legend(
        handles=condition_handles + orbit_method_handles + [planet_handle],
        loc="lower center",
        bbox_to_anchor=(0.5, 0.025),
        ncol=4,
        fontsize=9,
        frameon=False,
    )
    figure.suptitle("Comet orbits under three gravitational conditions")
    figure.tight_layout(rect=(0, 0.18, 1, 0.92))
    figure.savefig(output_dir / "orbit_comparison_methods.png", dpi=220)
    plt.close(figure)

    figure, axes = plt.subplots(4, 1, figsize=(12.0, 12.0), sharex=True)
    quantities = (
        ("a", "a [au]"),
        ("e", "e"),
        ("q", "q [au]"),
        ("varpi", "varpi [deg]"),
    )
    event_condition = (
        "sun_jupiter_saturn"
        if "sun_jupiter_saturn" in results["dopri5"]
        else "sun_jupiter"
    )
    event_diagnostic = results["dopri5"][event_condition]
    closest_events = []
    for name, key, linestyle in (
        ("Jupiter closest", "distance_jupiter", (0, (5, 3))),
        ("Saturn closest", "distance_saturn", (0, (2, 2))),
    ):
        distance = event_diagnostic[key]
        if np.any(np.isfinite(distance)):
            index = int(np.nanargmin(distance))
            closest_events.append(
                {
                    "name": name,
                    "time": float(event_diagnostic["times_years"][index]),
                    "distance": float(distance[index]),
                    "linestyle": linestyle,
                }
            )
    for axis, (name, ylabel) in zip(axes, quantities):
        for method in ("dopri5", "velocity_verlet"):
            for condition in conditions:
                diagnostic = results[method][condition]
                values = diagnostic[name]
                if name == "varpi":
                    values = np.degrees(values)
                axis.plot(
                    diagnostic["times_years"],
                    values,
                    color=condition_colors[condition],
                    linestyle="-" if method == "dopri5" else "--",
                    linewidth=2.0,
                    alpha=plot_alpha,
                )
        for event in closest_events:
            axis.axvline(
                event["time"],
                color="#555555",
                linestyle=event["linestyle"],
                linewidth=1.2,
                alpha=0.8,
            )
        axis.set_ylabel(ylabel)
        axis.grid(alpha=0.25)
    axes[-1].set_xlabel("time [Julian year]")
    axes[0].set_title("Orbital elements from two integration methods")
    element_method_handles = [
        plt.Line2D(
            [0],
            [0],
            color="black",
            linestyle="-" if name == "dopri5" else "--",
            linewidth=1.5,
            label=method_labels[name],
        )
        for name in ("dopri5", "velocity_verlet")
    ]
    event_handles = [
        plt.Line2D(
            [0],
            [0],
            color="#555555",
            linestyle=event["linestyle"],
            linewidth=1.2,
            label=f'{event["name"]}: {event["time"]:.2f} yr, '
            f'd = {event["distance"]:.3f} au',
        )
        for event in closest_events
    ]
    axes[0].legend(
        handles=condition_handles + element_method_handles + event_handles,
        loc="upper right",
        fontsize=8,
        ncol=3,
        frameon=False,
    )
    figure.tight_layout()
    figure.savefig(output_dir / "orbital_elements_methods.png", dpi=220)
    plt.close(figure)


def main():
    # Run both integrators and the selected forces from the same initial state.
    parser = argparse.ArgumentParser()
    parser.add_argument("--years", type=float, default=100.0)
    parser.add_argument("--output-interval-years", type=float, default=0.05)
    parser.add_argument("--rtol", type=float, default=1.0e-11)
    parser.add_argument("--atol-position", type=float, default=1.0e-13)
    parser.add_argument("--atol-velocity", type=float, default=1.0e-15)
    parser.add_argument("--output-dir", type=Path, default=default_output_dir)
    arguments = parser.parse_args()
    arguments.output_dir.mkdir(parents=True, exist_ok=True)

    varpi = math.radians(initial_varpi_deg)
    mean_anomaly = math.radians(initial_mean_anomaly_deg)
    jupiter_phase = math.radians(jupiter_phase_deg)
    saturn_phase = math.radians(saturn_phase_deg)
    initial_state = kepler_state_from_elements(
        initial_a,
        initial_e,
        varpi,
        mean_anomaly,
    )

    condition_specs = {"sun_only": (False, False)}
    if include_jupiter:
        condition_specs["sun_jupiter"] = (True, False)
        if include_saturn:
            condition_specs["sun_jupiter_saturn"] = (True, True)

    output_dir = arguments.output_dir
    validation = run_kepler_validation(
        initial_state,
        initial_a,
        initial_e,
        varpi,
        mean_anomaly,
        arguments.years,
        arguments.output_interval_years,
        output_dir,
    )

    results = {"dopri5": {}, "velocity_verlet": {}}
    for condition, (use_jupiter, use_saturn) in condition_specs.items():
        dopri_result = integrate_dopri5(
            initial_state,
            arguments.years * julian_year_days,
            arguments.output_interval_years * julian_year_days,
            use_jupiter,
            use_saturn,
            jupiter_phase,
            saturn_phase,
            arguments.rtol,
            arguments.atol_position,
            arguments.atol_velocity,
        )
        verlet_result = integrate_velocity_verlet(
            initial_state,
            arguments.years * julian_year_days,
            arguments.output_interval_years * julian_year_days,
            use_jupiter,
            use_saturn,
            jupiter_phase,
            saturn_phase,
        )
        results["dopri5"][condition] = system_diagnostics(
            dopri_result,
            use_jupiter,
            use_saturn,
            jupiter_phase,
            saturn_phase,
        )
        results["velocity_verlet"][condition] = system_diagnostics(
            verlet_result,
            use_jupiter,
            use_saturn,
            jupiter_phase,
            saturn_phase,
        )

    for method, condition_results in results.items():
        for condition, diagnostic in condition_results.items():
            save_run(f"{method}_{condition}", diagnostic, output_dir)
    make_comparison_plots(results, output_dir)

    method_summaries = {}
    for method, condition_results in results.items():
        method_summaries[method] = {}
        for condition, diagnostic in condition_results.items():
            summary_row = {
                "accepted_steps": int(diagnostic["accepted_steps"]),
                "rejected_steps": int(diagnostic["rejected_steps"]),
                "rhs_calls": int(diagnostic["rhs_calls"]),
                "q_range_au": [
                    float(np.min(diagnostic["q"])),
                    float(np.max(diagnostic["q"])),
                ],
                "e_range": [
                    float(np.min(diagnostic["e"])),
                    float(np.max(diagnostic["e"])),
                ],
                "varpi_change_deg": float(
                    np.degrees(
                        diagnostic["varpi"][-1] - diagnostic["varpi"][0]
                    )
                ),
            }
            if np.any(np.isfinite(diagnostic["distance_jupiter"])):
                summary_row["minimum_jupiter_distance_au"] = float(
                    np.nanmin(diagnostic["distance_jupiter"])
                )
            if np.any(np.isfinite(diagnostic["distance_saturn"])):
                summary_row["minimum_saturn_distance_au"] = float(
                    np.nanmin(diagnostic["distance_saturn"])
                )
            method_summaries[method][condition] = summary_row

    comparison_condition = (
        "sun_jupiter_saturn"
        if "sun_jupiter_saturn" in results["dopri5"]
        else list(results["dopri5"])[-1]
    )
    dopri = results["dopri5"][comparison_condition]
    verlet = results["velocity_verlet"][comparison_condition]
    summary = {
        "unit_system": "au, day, solar mass",
        "model": "fixed Sun at origin + analytic circular planets + massless comet",
        "equation": "rddot = solar gravity + selected Jupiter and Saturn gravity",
        "indirect_term": False,
        "duration_years": arguments.years,
        "output_interval_years": arguments.output_interval_years,
        "rtol": arguments.rtol,
        "atol_position_au": arguments.atol_position,
        "atol_velocity_au_day": arguments.atol_velocity,
        "include_jupiter": include_jupiter,
        "include_saturn": include_saturn,
        "integrators": ["dopri5", "velocity_verlet"],
        "velocity_verlet_step_days": velocity_verlet_step_days,
        "conditions": list(condition_specs),
        "initial_orbital_elements": {
            "a_au": initial_a,
            "e": initial_e,
            "varpi_deg": initial_varpi_deg,
            "mean_anomaly_deg": initial_mean_anomaly_deg,
            "q_au": initial_a * (1.0 - initial_e),
            "aphelion_distance_au": initial_a * (1.0 + initial_e),
        },
        "initial_state": {
            "x_au": float(initial_state[0]),
            "y_au": float(initial_state[1]),
            "vx_au_day": float(initial_state[2]),
            "vy_au_day": float(initial_state[3]),
        },
        "mu_sun_au3_day2": mu_sun,
        "mu_jupiter_au3_day2": mu_jupiter,
        "mu_saturn_au3_day2": mu_saturn,
        "jupiter_circular_radius_au": jupiter_circular_radius,
        "saturn_circular_radius_au": saturn_circular_radius,
        "jupiter_phase_deg": jupiter_phase_deg,
        "saturn_phase_deg": saturn_phase_deg,
        "method_summaries": method_summaries,
        "dopri5_vs_velocity_verlet_final_position_difference_au": float(
            np.linalg.norm(dopri["states"][-1, :2] - verlet["states"][-1, :2])
        ),
        "validation": validation,
    }
    (output_dir / "run_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
