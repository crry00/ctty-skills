#!/usr/bin/env python3
"""Create a multi-file manual skeleton for a robot RL project."""

from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path


CHAPTERS = [
    ("00_CONCEPT_SELECTION.md", "关键/前沿概念选择表"),
    ("00A_CONCEPT_PRIMER.md", "被选概念的通俗原理讲解"),
    ("00_README.md", "整本说明书入口和阅读路线"),
    ("01_project_map.md", "仓库关系、安装依赖、关键目录"),
    ("02_learning_path.md", "从初学到能改任务/训练/部署的学习顺序"),
    ("03_robot_modeling.md", "机器人资产、关节、执行器、传感器、动作空间"),
    ("04_task_system.md", "任务注册、env cfg 继承、任务谱系"),
    ("05_mdp_components.md", "commands、observations、actions、rewards、terminations、curriculums"),
    ("06_algorithm_architecture.md", "算法、runner、storage、policy module 数据流"),
    ("07_training_play_export_eval.md", "训练、resume、play、可视化、导出、评估、日志"),
    ("08_domain_randomization_and_sim2real.md", "域随机化、噪声、延迟、sim2real 注意点"),
    ("09_task_catalog.md", "任务目录和用途索引"),
    ("10_debugging_and_extension.md", "调试、扩展和 smoke test"),
    ("APPENDIX_evidence_index.md", "源码证据索引"),
    ("CLAUDE_HANDOFF_PROMPT.md", "给 Claude 的生成/扩写提示词"),
]


QUESTIONS = {
    "00_CONCEPT_SELECTION.md": [
        "这个项目里出现了哪些值得单独讲原理的关键技术？",
        "用户对哪些概念不熟，需要在说明书正文前先补课？",
        "每个概念对应哪些源码证据？",
    ],
    "00A_CONCEPT_PRIMER.md": [
        "用户勾选了哪些不懂或想深入的概念？",
        "这些概念用通俗语言如何解释？",
        "这些概念在本仓库中解决什么问题、落在哪些文件里？",
    ],
    "01_project_map.md": [
        "这些仓库分别承担算法、任务、仿真、部署、工具中的哪一类角色？",
        "安装顺序、Python 版本、IsaacLab/Isaac Sim/md_rl 版本约束是什么？",
        "哪些目录是核心源码，哪些是日志/输出/迁移资料？",
    ],
    "02_learning_path.md": [
        "完全初学者应该先读哪些文件，按什么顺序实验？",
        "想添加任务、reward、观测、算法时分别应该从哪里入手？",
        "哪些文件影响面很大，修改前必须先理解？",
    ],
    "03_robot_modeling.md": [
        "机器人资产和模型文件在哪里？",
        "关节、机体、执行器、传感器、相机、动作缩放如何定义？",
        "哪些坐标系、关节顺序、四元数格式或张量名称会影响部署？",
    ],
    "04_task_system.md": [
        "所有 task id 如何注册，分别绑定哪个 env cfg 和 agent cfg？",
        "env cfg 的继承树是什么？",
        "train/play/eval 变体分别关闭或覆盖了哪些配置？",
    ],
    "05_mdp_components.md": [
        "每个任务族的 command、observation、action、reward、termination、event、curriculum 是什么？",
        "policy obs 和 critic obs 如何区分？",
        "reward 设计意图和潜在 exploit 风险有哪些源码证据？",
    ],
    "06_algorithm_architecture.md": [
        "算法库提供了哪些算法和策略模块？",
        "runner、storage、policy、algorithm 的训练数据流是什么？",
        "任务侧 agent cfg 如何选择 algorithm/policy class？",
    ],
    "07_training_play_export_eval.md": [
        "如何从零训练、smoke train、resume、play、visualize？",
        "checkpoint、load_run、logger、video、headless、device 参数如何工作？",
        "如何导出 ONNX/JIT/MNN，日志和导出文件在哪里？",
    ],
    "08_domain_randomization_and_sim2real.md": [
        "有哪些质量、摩擦、COM、执行器、观测、相机、地形、扰动、延迟随机化？",
        "训练启用、play/eval 关闭的源码位置在哪里？",
        "哪些实现直接服务 sim2real 鲁棒性？",
    ],
    "09_task_catalog.md": [
        "所有任务的 task id、用途、env cfg、agent cfg、experiment_name 是什么？",
        "每个任务属于 locomotion、jump、recover、tracking、vision 还是其他族？",
        "每个任务的训练/play/评估入口是什么？",
    ],
    "10_debugging_and_extension.md": [
        "怎样添加 reward、observation、event、command、task、robot asset、algorithm cfg？",
        "有哪些不启动长训练的 smoke/static 检查？",
        "常见错误如何定位到文件？",
    ],
}


