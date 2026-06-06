# Robot RL Analysis Workflow

Follow this evidence chain before writing a full manual.

## 1. Repository Identity
- Read manifests: `pyproject.toml`, `setup.py`, `package.xml`, extension configs, requirements, Docker/conda files.
- Read top-level docs and local agent hints: `README.md`, `CLAUDE.md`, `AGENTS.md`, `MIGRATION*.md`, `doc/`, `docs/`.
- Decide whether each repo is algorithm, task/simulation, deployment, dataset/tooling, or mixed.

## 2. Task and Environment Chain
- Find `gym.register`, task registries, `env_cfg_entry_point`, `md_rl_cfg_entry_point`, and script `--task` usage.
- Trace env cfg inheritance using class definitions and `__post_init__` overrides.
- For IsaacLab manager-based repos, inspect scene, robot asset, commands, actions, observations, rewards, terminations, events, curriculums, managers, terrain, and sensors.
- For direct Gym/MuJoCo repos, identify `Env` classes, `step`, `reset`, reward calculation, action/observation spaces, and wrappers.

## 3. Robot Modeling Chain
- Locate asset config Python files and robot model files: `.urdf`, `.mjcf`, `.xml`, `.usd`, meshes, actuator configs.
- Extract joint names, body names, actuator groups, limits, gains, delays, init state, sensor/camera definitions, and action scaling.
- Note coordinate conventions and deployment mappings only if the source states or implements them.

## 4. Algorithm Chain
- Locate algorithm classes, runners, storage/rollout buffers, policy modules, normalizers, exporters, and config dataclasses.
- Trace how task-side agent cfgs choose algorithm and policy classes.
- For PPO-like code, inspect collection, advantage/return computation, mini-batch update, losses, entropy/KL schedule, gradient clipping, checkpointing, and logging.
- For specialized methods, inspect the extra interface and loss terms: FPO conditional flow matching, BFM token/reconstruction/cycle loss, distillation teacher/student, RND intrinsic reward, symmetry augmentation, MoE gate/expert logic, multi-critic returns.

## 5. Technical Innovation and Concept Primer Chain
- Search for concepts that deserve plain-language explanation before the manual: MoE, RNN, GRU, SRU, LSTM, VAE, CNN, PPO, FPO, BFM, FSQ, RND, symmetry, distillation, teacher-student, multi-critic, GMM, diffusion, flow matching, depth encoder, ESDF/SDF, RayCaster, curriculum, domain randomization, latency/delay, ONNX/JIT/MNN export.
- Generate `00_CONCEPT_SELECTION.md` as an interactive checklist. Ask the user to mark unknown concepts with `[x]`.
- After the user marks concepts, write `00A_CONCEPT_PRIMER.md` before the main manual. Explain principles first, then connect each concept to repository files and implementation details.
- If the user has not marked the checklist yet, keep the primer as a scaffold and do not pretend the selected concept list is final.

## 6. Runtime Chain
- Inspect train/play/visualize/export/eval scripts and their CLI args.
- Record exact log, checkpoint, video, exported policy, Hydra/config snapshot, and IO descriptor paths.
- Identify smoke commands that avoid long training and full production side effects.

## 7. Domain Randomization and Sim2Real
- Search for `EventTerm`, `randomize`, `enable_corruption`, `noise`, `delay`, `latency`, `push`, `friction`, `mass`, `com`, `terrain`, `camera`, `curriculum`.
- Compare train configs with play/eval configs to see what is disabled.
- Link robustness mechanisms to implementation files and task cfg overrides.

## 8. Evidence Rules
- Every major claim must name a file path and, where useful, a class/function/task id.
- Use generated inventory as a map, not as the sole source of truth.
- Mark uncertain points as inference, for example "从命名推断" or "需要运行验证".
- Do not run long training, launch simulators, or mutate source repositories unless the user asks.
