# Sharpa Wave 01 右手 · MuJoCo 地面环境

![MuJoCo 实际渲染](preview.png)

五个指端支撑，掌心朝下。只有手和水平地面。无手臂、基座驱动、外力、重力补偿、步态或学习算法。地面为 z=0，手指大致朝世界 +X。右手的自由基座可自然平移、旋转和倾倒。

## 运行

在项目根目录，用有图形桌面的 Python 3.12 环境运行。所有 STL 都已打包，无需下载其他模型、ROS 或 CUDA。

```bash
python -m pip install -r requirements.txt
python ground.py
```

macOS 用 `mjpython ground.py` 启动图形窗口。鼠标左键拖动旋转视角，滚轮缩放，空格暂停或继续，R 恢复五指站姿。

**请通过 ground.py 启动。** 普通 XML 加载器可能默认把手指和控制目标归零。此处的初始状态是名为 `stand` 的 MuJoCo 关键帧，包含受重力时的关节角度和对应的 22 个位置伺服目标。直接用 MuJoCo 时也需要加载此帧。

```python
import mujoco as mj
m = mj.MjModel.from_xml_path("scene.xml")
d = mj.MjData(m)
mj.mj_resetDataKeyframe(m, d, m.key("stand").id)
mj.mj_forward(m, d)
```

## 无窗口验证

```bash
python ground.py --check 60
# 无显示器的 Linux，需支持 EGL
MUJOCO_GL=egl python ground.py --render preview.png
```

静置检查使用恒定关节目标，每 10 ms 检查五指末节是否各自承重、其他连杆是否触地，并记录手掌碰撞网格最低点和基座相对起点的三维位移。基于 MuJoCo 3.4.0 的一次 60 秒结果见 verification.txt。这只验证指定地面的静态支撑，不评估运动稳定性。

## Python 接口

```python
from ground import Ground
env = Ground()
targets = env.data.ctrl.copy()
env.step(targets)                 # 22 个绝对目标角，弧度，默认维持 10 ms
print(env.support())              # 各指末节地面法向力 N
print(env.clearance())            # 掌部最小离地高度 m
env.reset()                       # 恢复 stand，包括伺服目标
```

- `qpos[:7]` 是掌根世界坐标和四元数 wxyz，`qpos[7:]` 是 22 个关节，按拇指、食指、中指、无名指、小指排列（5、4、4、4、5）。控制量与关节同序，按模型限位截断。可用 `env.model.joint(i+1).name` 查询第 i 个控制量对应的关节。
- 用指端落点约束求解初姿，再根据重心和接触力矩估计伺服目标，进行动力学静置后保存关键帧。启动时无需重新求解。受力时目标角与实际角略有不同。
- 物理步长 1 ms，implicitfast 积分，重力 9.81 m/s²。地面摩擦参数为 1、0.003、0.0001，优先使用地面接触参数。这些是仿真假设，未做硬件标定。接触按指末节碰撞体统计，不代表五个触觉垫均受压。

## 来源与修改

- [参考仓库的 Sharpa 右手关节约定](https://github.com/HaoFangHowFun/ada-grasp-ctrl/blob/635096cac31c9c8642dd1f7f040744885c91ea54/src/ada_grasp_ctrl/experiments/sharpa_model.py)。这里没有采用该仓库的抓取任务、虚拟机械臂或统一增益。
- [Sharpa 官方右手模型](https://github.com/sharpa-robotics/sharpa-urdf-usd-xml/tree/8007f8aba499373bf6cae0e5c2d8fd10148cae36/wave_01/right_sharpa_wave)，Copyright 2025 Sharpa Group，Apache 2.0。scene.xml 由 right_sharpa_wave.xml 修改，保留官方惯量、手指关节、碰撞形状、排除规则和各关节伺服参数。添加自由基座、地面、求解设置、初始姿势、光照与材质。meshes 内 22 个原始网格未经修改。见 LICENSE.txt、NOTICE.txt、Apache-2.0.txt。
