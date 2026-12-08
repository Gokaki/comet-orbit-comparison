# Model and numerical checks

## Physical setup

Positions are in au, time in days and masses in solar masses. One Julian year is 365.25 days. The Sun remains at the origin, the planet positions are analytic circular functions of time, and the comet is a massless test particle. The acceleration is the sum of the selected direct gravitational terms. The equations contain no indirect acceleration term.

This is a prescribed-force course model. Planet trajectories do not respond to the comet or to one another. With moving planets, the comet moves in a time-dependent potential; the exported total-energy column therefore has a different interpretation from the conserved energy of the Sun-only problem.

The initial orbit has a semimajor axis of 9 au, eccentricity 0.6, longitude of periapsis 0 degrees and mean anomaly 180 degrees. Planet radii, phases and gravitational parameters are saved in `run_summary.json`.

## Numerical methods

The source implements Dormand–Prince 5(4) with an embedded error estimate and adaptive step sizes, and velocity Verlet with a nominal step of one day. Both methods stop at requested output times. The analytic two-body reference solves Kepler's equation and converts orbital elements into positions and velocities.

The reference run spans 100 Julian years, sampled every 0.05 year. It compares the Sun alone, the Sun with Jupiter, and the Sun with Jupiter and Saturn. The main program additionally evaluates the Sun-only solution at several tolerance settings and records position error, velocity error, energy drift, angular-momentum drift and computational counts in `validation_kepler.csv`.

## Reading the figures

`orbit_comparison_methods.png` uses the same spatial scale for the gravity conditions. `orbital_elements_methods.png` shows periapsis distance, eccentricity and periapsis direction over time. The separate two-body plotting script compares each numerical method with the analytic trajectory and plots position error over time.

The detailed two-body comparison uses `rtol=1e-11`, position absolute tolerance `1e-13` au and velocity absolute tolerance `1e-15` au/day for Dormand–Prince. Its maximum sampled position error is about `8.83296e-9` au. The one-day Verlet comparison gives about `1.10105e-4` au.

The closest-approach image selects the minimum Jupiter distance among the saved samples. Its time is 67.25 years and distance about 1.3754 au. The Saturn distance printed by that plotting script is the distance at the same Jupiter-event time. The minimum Saturn distance across the full run is a separate value in the JSON summary.

## Reproduction on 2026-12-07

The unmodified calculation was rerun using the bundled Python 3.12 environment, NumPy 2.3.5 and Matplotlib 3.11.1. All fields of the 100-year main-program summary matched the reference summary. The local packaging changes add portable output paths and output-directory arguments to the plotting scripts. These scripts were then run from the new directory and reproduced the two-body error values above.
