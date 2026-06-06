---
name: robot-rl-project-manual
description: Analyze robot reinforcement-learning, IsaacLab, Legged-Gym, MuJoCo, RSL-RL/md_rl, sim2real, or deployment repositories and turn them into evidence-backed multi-file Chinese manuals. Use when Codex is asked to explain, teach, map, document, or convert a robotics RL/deployment codebase into a detailed guide covering robot modeling, task implementation, algorithms, training, play, export, evaluation, domain randomization, technical innovations, concept primers, and extension paths.
---

# Robot RL Project Manual

## Goal

Convert one or more robot RL/deployment repositories into a source-grounded manual that another engineer can study like a book. Default to Chinese prose, keep code symbols and commands in their original language, and attach claims to files, classes, functions, configs, or command entrypoints.

## Workflow

1. Identify the repository role before writing:
   - Algorithm library: PPO/FPO/RSL-RL/md_rl runners, storage, modules, networks, config classes.
   - Task/simulation library: IsaacLab or Gym tasks, robot assets, env cfgs, MDP components, train/play/eval scripts.
   - Deployment/sim2real library: export, inference, bridge, ROS2/MuJoCo/controller scripts, policy IO descriptors.
   - Mixed workspace: analyze each repo separately, then explain how data and checkpoints flow between them.
2. Run `scripts/collect_robot_rl_inventory.py` on all relevant repos and store the result under the manual output directory, normally `_inventory/`.
3. Read `references/robot-rl-analysis-workflow.md` and follow its evidence checklist while inspecting source files.
4. Read `references/doc-outline.md` before creating or expanding the manual. Use its file list unless the user explicitly asks for a different structure.
5. Read `references/repo-patterns.md` only for the project styles that match the repositories.
6. Run `scripts/create_manual_skeleton.py` to create the manual directory. The skeleton must include a concept-selection document before the main manual.
7. Ask the user to mark concepts they do not understand or want expanded in `00_CONCEPT_SELECTION.md`, using `[x]` in the first column.
8. Before expanding the main chapters, write `00A_CONCEPT_PRIMER.md` for the selected concepts. Explain each concept in plain language first, then connect it to this repository's concrete files and implementation.
9. Fill each chapter from source evidence rather than from README summaries alone.

## Output Rules

- Default output directory: a sibling docs/manual folder outside the source repo, for example `project_manuals/<project-name>/`.
- Never mix generated manuals into algorithm/task source directories unless the user explicitly asks.
- Create a short source evidence index and keep chapter claims traceable to it.
- Create a front-matter concept primer flow for interesting or advanced techniques discovered in the codebase, such as MoE, RNN/GRU/SRU/LSTM, VAE, PPO/FPO/BFM/RND, symmetry augmentation, distillation, multi-critic, diffusion, depth encoders, ESDF/SDF, curriculum, and domain randomization.
- Prefer diagrams in Markdown text form first: inheritance trees, train/play pipelines, task tables, and data-flow lists.
- Separate "confirmed from code" from "inferred from naming or convention" when evidence is indirect.
- For large projects, first generate the skeleton, inventory, evidence index, and Claude handoff prompt, then expand chapters in batches.

## Script Usage

Inventory:

```bash
python3 scripts/collect_robot_rl_inventory.py /path/to/repo1 /path/to/repo2 --out /path/to/manual/_inventory
```

Skeleton:

```bash
python3 scripts/create_manual_skeleton.py --project my-project --out /path/to/manual --lang zh-CN
```

## Manual Quality Bar

The manual is not complete until it answers:

- What robot or embodiment is modeled, where assets live, and how joints, actuators, sensors, and actions are wired.
- How tasks are registered, which env cfg classes inherit from which bases, and what each task is for.
- How observations, commands, rewards, terminations, events, and curriculums form the MDP.
- Which RL algorithms and policy modules are used, how runner/storage/update loops connect, and which configs select them.
- Which technical innovations or non-obvious methods appear, why they matter, what problem they solve, and how this repo implements them.
- How to train, resume, play, visualize, export, evaluate, locate logs, and inspect checkpoints.
- Where domain randomization, terrain/camera/noise/delay/disturbance settings are defined and how play/eval disable them.
- How to add a new reward, observation, task, robot asset, or algorithm variant safely.