def now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def load_inventory_summary(out_dir: Path) -> dict[str, object] | None:
    inventory_path = out_dir / "_inventory" / "inventory.json"
    if not inventory_path.exists():
        return None
    try:
        return json.loads(inventory_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def repo_lines(inventory: dict[str, object] | None) -> list[str]:
    if not inventory:
        return ["- TODO(需要运行 inventory)：补充仓库列表和角色。"]
    repos = inventory.get("repos", [])
    lines: list[str] = []
    if isinstance(repos, list):
        for repo in repos:
            if isinstance(repo, dict):
                lines.append(
                    f"- `{repo.get('name')}`: `{repo.get('root')}` "
                    f"(tasks={len(repo.get('gym_registers', []))}, "
                    f"env_cfgs={len(repo.get('env_cfg_classes', []))}, "
                    f"scripts={len(repo.get('scripts', []))}, "
                    f"concepts={len(repo.get('concept_hits', []))})"
                )
    return lines or ["- TODO(需要源码补充)：inventory 未包含仓库。"]


def concept_summaries(inventory: dict[str, object] | None) -> list[dict[str, object]]:
    concepts: dict[str, dict[str, object]] = {}
    if not inventory:
        return []
    repos = inventory.get("repos", [])
    if not isinstance(repos, list):
        return []
    for repo in repos:
        if not isinstance(repo, dict):
            continue
        repo_name = str(repo.get("name", "repo"))
        for hit in repo.get("concept_hits", []):
            if not isinstance(hit, dict):
                continue
            concept_id = str(hit.get("id", hit.get("name", "unknown")))
            item = concepts.setdefault(
                concept_id,
                {
                    "name": hit.get("name", concept_id),
                    "category": hit.get("category", ""),
                    "why": hit.get("why", ""),
                    "evidence": [],
                    "repos": set(),
                },
            )
            item["repos"].add(repo_name)
            evidence = item["evidence"]
            if isinstance(evidence, list) and len(evidence) < 4:
                evidence.append(f"{repo_name}:{hit.get('file')}:{hit.get('line')}")
    out = list(concepts.values())
    out.sort(key=lambda item: (str(item.get("category", "")), str(item.get("name", ""))))
    return out


def concept_selection_table(inventory: dict[str, object] | None) -> str:
    concepts = concept_summaries(inventory)
    if not concepts:
        return (
            "| 选择 | 概念 | 类型 | 为什么值得讲 | 源码证据 | 想学到什么 |\n"
            "| --- | --- | --- | --- | --- | --- |\n"
            "| [ ] | TODO(需要运行 inventory) | TODO | TODO | TODO | TODO |\n"
        )
    lines = [
        "| 选择 | 概念 | 类型 | 为什么值得讲 | 源码证据 | 想学到什么 |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for concept in concepts:
        evidence = "<br>".join(f"`{item}`" for item in concept.get("evidence", []))
        lines.append(
            "| [ ] | "
            f"`{concept.get('name')}` | "
            f"{concept.get('category')} | "
            f"{concept.get('why')} | "
            f"{evidence} | "
            "用直觉图景理解原理，再知道本项目哪里用到了它。 |"
        )
    return "\n".join(lines) + "\n"


def concept_primer_stub(inventory: dict[str, object] | None) -> str:
    concepts = concept_summaries(inventory)
    if not concepts:
        return "- TODO(等待用户在 `00_CONCEPT_SELECTION.md` 中用 `[x]` 标记概念。)"
    lines = []
    for concept in concepts[:24]:
        evidence = ", ".join(f"`{item}`" for item in concept.get("evidence", [])[:3])
        lines.append(
            f"## {concept.get('name')}\n\n"
            f"> 状态：等待用户在 `00_CONCEPT_SELECTION.md` 勾选后再扩写。\n\n"
            f"- 类型：{concept.get('category')}\n"
            f"- 为什么值得讲：{concept.get('why')}\n"
            f"- 源码线索：{evidence or 'TODO(需要源码补充)'}\n"
            "- 待写原理：TODO(用生活化类比和机器人 RL 语境解释它是什么、解决什么问题、如何在本项目落地。)\n"
        )
    return "\n".join(lines)


def write_file(path: Path, content: str, force: bool) -> bool:
    if path.exists() and not force:
        return False
    path.write_text(content.rstrip() + "\n", encoding="utf-8")
    return True


def chapter_content(filename: str, title: str, project: str, out_dir: Path, inventory: dict[str, object] | None) -> str:
    if filename == "00_CONCEPT_SELECTION.md":
        return f"""# 关键/前沿概念选择表

生成时间：`{now()}`

这份表用于让用户先选择“不懂、想补课、想深入”的技术点。请在第一列把 `[ ]` 改成 `[x]`，然后让 agent 或 Claude 根据勾选项扩写 [`00A_CONCEPT_PRIMER.md`](./00A_CONCEPT_PRIMER.md)。

## 如何使用

1. 先浏览下表。
2. 对不熟悉或想重点理解的概念，把第一列改成 `[x]`。
3. 让 agent/Claude 只针对勾选项写通俗原理讲解，并连接到本项目源码。

## 概念清单

{concept_selection_table(inventory)}
"""
    if filename == "00A_CONCEPT_PRIMER.md":
        return f"""# 被选概念的通俗原理讲解

> 状态：等待用户在 [`00_CONCEPT_SELECTION.md`](./00_CONCEPT_SELECTION.md) 中标记 `[x]` 后扩写。本章应放在正式项目说明书之前阅读。

## 写作要求

- 只扩写用户勾选的概念。
- 每个概念先用通俗语言解释，再说它解决机器人 RL 中什么问题。
- 最后连接到本项目源码：文件路径、类名、函数名、配置项、训练或部署入口。
- 不要只给公式；先讲直觉，再讲代码。

## 待扩写概念草稿

{concept_primer_stub(inventory)}
"""
    if filename == "00_README.md":
        links = "\n".join(f"- [{name}](./{name})：{chapter_title}" for name, chapter_title in CHAPTERS if name != filename)
        repos = "\n".join(repo_lines(inventory))
        return f"""# {project} 机器人强化学习项目说明书

生成时间：`{now()}`

## 覆盖仓库

{repos}

## 阅读路线

- 先导概念主线：`00_CONCEPT_SELECTION.md` -> 勾选 `[x]` -> `00A_CONCEPT_PRIMER.md`。
- 初学主线：`01_project_map.md` -> `02_learning_path.md` -> `07_training_play_export_eval.md`。
- 任务实现主线：`04_task_system.md` -> `05_mdp_components.md` -> `09_task_catalog.md`。
- 算法源码主线：`06_algorithm_architecture.md` -> `07_training_play_export_eval.md`。
- sim2real/部署主线：`03_robot_modeling.md` -> `08_domain_randomization_and_sim2real.md` -> `10_debugging_and_extension.md`。

## 章节

{links}

## Inventory

- JSON: [`_inventory/inventory.json`](./_inventory/inventory.json)
- Summary: [`_inventory/inventory_summary.md`](./_inventory/inventory_summary.md)
- Evidence: [`_inventory/evidence_index.md`](./_inventory/evidence_index.md)
"""
    if filename == "APPENDIX_evidence_index.md":
        return f"""# 源码证据索引

本章用于汇总写作时引用的源码证据。优先从 [`_inventory/evidence_index.md`](./_inventory/evidence_index.md) 和实际源码补充。

## 仓库

{chr(10).join(repo_lines(inventory))}

## 高价值证据

- TODO(需要源码补充)：列出 task 注册、env cfg、agent cfg、算法类、runner、train/play/export/eval 脚本。
"""
    if filename == "CLAUDE_HANDOFF_PROMPT.md":
        repos = "\n".join(repo_lines(inventory))
        chapters = "\n".join(f"- `{name}`: {chapter_title}" for name, chapter_title in CHAPTERS if name != filename)
        return f"""# Claude Handoff Prompt

请基于下面的仓库和 inventory，把这个机器人强化学习项目扩写成多文件中文说明书。要求所有重要结论引用源码路径、类名、函数名、task id 或脚本入口；不要凭经验编造源码里不存在的行为。

## Project

`{project}`

## Manual Directory

`{out_dir.as_posix()}`

## Repositories

{repos}

## Inventory

- `{(out_dir / "_inventory" / "inventory.json").as_posix()}`
- `{(out_dir / "_inventory" / "inventory_summary.md").as_posix()}`
- `{(out_dir / "_inventory" / "evidence_index.md").as_posix()}`

## Required Chapters

{chapters}

## Concept Primer Workflow

先打开 `00_CONCEPT_SELECTION.md`，只扩写用户用 `[x]` 标记的概念。把通俗原理讲解写入 `00A_CONCEPT_PRIMER.md`，再继续扩写其他章节。

## Writing Rules

- 默认中文写作，代码符号、路径、task id、CLI flags 保持原文。
- 先用直觉和类比讲清原理，再连接到源码；不要一上来堆公式或类名。
- 每章先给学习者一个总览，再进入源码证据。
- 所有未确认内容标记为 `TODO(需要源码补充)` 或 `从命名推断`。
- 不要启动 Isaac Sim，不要跑长训练，不要修改源码仓库。
"""
    questions = "\n".join(f"- {question}" for question in QUESTIONS.get(filename, []))
    return f"""# {title}

> 状态：骨架已生成，正文需要按源码证据补充。

## 本章要回答的问题

{questions or "- TODO(需要源码补充)：补充本章问题。"}

## 关键结论

- TODO(需要源码补充)：用 3-8 条高层结论概括本章。

## 源码证据

- TODO(需要源码补充)：列出文件路径、类名、函数名、task id、脚本入口。

## 详细说明

TODO(需要源码补充)：按学习顺序展开，不要只复述 README。
"""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", required=True, help="Project/manual name.")
    parser.add_argument("--out", required=True, help="Output directory.")
    parser.add_argument("--lang", default="zh-CN", help="Manual language. Default: zh-CN.")
    parser.add_argument("--force", action="store_true", help="Overwrite existing files.")
    args = parser.parse_args()

    if args.lang != "zh-CN":
        print(f"[WARN] This skeleton is optimized for zh-CN, got {args.lang!r}; keeping Chinese templates.")

    out_dir = Path(args.out).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    inventory = load_inventory_summary(out_dir)

    written = 0
    skipped = 0
    for filename, title in CHAPTERS:
        target = out_dir / filename
        if write_file(target, chapter_content(filename, title, args.project, out_dir, inventory), args.force):
            written += 1
        else:
            skipped += 1
    print(f"Manual skeleton: {out_dir}")
    print(f"written={written}, skipped_existing={skipped}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
