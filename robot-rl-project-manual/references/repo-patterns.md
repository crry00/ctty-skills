# Robot RL Repository Patterns

Use only the sections that match the repository being analyzed.

## IsaacLab Task Repositories
- Typical evidence:
  - `source/**/tasks/__init__.py` with `gym.register`.
  - `*_env_cfg.py` classes using `@configclass`.
  - `mdp/` modules for observations, rewards, events, terminations, curriculums, commands, actions.
  - `assets/` with robot config Python files and URDF/MJCF/USD assets.
  - `scripts/**/train.py`, `play.py`, `visualize.py`, `onnx_export.py`, `evaluation/*.py`.
- Key questions:
  - Which task ids exist and which env/agent cfgs do they bind?
  - Which base env cfg affects many downstream tasks?
  - What do `*_PLAY` or `*_EVAL` variants disable?
  - Where are domain randomization and terrain curriculum defined?

## md_rl or RSL-RL Style Algorithm Libraries
- Typical evidence:
  - `algorithms/ppo.py`, `fpo.py`, `distillation.py`, multi-critic variants.
  - `runners/on_policy_runner.py`.
  - `storage/rollout_storage.py`.
  - `modules/actor_critic*.py`, recurrent policies, MoE, diffusion, BFM, student/teacher, depth policies.
  - `isaaclab_rl/*_cfg.py`, wrappers, exporters.
- Key questions:
  - What policy interface does each algorithm require?
  - How are observations grouped into policy/critic/history/depth/gate groups?
  - How do configs select classes by `class_name`?
  - How are checkpoints and exported policies written?

## Legged-Gym Style Repositories
- Typical evidence:
  - `legged_gym/envs/*/*_config.py`.
  - `task_registry.register`.
  - `legged_robot.py` with reward, reset, observation, terrain, command, and curriculum code.
  - `scripts/train.py`, `play.py`.
- Key questions:
  - Which config class pair defines env and train cfg?
  - Which reward functions are selected by nonzero scales?
  - How do terrain and command curricula evolve?

## MuJoCo / MJX Repositories
- Typical evidence:
  - XML/MJCF files under `assets/`, `models/`, or `mjcf/`.
  - Env classes implementing `reset`, `step`, reward, termination, observation construction.
  - JAX/MJX vectorization wrappers or Gymnasium registrations.
- Key questions:
  - What is the action/control mode: torque, position, velocity, residual, high-level command?
  - Which physical parameters are randomized?
  - How does the XML joint/body order map to policy IO?

## ROS2 / Deployment Repositories
- Typical evidence:
  - `package.xml`, `launch/`, `config/`, controllers, hardware interface files.
  - ONNX/JIT/MNN/TensorRT loading code.
  - Policy normalization, observation construction, action scaling, joint mapping, quaternion conversion.
- Key questions:
  - Which exported model format is consumed?
  - How are simulator observations reproduced on hardware?
  - Which mappings or tensor names must match training?
  - What safety states, calibration, or manual modes gate policy execution?
