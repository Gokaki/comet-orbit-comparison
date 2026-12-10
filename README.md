# Comet orbits: separating perturbations from numerical error

A computational physics study comparing comet trajectories under different gravitational forces, with an analytic two-body reference to check the numerical methods.

[Architecture and file/data flow](docs/architecture.md)

To distinguish a force-model change from integration error, first check the Sun-only orbit against the analytic Kepler solution. Then compare the same initial comet orbit with Jupiter and Saturn included.

![Comet trajectories under the selected gravitational conditions](results/reference_20261203/orbit_comparison_methods.png)

[Model and numerical checks](docs/model-and-validation.md) · [Project contributions](docs/contributions.md)

## Who this helps and how to use it

Start with the saved results, then run a comparison using your chosen duration and sampling interval.

1. Inspect the saved trajectory plot above and the [reference parameters](results/reference_20261203/run_summary.json). Note the fixed Sun, prescribed planetary motion and common initial orbit before comparing the curves.
2. Read the two-body error plot below. It shows the numerical error for each method under the reference settings; it supplies a scale for interpreting the perturbed trajectories.
3. Install the listed dependencies and run the commands in the next section into a fresh directory. The main script writes trajectory CSVs, orbital-element figures, a validation table and `run_summary.json`.
4. Inspect the CSVs and summary alongside the plots. Change an initial-orbit or planet-selection parameter in `src/comet_dopri.py`, keep the other conditions fixed and use a new output directory for the comparison.

| Input or choice | Action | Inspectable output |
|---|---|---|
| Initial orbital elements and selected planetary forces | Integrate the same starting state with both methods | Trajectory CSVs and the orbit comparison |
| Sun-only model and solver tolerances | Compare numerical states with the Kepler solution | Position/velocity errors and conservation diagnostics |
| Saved sampled trajectories | Select the closest sampled Jupiter approach | [Closest-approach view](results/reference_20261203/closest_approach_snapshot.png) |

Use the [orbital-element plot](results/reference_20261203/orbital_elements_methods.png) to inspect changes in periapsis distance, eccentricity and direction. Read the closest-approach image as a minimum over the saved times.

## Choices that support comparison

Keeping the initial conditions fixed isolates the force-model change. A separate analytic reference checks numerical error in the case where that reference applies. Shared plot scales make changes between force conditions visible. CSVs and a parameter summary keep those images connected to inspectable numerical values.

Choose a fresh output directory for each comparison to keep its parameters and results together. Start with the short installation check before choosing a longer run.

## Run the comparison

Tested with Python 3.12, NumPy 2.3.5 and Matplotlib 3.11.1. From this directory:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python src/comet_dopri.py --years 100 --output-interval-years 0.05 --output-dir results/generated
python src/make_two_body_methods_validation.py --output-dir results/generated
python src/make_closest_approach_figure.py --output-dir results/generated
```

`comet_dopri.py` writes trajectory CSVs, orbit and orbital-element plots, a validation table and a JSON summary. The next commands produce the two-body error comparison and a view of the closest sampled approach to Jupiter. Use a new output directory to retain an earlier run.

For a short installation check, run the first script with `--years 2 --output-interval-years 0.1` and a separate output directory. The full 100-year example makes the differences easier to see. The two-body plotting script uses its own fixed 100-year comparison.

## What is being compared?

- Dormand–Prince 5(4), using adaptive time steps.
- Velocity Verlet, using a nominal step of one day and shorter steps at output times.
- The analytic Kepler solution for the Sun-only validation.
- A fixed Sun; Jupiter and Saturn follow prescribed circular orbits, and the comet has zero mass.

The initial comet has a semimajor axis of 9 au and eccentricity of 0.6. The model and units are described in [the model notes](docs/model-and-validation.md). Parameters at the top of `src/comet_dopri.py` define the planet selection and initial orbit; `--help` lists the runtime options.

## Check the result

![Two-body position errors against the Kepler solution](results/reference_20261203/two_body_error.png)

In the saved 100-year two-body comparison, the maximum sampled position errors are approximately **8.83 × 10⁻⁹ au** for Dormand–Prince and **1.10 × 10⁻⁴ au** for velocity Verlet with these settings. The values describe this initial condition, time span and sampling. The reference files are in `results/reference_20261203/`.

On 2026-12-07, the main program was rerun for 100 years in a separate directory. Its JSON summary matched the saved reference. The separate two-body plotting script reproduced the errors above.

## Files

| Path | Contents |
|---|---|
| `src/comet_dopri.py` | Forces, integrators, analytic reference, CSV export and comparison plots |
| `src/make_two_body_methods_validation.py` | Detailed two-body orbit and position-error figures |
| `src/make_closest_approach_figure.py` | Snapshot at the closest sampled Jupiter approach |
| `results/reference_20261203/` | Selected reference figures, two-body trajectories and run parameters |
| `docs/` | Model, validation and contribution notes |

## About the project

I designed the comparison between physical models and numerical methods, using the analytic Sun–comet solution to check integration error. I chose what to compare and how to inspect the results. AI helped me write and check the calculation and plotting code and prepare the documentation. The source, reference trajectories and figures record the settings and checks used in that comparison.
