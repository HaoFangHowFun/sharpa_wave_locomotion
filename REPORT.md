# Sharpa Wave 01 walking results

The frozen [F3 policy](freeze/nominal/policy.py) traveled **1.22748 m in 10 seconds** in the standard scene. It passed all numerical checks across the development grid. **Walking confirmation is pending.** The independent evaluation has not been run.

[Uncut replay](experiments/runs/F3_100.mp4) · [Full trajectory](experiments/runs/F3_100.npz) · [Research log](research_log.md) · [SHA-256](freeze/SHA256SUMS) · [Size](freeze/bytes.txt)

## Controller

The sole submission is a deterministic 2,345-byte Python file. It reads the initial servo targets, time, base position and quaternion. The front and rear fingers move out of phase at about 3.466 Hz. Individual second harmonics adjust touchdown timing on five fingers. Heading and lateral feedback change the thumb and little finger amplitudes and the lateral swing of the three front fingers. The controller clips each target to its original limits.

Search used random samples, ranking, elite retention and mutation with feedback from this simulation. The original scene, servos and physics clock were unchanged.

## Development results

| Condition | Numerical passes | Early stops | Confirmed walks | Pending review |
|---|---:|---:|---:|---:|
| Standard | 1/1 | 0 | 0 | 1 |
| Other fixed friction values | 40/40 | 0 | 0 | 40 |

The standard run averaged 0.12275 m/s along +X. It advanced 0.58451 m in the first half and 0.64297 m in the second. Peak lateral deviation was 0.02391 m and minimum palm clearance was 0.07435 m. No warnings, nonfinite values, timing errors or invalid controls occurred. Five repeat runs matched archived times, positions, velocities, controls, center of mass, clearance and finger forces sample for sample.

The grid covered μ = 0.80 through 1.20 in increments of 0.01, counting the standard scene once. F3 traveled 1.15102–1.24489 m with a median of 1.22748 m. Worst lateral deviation was 0.02632 m and minimum clearance was 0.07431 m. Four finalists tied on numerical passes. F3 had the highest median distance. The grid informed selection, so these results cannot estimate blind performance. The independent standard run and 20 blind trials are untested.

## Replay and limitations

- The [standard video](experiments/runs/F3_100.mp4) runs for 10 seconds at 25 fps without cuts. The camera follows the center of mass along X while the ground grid stays fixed. Green labels indicate normal forces above 0.05 N. The trajectory stores 1,001 samples. Video frames are 40 ms apart. Compare [C0](experiments/runs/C0_100.mp4) or the [A1 fall](experiments/runs/A1_100.npz).
- The video was decoded at real-time speed and all 250 frames inspected in sequence as stills. The palm stays raised, the fingers retract and reach forward repeatedly, and support alternates. The hand turns obliquely after starting. No rolling or single launch was apparent. The review interface only supported still images, so direct normal-speed viewing remains outstanding under [the task specification](TASK.md).
- [Contact diagnostics](experiments/runs/audit.txt) show 7.79–13.62 cm of progress in each one-second interval and at least 4.07 N of combined fingertip load in the standard run. At 948 of 1,001 samples, at least one finger carried over 1 N while moving tangentially below 1 cm/s. The thumb, index, middle, ring and little fingers had 41, 34, 34, 65 and 34 unloading intervals of at least 30 ms with over 5 mm of forward distal-link motion. Brief rebounds can split these intervals, so these counts do not measure steps directly.
- Touchdown slip remains visible. The force-weighted mean horizontal contact speed estimated from contact Jacobians and generalized velocities was 5.49 cm/s. About 74.6% of sampled normal load occurred at contacts moving below 1 cm/s. Sampling every 10 ms can miss brief loss of contact and cannot precisely attribute displacement to individual mechanisms. Longer runs, physical hardware and other engine versions are untested.

## Reproduction

Run from the repository root. Development used the existing `ada-grasp-ctrl` environment with Python 3.10.20 and MuJoCo 3.6.0. The original task specifies Python 3.12 and pins MuJoCo 3.4.0. NumPy 1.26.4 and Pillow 12.3.0 satisfy the original ranges. SciPy 1.15.3 was available. No installed packages were changed. Video rendering also uses system FFmpeg.

```bash
conda activate ada-grasp-ctrl
export MUJOCO_GL=egl OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python ground.py --check 1
sha256sum -c freeze/SHA256SUMS
python -m experiments.verify freeze/nominal/policy.py F3
python -m experiments.summary
python -m experiments.audit F3_100
ffplay -autoexit experiments/runs/F3_100.mp4
```

For a fresh environment see [setup](README.md). The repository includes all 37 policy snapshots, raw trial logs, all five F3 comparison trajectories and representative trajectories from earlier rounds. Restore missing trajectories from the snapshots without changing the search log. Omit the version arguments to restore all missing comparison trajectories.

```bash
python -m experiments.restore B3 F6
```

Rendering replaces the video of the same name. Full search reproduction requires a new output directory, about 0.5 GB and up to five workers. To resume individual rounds, point `WAVE_RUNS` at a separate directory with the previous rounds' outputs. The default directory contains the original archive.

```bash
LP_NUM_THREADS=2 nice -n 15 python -m experiments.replay F3_100
nice -n 12 python -m experiments.reproduce /tmp/wave-new-run
```
