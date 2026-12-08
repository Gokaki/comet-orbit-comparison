# Architecture and calculation flow

[Usage and existing results](../README.md) · [Physical model and numerical checks](model-and-validation.md)

Use this map when deciding which part of the comparison to inspect or change. The calculation starts with local numerical parameters. It does not require an observed orbit, catalogue download or external data service.

## Files and responsibilities

| File or directory | Responsibility |
|---|---|
| [src/comet_dopri.py](../src/comet_dopri.py) | Physical constants, initial orbit, prescribed planet positions, numerical methods, diagnostics, CSVs and main comparison plots |
| [src/make_two_body_methods_validation.py](../src/make_two_body_methods_validation.py) | A separate fixed-duration two-body calculation and detailed method/error figures |
| [src/make_closest_approach_figure.py](../src/make_closest_approach_figure.py) | Reads an existing local trajectory CSV and draws the closest sampled Jupiter approach |
| [requirements.txt](../requirements.txt) | Tested NumPy and Matplotlib versions |
| [results/reference_20261203/](../results/reference_20261203/) | Selected saved numerical reference and figures |
| [docs/contributions.md](contributions.md) | Existing contribution and preparation record |

New generated output goes into the selected output directory, normally `results/generated/`, which is ignored by Git. Source defaults are in the Python module; there is no configuration-file loader.

## From parameters to a trajectory

`main()` parses duration, output interval, tolerances and output directory. `kepler_state_from_elements()` converts the initial orbital elements to the planar state `[x, y, vx, vy]`. Both integration methods start with that same state.

`gravitational_acceleration()` evaluates solar gravity and any selected Jupiter/Saturn terms. Planet positions come from `circular_planet_position()` and `circular_planet_positions()`. `right_hand_side()` supplies the state derivative for `dopri5_step()`; the other method uses `velocity_verlet_step()`. The integration drivers stop at requested output times and retain their step/function-call counts.

The physical setup is a fixed Sun, massless comet and prescribed circular planets. Planetary trajectories are not evolved by a self-consistent N-body solver. Units are au, days and solar masses; the command-line duration and sampling interval use Julian years.

## From a trajectory to a check or figure

- `orbital_elements()` and `system_diagnostics()` derive orbital quantities, distances and diagnostic arrays. Energy in a time-dependent planetary potential must be interpreted using the actual model.
- `save_run()` calls `write_csv()` to save `time_years`, positions, velocities, orbital elements, planetary distances and diagnostic quantities. The method/force-condition names distinguish the CSV files.
- `make_comparison_plots()` creates the orbit and orbital-element comparisons. `main()` saves model settings and summaries to `run_summary.json`.
- `run_kepler_validation()` compares Sun-only Dormand–Prince integrations at several tolerances with `kepler_states()` and writes `validation_kepler.csv`. It is part of the calculation, not a separate automated test suite.

The detailed two-body plotting script imports the model and **recomputes** both integrations over its own fixed 100-year interval. It writes `two_body_method_errors.csv` and figures; it does not simply redraw an earlier CSV and does not inherit the main command's `--years` setting.

The closest-approach script instead reads `dopri5_sun_jupiter_saturn.csv` from its selected output directory. Its minimum is taken over saved samples. The main calculation must have produced that CSV first.

## Where to work next

| Question | Start here | Keep comparable |
|---|---|---|
| Does changing the force model change the orbit? | Model constants and force selection in the main module | Initial comet state, method and output sampling |
| Does solver accuracy affect the result? | Integration drivers and Kepler validation | Sun-only physical model and reference definition |
| Is a visual difference only a plotting choice? | Comparison plotting function or closest-approach script | Underlying CSV and parameter summary |

The programs create directories with `exist_ok=True` and write named output files. Choose a fresh output directory because named files can be overwritten. Keep reference files unchanged when exploring another setting.

The saved reference and recorded reproduction are described in the model notes.
