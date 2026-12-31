# Sharpa Wave 01 research log

## Accounting

Development started at Unix time 1798704543. The last search and comparison run was recorded after 246.4 seconds. The search and comparisons took **2,145 episodes and 10,253,500 physics steps**, including short trials and early stops. The original static check added 1,000 steps and five post-freeze checks added 50,000. The original experiment therefore used **2,151 runs and 10,304,500 steps**. Rechecks finished about 290 seconds after round A started, or about eight minutes after the initial resource check including local monitoring setup. These figures exclude later repository maintenance, model inspection, resets and rendering. Repeat runs add no independent samples.

| Round | Episodes | Physics steps | Palm contact stops |
|---|---:|---:|---:|
| A | 25 | 64,470 | 20 |
| B | 510 | 1,237,230 | 28 |
| C | 190 | 1,255,840 | 2 |
| D | 349 | 1,540,840 | 5 |
| E | 355 | 1,936,840 | 4 |
| F | 572 | 2,778,280 | 11 |
| Additional friction settings | 144 | 1,440,000 | 0 |

All 70 early stops occurred when palm clearance became nonpositive. Other short runs finished at their planned horizons. Each episode used a new Ground, the stand pose and a fresh policy instance. Search scores used continuous measurements of progress, lateral motion, contact and posture. Acceptance flags did not drive mutation. Random searches used NumPy default_rng. The policy could not read friction, seeds or results from previous episodes.

## Decisions by round

### A · Static support and alternating finger groups

Initial loads were about 3.83, 0.89, 1.09, 2.47 and 3.94 N from thumb to little finger. The stance contact Jacobians showed opposing horizontal motion from the second thumb axis and flexion of the other fingers. This suggested sinusoidal swing with a phase shift for lift. The static baseline held position. A1–A4 added a 0.06 rad bias and all four combinations fell backward. A2 initially advanced but ended 8.79 cm behind its start at palm contact. The next round reduced the offset and gave the little finger an independent phase. See `initial.py`, `design.py` and `pattern.py`.

### B · Random open-loop search

`search.py` sampled 480 ten-parameter candidates with seed 127 for two seconds each. `trials.py` retained the top six by progress minus lateral drift and rotation penalties. B0 advanced 9.84 cm with 0.55 cm lateral deviation in screening, then drifted 22.39 cm over ten seconds. B3 missed the standard lateral threshold at 5.20 cm and passed only at μ = 0.9. The logged yaw and turn statistics use twice the local z component of relative rotation. They are unsuitable as world heading angles. The original ranking remains reproducible. Subsequent steering uses the world z component.

### C · Heading and position feedback

`feedback.py` and `select.py` tested 40 gain sets each on B0, B3, B4 and B1 with seed 621 and a six-second horizon. The controller smooths the world z component of rotation relative to the initial quaternion. It combines this with base Y displacement to adjust thumb and little finger amplitude and lateral swing of the front fingers. C0 reduced standard lateral drift to 0.77 cm. All 30 comparisons passed numerically. C4 drifted about 4.8 cm at μ = 0.8, leaving little margin. C0 showed conspicuous little finger slip at support transitions and a force-weighted contact speed of 2.05 cm/s. Round D added a slip penalty.

### D · Elite retention and mutation

`evolve.py` used seed 421, six generations of 54 four-second candidates and nine survivors. The score considered finger unloading, slip and loss of support. D1 advanced 97.65 cm but force-weighted slip rose to 3.35 cm/s. D3 drifted 5.33 cm at μ = 1.2, motivating testing at both friction endpoints.

### E · Two friction settings

`robust.py` used seed 783 and five generations of 32 candidates. Each candidate ran for five seconds at μ = 0.8 and 1.2, keeping the worse score. The objective rewarded the fraction of samples with at least one finger carrying more than 1 N at a tangential speed below 1 cm/s. E0 drifted as far as 9.41 cm over full episodes, showing the risk of short screening. E2 passed all five conditions with a median of 101.82 cm. The next round gave each finger independent touchdown timing adjustments.

### F · Per-finger second harmonics

