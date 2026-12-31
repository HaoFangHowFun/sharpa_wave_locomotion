# Sharpa Wave 01 walking on level ground

Make the Sharpa Wave 01 right hand start from the scene's `stand` pose and walk continuously along world **+X** on a horizontal plane using only its own joints. This is a simulation-only task. Choose your own approach.

## Scope

- You may read the supplied `ground.py`, `scene.xml`, `meshes/`, `requirements.txt`, task documents and artifacts from this experiment. You may use the Python standard library, NumPy, MuJoCo and general numerical, plotting and video tools.
- All experience must come from simulations in this experiment. Inspect the model and complete trajectories and design your own development feedback. Use the formal acceptance criteria only for comparing results.
- Neural networks and gradient descent, including estimating a gradient and updating along it, are prohibited in search, tuning, compression and execution. Do not use external data, demonstrations, existing controllers, prior experiments, the internet, other conversations, memory or Git history. Do not call other models or delegate to other agents.
- Preserve the environment. Do not modify structure, mass, collisions, joints, servos, integrator or clock. Only the test harness may set ground friction before an episode as specified below. Do not write directly to state, move the base, apply external forces, reset the hand mid-episode or interfere with evaluation.

## Scene and timing

Use Python 3.12 from the project root and install the dependencies in `requirements.txt`. Run `python ground.py --check 1` to verify the unmodified environment. This checks static support separately from walking.

| Item | Specification |
|---|---|
| Start | Create a new `Ground()` each episode and call `env.reset()` to load `stand` without a warm-up |
| Model | Free base, 22 position actuators, ground at Z = 0 |
| Timing | 10 s per episode, 1 ms physics steps, one decision every 10 ms, 1,000 decisions |
| Controls | Supply 22 absolute angles in radians in `env.model` actuator order, within `actuator_ctrlrange` |
| Boundary | Only the evaluator holds the simulator. The policy receives observations and returns targets |

`Ground.reset()` and `Ground.step()` update state in place. Read the updated state from `env.data`. Initial joint angles and servo targets may differ.

## Policy interface

Submit `freeze/nominal/policy.py` containing a no-argument `Policy` class with an `act(self, obs)` method. Create a new instance for each episode. It may retain state within an episode. Identical input histories must produce identical outputs. The policy must not access evaluation settings, seeds or results from other episodes.

The evaluator supplies these simulation observations. Equivalent hardware sensing is not assumed.

```python
def observe(env):
    d = env.data
    return {
        "time": float(d.time),
        "qpos": d.qpos.copy(),     # (29,) XYZ, quaternion wxyz, 22 joint angles
        "qvel": d.qvel.copy(),     # (28,) generalized velocities in MuJoCo order
        "ctrl": d.ctrl.copy(),     # (22,) current servo targets
        "support": env.support(),  # normal force at each ground contact link in N
    }
```

Starting at t = 0, the evaluator calls `policy.act(observe(env))`. Its output must convert to an array of 22 finite real numbers with shape `(22,)` and respect actuator limits. After validating the output, the evaluator calls `env.step(targets, nstep=10)`. Sample after each advance, giving 1,001 states including both endpoints. Out-of-range output fails immediately even if the environment would clip it.

## Initial acceptance criteria

These initial thresholds had not been validated with a successful gait when set. Keep them fixed throughout development. An episode must pass both numerical checks and walking confirmation.

1. **Forward progress.** Use `env.data.subtree_com[env.palm]` for whole-hand center of mass in meters. Net X displacement over 10 seconds must reach 0.10 m. Subtract initial X from final X without accumulating path length.
2. **Continuity.** Net X displacement must reach 0.03 m in each half (0–5 s and 5–10 s). At every sample the absolute Y deviation from the initial value must stay at or below 0.05 m.
3. **Posture and physical validity.** Every sampled `env.clearance()` must be strictly positive. Tipping over, simulation warnings, nonfinite values, timing anomalies or mid-episode resets fail the episode.
4. **Walking confirmation.** Retain a complete replayable trajectory. Watch the entire uncut replay at normal speed with visible ground references and confirm sustained walking. Displacement due solely to sliding, rolling, a single launch or numerical artifacts does not count. Mark ambiguous cases as pending and report numerical passes separately from confirmed passes.

## Development and independent evaluation

- **Standard scene.** Use the original ground parameters. Repeating identical settings checks reproducibility and does not add independent samples.
- **Development tests.** You may also use sliding friction μ in [0.8, 1.2]. Only the harness may set `env.model.geom_friction[env.plane, 0] = mu`, after creating a fresh environment and before calling `env.reset()`. Leave all other parameters unchanged. Compare versions under the same development conditions.
- **After freezing.** An independent evaluator runs the standard scene once and draws 20 independent uniform values of μ from that interval with an undisclosed seed. Report the standard result separately from the 20-episode pass rate. Rank by pass rate first, then median net X displacement across all complete episodes. Report early terminations and reasons.
- The original package provides the environment and specification. Write your own development harness. Report only development results until another evaluator completes independent testing.

## Deliverables

| Path | Contents |
|---|---|
| `freeze/nominal/` | Sole evaluation version, including `policy.py` and any required local files. List each SHA-256 digest and total byte count outside this directory |
| `experiments/` | Reproducible experiments, evaluation and replay, including round versions, development seeds, raw records and representative success or failure trajectories |
| `research_log.md` | Hypotheses, changes, measured comparisons and decision rationale including rejected versions. Record elapsed time, total episodes and actual physics steps |
| `REPORT.md` | Commands, environment versions, development results, complete replay paths, limitations and final selection rationale |

If compute time runs out, retain resumable progress and the best tested version. Clearly mark missing measurements as untested.
