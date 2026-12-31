# Sharpa Wave 01 · Walking on five fingers in MuJoCo

A free-floating right hand walks along world +X using only its 22 finger servos. The frozen [F3 controller](freeze/nominal/policy.py) uses 26 parameters, periodic joint targets and heading feedback. It traveled **1.2275 m in 10 seconds** in the standard development scene.

[Watch the 10-second replay](experiments/runs/F3_100.mp4) · [Results and limitations](REPORT.md) · [Research log](research_log.md) · [Task specification](TASK.md)

![MuJoCo rendering of the initial five-finger stance](preview.png)

All 41 development friction settings passed the numerical checks. Normal-speed visual confirmation and independent evaluation remain pending.

## Run the controller

Run commands from the repository root. The experiment used Python 3.10.20, MuJoCo 3.6.0, NumPy 1.26.4 and Pillow 12.3.0. To reproduce it in a **fresh** virtual environment with that Python version, run

```bash
python -m pip install mujoco==3.6.0 numpy==1.26.4 Pillow==12.3.0
python ground.py --check 1
python -m experiments.verify freeze/nominal/policy.py F3
python -m experiments.summary
```

The verification command runs five episodes and checks the trajectories against the archive. See the [report](REPORT.md) for replay, search and restoration instructions.

## Explore the original scene

The original task specifies Python 3.12 and MuJoCo 3.4.0. To run that configuration, use a separate Python 3.12 environment with a graphical desktop.

```bash
python -m pip install -r requirements.txt
python ground.py
```

On macOS, use `mjpython ground.py`. Drag with the left mouse button to orbit, scroll to zoom, press Space to pause or resume, and press R to restore the stance. All STL meshes are included. The scene requires neither ROS nor CUDA.

The palm faces down, with the fingers pointing roughly along +X. The plane is at z = 0. The hand can translate, rotate and tip over. The scene has no arm, base actuator, external assistance, gravity compensation or built-in gait.

**Launch through `ground.py`** to load the `stand` keyframe. Generic XML viewers may start with zero joint positions and servo targets. To initialize with MuJoCo directly, use

```python
import mujoco as mj
m = mj.MjModel.from_xml_path("scene.xml")
d = mj.MjData(m)
mj.mj_resetDataKeyframe(m, d, m.key("stand").id)
mj.mj_forward(m, d)
```

## Headless checks

```bash
python ground.py --check 60
# Headless Linux with EGL
MUJOCO_GL=egl python ground.py --render preview.png
```

The static test holds constant targets and checks every 10 ms that each distal finger link bears load and no other link contacts the ground. It tracks minimum palm clearance and 3D base drift. [verification.txt](verification.txt) records a 60-second static test with MuJoCo 3.4.0. Walking stability is evaluated separately.

## Python interface

```python
from ground import Ground
env = Ground()
targets = env.data.ctrl.copy()
env.step(targets)       # 22 absolute angles in radians, held for 10 ms by default
print(env.support())    # Ground normal forces by link, N
print(env.clearance())  # Minimum palm height, m
env.reset()             # Restore stand, including servo targets
```

- `qpos[:7]` contains the world position and quaternion (wxyz) of the palm root. The 22 joints in `qpos[7:]` follow the thumb, index, middle, ring and little fingers (5, 4, 4, 4, 5). Controls use the same order. Query joint names with `env.model.joint(i+1).name`. The environment clips controls to model limits.
- The initial pose was solved using fingertip placement constraints. The servo targets were estimated from the center of mass and contact moments before settling the hand and saving the keyframe. Actual angles under load differ slightly from target angles.
- The scene uses a 1 ms timestep, implicitfast integration, gravity of 9.81 m/s² and ground friction parameters (1, 0.003, 0.0001). Ground contact settings take priority. These are simulation assumptions without hardware calibration. Distal link contact does not guarantee tactile pad loading.

## Sources and modifications

- [Right-hand joint conventions](https://github.com/HaoFangHowFun/ada-grasp-ctrl/blob/635096cac31c9c8642dd1f7f040744885c91ea54/src/ada_grasp_ctrl/experiments/sharpa_model.py). The scene omits that project's grasp task, virtual arm and uniform gains.
- [Official Sharpa right-hand model](https://github.com/sharpa-robotics/sharpa-urdf-usd-xml/tree/8007f8aba499373bf6cae0e5c2d8fd10148cae36/wave_01/right_sharpa_wave), copyright 2025 Sharpa Group, Apache 2.0. `scene.xml` adapts `right_sharpa_wave.xml` while retaining inertias, finger joints, collision shapes, exclusions and per-joint servo parameters. Additions include the free base, floor, solver settings, initial stance, lighting and materials. All 22 original meshes are unchanged. See [LICENSE.txt](LICENSE.txt), [NOTICE.txt](NOTICE.txt) and [Apache-2.0.txt](Apache-2.0.txt).