`fine.py` used seed 1984 and seven generations of 38 candidates. Each ran for 4.5 seconds at μ = 0.85 and 1.15. Five joints each gained a pair of second-harmonic sine and cosine coefficients. All eight finalists passed all five numerical comparisons. F6 showed stable contact but covered less distance. F7 led the standard scene while F3 had the higher five-setting median. F3 contact speed rose to 5.49 cm/s, so reducing slip remained an open issue. Further review examined forward motion while unloaded, support transitions and the video.

### Additional friction settings

`grid.py` added 36 settings each for E2, F3, F6 and F7. Including the original five gives 41 points spaced 0.01 apart. All four completed every episode and passed numerically. Their respective median distances were 1.0164, 1.2275, 1.0591 and 1.2231 m. The median tiebreaker selected F3 by about 4.4 mm over F7. F7 had lower peak lateral deviation. These small differences do not establish a blind ranking. At μ = 0.81, F3 had one sample with total finger force below 0.1 N. The standard run advanced every second. Video frames and contact records support periodic stepping, pending normal-speed confirmation.

## Matched five-setting comparison

The five settings are the standard scene plus μ = 0.8, 0.9, 1.1 and 1.2. Distance and deviation below refer to the standard scene. Rows marked palm show the actual values at early termination.

In [log.jsonl](experiments/runs/log.jsonl), single-letter IDs denote screening runs, `v` holds candidate parameters and row order preserves generations. Each named version has a Python snapshot and JSON metadata. Trajectory suffixes equal friction times 100. See [restoration instructions](REPORT.md) for omitted trajectories. Additional grid IDs start with `grid_`. Short trials always have `ok=false` and are excluded from full comparisons. The initial `best` flag records metadata at creation time. The [frozen directory](freeze/nominal/) identifies the final selection.

| Version | X (cm) | Peak lateral deviation (cm) | Numerical passes | Standard outcome |
|---|---:|---:|---:|---|
| A0 | 0.00 | 0.00 | 0/5 | Complete |
| A1 | -11.94 | 1.64 | 0/5 | palm |
| A2 | -8.79 | 1.83 | 0/5 | palm |
| A3 | -9.52 | 3.38 | 0/5 | palm |
| A4 | -13.84 | 2.64 | 0/5 | palm |
| B0 | 48.21 | 22.39 | 0/5 | Complete |
| B1 | 42.73 | 16.44 | 0/5 | Complete |
| B2 | 19.53 | 32.61 | 0/5 | Complete |
| B3 | 38.99 | 5.20 | 1/5 | Complete |
| B4 | 37.43 | 7.79 | 1/5 | Complete |
| B5 | 39.31 | 20.57 | 0/5 | Complete |
| C0 | 53.29 | 0.77 | 5/5 | Complete |
| C1 | 52.83 | 1.05 | 5/5 | Complete |
| C2 | 53.52 | 2.04 | 5/5 | Complete |
| C3 | 53.77 | 2.00 | 5/5 | Complete |
| C4 | 52.77 | 1.97 | 5/5 | Complete |
| C5 | 51.36 | 0.51 | 5/5 | Complete |
| D0 | 84.75 | 2.67 | 5/5 | Complete |
| D1 | 97.65 | 2.53 | 5/5 | Complete |
| D2 | 82.74 | 0.97 | 5/5 | Complete |
| D3 | 98.40 | 4.22 | 4/5 | Complete |
| D4 | 87.55 | 3.14 | 5/5 | Complete |
| E0 | 99.17 | 0.94 | 4/5 | Complete |
| E1 | 98.54 | 0.84 | 5/5 | Complete |
| E2 | 102.39 | 2.03 | 5/5 | Complete |
| E3 | 93.51 | 1.36 | 5/5 | Complete |
| E4 | 93.30 | 0.58 | 5/5 | Complete |
| E5 | 93.80 | 1.74 | 5/5 | Complete |
| E6 | 87.80 | 0.49 | 5/5 | Complete |
| F0 | 105.91 | 1.61 | 5/5 | Complete |
| F1 | 109.26 | 1.04 | 5/5 | Complete |
| F2 | 117.76 | 1.62 | 5/5 | Complete |
| F3 | 122.75 | 2.39 | 5/5 | Complete |
| F4 | 121.72 | 1.51 | 5/5 | Complete |
| F5 | 92.65 | 1.01 | 5/5 | Complete |
| F6 | 105.65 | 1.59 | 5/5 | Complete |
| F7 | 123.08 | 1.37 | 5/5 | Complete |
