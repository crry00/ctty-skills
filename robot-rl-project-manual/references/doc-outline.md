# Robot RL Manual Outline

Use this outline for the default multi-file Chinese manual. Keep filenames stable so later agents and Claude can continue work without re-planning.

## Files

### 00_CONCEPT_SELECTION.md
- Generate this before writing the main manual.
- List interesting, advanced, or likely unfamiliar concepts discovered from code and inventory.
- Use a table with a first column `选择` containing `[ ]` checkboxes that the user can mark as `[x]`.
- Include concept name, category, why it matters, source evidence, and a short "what you will learn" note.
- Include examples such as MoE, RNN, GRU, SRU, VAE, PPO, FPO, BFM, RND, symmetry augmentation, distillation, multi-critic, GMM, diffusion/flow matching, depth encoder, ESDF/SDF, curriculum, domain randomization, ONNX/JIT/MNN if present.

### 00A_CONCEPT_PRIMER.md
- Write this after the user marks `00_CONCEPT_SELECTION.md`.
- Place it before the main project manual so users can learn key principles before reading code details.
- For each selected concept, explain:
  - What it is in plain language.
  - What problem it solves in robot RL.
  - How it appears in this repository, with file/class/function evidence.
  - How it connects to training, task implementation, deployment, or sim2real.
  - What to inspect next in the main manual.

### 00_README.md
- State what repositories are covered and what each repository does.
- Give a recommended reading route for beginners, task implementers, algorithm readers, and deployment users.
- Point readers to `00_CONCEPT_SELECTION.md` and `00A_CONCEPT_PRIMER.md` before the normal reading routes.
- Link every chapter and explain what question it answers.
- Include the inventory location and generation date.

### 01_project_map.md
- Map repository roles: algorithm library, IsaacLab task library, deployment library, tools, docs, logs.
- List manifests: `pyproject.toml`, `setup.py`, `package.xml`, extension config, requirements, Ray config, Docker or conda files.
- Explain installation order and Python/runtime assumptions discovered from manifests and scripts.
- Show the top-level directory map with one-line purpose per important folder.

### 02_learning_path.md
- Give a staged learning path from repository orientation to running train/play to modifying a task.
- Identify "read these files first" and "do not edit until understood" files.
- Include concrete exercises: inspect one task, trace one reward, run one smoke command, trace one algorithm update.

### 03_robot_modeling.md
- Locate robot assets: URDF, MJCF, USD, meshes, asset config Python files.
- Explain joints, body names, actuator groups, limits, gains, delays, sensors, cameras, and action scaling.
- Explain coordinate conventions and deployment-sensitive mappings if present.
- Include evidence for each claim from asset config files or robot model files.

### 04_task_system.md
- List Gym/IsaacLab task ids with entry points, env cfgs, and agent cfgs.
- Explain env cfg inheritance and which base config changes propagate broadly.
- Describe train/play/eval variants and what they disable or override.
- Include a task family tree for locomotion, jump, recover, tracking, vision, or project-specific families.

### 05_mdp_components.md
- Explain commands, observations, actions, rewards, terminations, events, curriculums, and managers.
- For each major task family, show the MDP terms it uses and the file where each term is defined.
- Separate policy observations from critic observations when the code does.
- Explain reward intent, likely exploit risks, and termination/reset behavior only when supported by code.

### 06_algorithm_architecture.md
- Explain algorithms, policy modules, storage, runners, normalization, RND, symmetry, distillation, BFM, FPO, MoE, multi-critic, recurrent modules, or whichever features exist.
- Trace the training loop: env step -> storage -> returns/advantages -> update -> logging/checkpoint.
- Connect task-side agent cfgs to algorithm-side classes.
- Include class names and file paths for every algorithm and policy module discussed.

### 07_training_play_export_eval.md
- Provide smoke commands and full training templates using discovered scripts.
- Explain resume, checkpoint resolution, `load_run`, `checkpoint`, logger, video, device, and headless flags.
- Explain play/visualize/export/evaluation scripts and their output directories.
- Describe log layout, config snapshots, videos, exported policy files, and policy IO descriptors.

### 08_domain_randomization_and_sim2real.md
- List randomization and robustness mechanisms: mass/COM/friction/material, actuator gains/delay/friction, pushes, terrain curriculum, camera randomization, depth noise, observation corruption, command noise, latency, disturbances.
- Explain where train configs enable them and play/eval configs disable them.
- Call out sim2real-sensitive conventions: joint order, quaternion order, actuator model mismatch, exported tensor names, normalization.

### 09_task_catalog.md
- Create a table of all discovered tasks.
- Columns: task id, train/play/eval, env cfg, agent cfg, experiment name, script family, purpose, major observations/actions/rewards/randomizations.
- Keep rows concise and link to chapter sections for details.

### 10_debugging_and_extension.md
- Explain how to add a reward, observation, command, event, task, robot asset, algorithm cfg, or export path.
- Include smoke tests and static checks that do not require a full training run.
- List common failure modes from source comments, docs, scripts, and import/version checks.

### APPENDIX_evidence_index.md
- Include all high-value file paths used as evidence.
- Group by repository and subsystem.
- Include class/function names, task ids, script entrypoints, and generated inventory paths.

### CLAUDE_HANDOFF_PROMPT.md
- Give Claude enough context to expand chapters without re-discovering the project.
- Include the exact repositories, manual directory, inventory files, chapter list, writing rules, and evidence requirements.
- Tell Claude to cite source file paths and avoid inventing behavior not present in code.

## Writing Rules

- Write in Chinese by default.
- Keep code names, CLI flags, task ids, class names, tensor names, and paths in backticks.
- Use tables for catalogs and command matrices.
- Use a concept-selection table before the main manual for advanced or unfamiliar techniques.
- Explain selected concepts in a friendly, first-principles style before jumping into file-level code analysis.
- Do not summarize a complex subsystem from README alone; inspect implementation files.
- If a chapter is only scaffolded, mark unknown sections as `TODO(需要源码补充)` rather than guessing.
