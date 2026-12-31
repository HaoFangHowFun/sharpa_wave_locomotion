"""Free Sharpa Wave on a plane. Only the 22 finger servos are actuated."""
import argparse
import math
from pathlib import Path
import threading
import time

import mujoco as mj
import numpy as np

SCENE = Path(__file__).resolve().with_name("scene.xml")
FINGERS = ("thumb", "index", "middle", "ring", "pinky")


class Ground:
    def __init__(self):
        self.model = m = mj.MjModel.from_xml_path(str(SCENE))
        self.data = mj.MjData(m)
        self.plane = m.geom("ground").id
        self.palm = m.body("right_hand_C_MC").id
        self.tip_ids = {m.body(f"right_{name}_DP").id: name for name in FINGERS}
        self.reset()

    def reset(self):
        m, d = self.model, self.data
        mj.mj_resetDataKeyframe(m, d, m.key("stand").id)
        mj.mj_forward(m, d)

    def step(self, targets=None, nstep=10):
        """Hold absolute joint targets (rad) for nstep physics ticks, 10 ms by default."""
        m, d = self.model, self.data
        if targets is not None:
            targets = np.asarray(targets, dtype=float)
            if targets.shape != (m.nu,) or not np.isfinite(targets).all():
                raise ValueError("Expected 22 finite joint targets")
            d.ctrl[:] = np.clip(targets, *m.actuator_ctrlrange.T)
        mj.mj_step(m, d, nstep=nstep)
        mj.mj_forward(m, d)

    def support(self):
        """Ground normal forces in newtons, aggregated per contacting link."""
        m, d = self.model, self.data
        loads = dict.fromkeys(FINGERS, 0.0)
        wrench = np.empty(6)
        for i, contact in enumerate(d.contact):
            a, b = contact.geom
            if self.plane not in (a, b):
                continue
            link = m.geom_bodyid[b if a == self.plane else a]
            name = self.tip_ids.get(link, m.body(link).name)
            mj.mj_contactForce(m, d, i, wrench)
            loads[name] = loads.get(name, 0.0) + float(wrench[0])
        return loads

    def clearance(self):
        """Minimum height of the palm collision mesh above z=0, metres."""
        m, d = self.model, self.data
        g = m.geom("right_hand_C_MC").id
        mesh = m.geom_dataid[g]
        start = m.mesh_vertadr[mesh]
        vertices = m.mesh_vert[start:start + m.mesh_vertnum[mesh]]
        return (vertices @ d.geom_xmat[g].reshape(3, 3)[2]).min() + d.geom_xpos[g, 2]


def validate(env, seconds):
    m, d = env.model, env.data
    assert m.nu == 22 and m.nv == 28 and m.nq == 29
    assert m.jnt_type[0] == mj.mjtJoint.mjJNT_FREE and m.neq == 0
    assert np.array_equal(m.actuator_trnid[:, 0], np.arange(1, 23))
    origin = d.qpos[:3].copy()
    drift = 0.0
    height = math.inf
    min_load = math.inf
    ticks = round(seconds / m.opt.timestep)
    for i in range(0, ticks + 1, 10):
        if i:
            env.step()
        loads = env.support()
        if set(loads) != set(FINGERS) or min(loads.values()) <= 0:
            raise RuntimeError(f"Lost five-tip stance at {d.time:.3f}s: {loads}")
        min_load = min(min_load, *loads.values())
        drift = max(drift, np.linalg.norm(d.qpos[:3] - origin))
        height = min(height, env.clearance())
    assert not d.warning.number.any() and np.isfinite(d.qpos).all()
    assert drift < .001 and height > .04
    print(f"{d.time:.2f} s | {m.body_mass.sum():.4f} kg | 5 tips loaded (10 ms samples)")
    print(f"Peak base drift {drift*1000:.4f} mm | min palm clearance {height*1000:.2f} mm")
    print(f"Lowest tip load {min_load:.3f} N | final loads (N):",
          {k: round(v, 3) for k, v in loads.items()})
    env.reset()
    assert np.array_equal(d.qpos[:3], origin) and d.time == 0


def camera(m, cam):
    mj.mjv_defaultFreeCamera(m, cam)
    cam.distance = .413


def render(env, dest):
    from PIL import Image
    cam = mj.MjvCamera()
    camera(env.model, cam)
    with mj.Renderer(env.model, height=1000, width=1500) as renderer:
        renderer.update_scene(env.data, camera=cam)
        Image.fromarray(renderer.render()).save(dest)


def view(env):
    import mujoco.viewer
    reset = threading.Event()
    pause = threading.Event()

    def key(code):
        if code == ord("R"):
            reset.set()
        elif code == 32:
            pause.clear() if pause.is_set() else pause.set()

    m, d = env.model, env.data
    with mujoco.viewer.launch_passive(m, d, key_callback=key,
                                      show_left_ui=False, show_right_ui=False) as window:
        with window.lock():
            camera(m, window.cam)
        while window.is_running():
            begin = time.monotonic()
            with window.lock():
                if reset.is_set():
                    env.reset()
                    reset.clear()
                elif not pause.is_set():
                    env.step()
            window.sync()
            time.sleep(max(0, 10*m.opt.timestep - (time.monotonic() - begin)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", type=int, metavar="SECONDS", choices=range(1, 601))
    mode.add_argument("--render", type=Path, metavar="PNG")
    args = parser.parse_args()
    env = Ground()
    if args.check:
        validate(env, args.check)
    elif args.render:
        render(env, args.render)
    else:
        view(env)
