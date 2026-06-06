#!/usr/bin/env python3
"""Collect a read-only inventory for robot RL/deployment repositories."""

from __future__ import annotations

import argparse
import ast
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


SKIP_DIR_NAMES = {
    ".git",
    ".hg",
    ".svn",
    "__pycache__",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    ".cache",
    ".venv",
    "venv",
    "build",
    "dist",
    "node_modules",
    "logs",
    "outputs",
    "wandb",
}

MANIFEST_NAMES = {
    "pyproject.toml",
    "setup.py",
    "setup.cfg",
    "package.xml",
    "requirements.txt",
    "environment.yml",
    "environment.yaml",
    "extension.toml",
    "Dockerfile",
}

DOC_NAME_RE = re.compile(r"(^readme|^claude|^agents|migration|guide|usage|manual|status|doc)", re.IGNORECASE)
SCRIPT_KIND_RE = re.compile(
    r"(train|play|visualize|eval|evaluation|export|onnx|jit|mnn|collect|test|analy[sz]e|monitor)",
    re.IGNORECASE,
)
ASSET_SUFFIXES = {".urdf", ".mjcf", ".xml", ".usd", ".usda", ".obj", ".stl", ".dae", ".mesh", ".yaml", ".yml"}
MODEL_DIR_HINTS = {"assets", "asset", "models", "model", "meshes", "urdf", "mjcf", "usd"}
DOMAIN_KEYWORDS = [
    "EventTerm",
    "randomize",
    "domain",
    "enable_corruption",
    "noise",
    "delay",
    "latency",
    "push_robot",
    "friction",
    "mass",
    "com",
    "terrain",
    "camera",
    "curriculum",
    "disturbance",
    "actuator",
]

TECH_CONCEPTS = [
    {
        "id": "moe",
        "name": "MoE / Mixture of Experts",
        "category": "策略结构",
        "why": "用多个专家策略或子网络分工处理不同技能，再由 gate 选择或融合输出。",
        "patterns": [r"\bMoE\b", r"MixtureOfExperts", r"Mixture of Experts", r"gate_", r"expert"],
    },
    {
        "id": "rnn",
        "name": "RNN / Recurrent Policy",
        "category": "时序建模",
        "why": "让策略记住历史观测，处理部分可观测、延迟和动态状态估计。",
        "patterns": [r"\bRNN\b", r"Recurrent", r"rnn_", r"rnn_type"],
    },
    {
        "id": "gru",
        "name": "GRU",
        "category": "时序建模",
        "why": "一种常用循环网络单元，比普通 RNN 更善于保留和遗忘历史信息。",
        "patterns": [r"\bGRU\b", r"\bgru\b"],
    },
    {
        "id": "sru",
        "name": "SRU / GRU-SRU",
        "category": "时序建模",
        "why": "用于更高效或更结构化的序列记忆，在避障和多 critic 场景中常见。",
        "patterns": [r"\bSRU\b", r"GRU-SRU", r"gru_sru"],
    },
    {
        "id": "vae",
        "name": "VAE / Variational Autoencoder",
        "category": "表示学习",
        "why": "把高维观测或隐状态压缩成可学习 latent，常用于深度视觉、状态估计或辅助 decoder。",
        "patterns": [r"\bVAE\b", r"Variational", r"latent_dim", r"kl_weight", r"VAEDecoder"],
    },
    {
        "id": "ppo",
        "name": "PPO",
        "category": "强化学习算法",
        "why": "机器人强化学习里最常用的 on-policy 算法，训练流程和超参会影响所有任务。",
        "patterns": [r"\bPPO\b", r"clip_param", r"desired_kl", r"num_learning_epochs"],
    },
    {
        "id": "fpo",
        "name": "FPO / Flow Policy Optimization",
        "category": "强化学习算法",
        "why": "用 flow/conditional flow matching 表达更复杂的连续动作策略。",
        "patterns": [r"\bFPO\b", r"Flow Policy", r"flow matching", r"cfm", r"conditional flow"],
    },
    {
        "id": "bfm",
        "name": "BFM / Behavior Foundation Model",
        "category": "跨 embodiment 学习",
        "why": "把机器人和人类动作编码到共享离散表示，服务跨形态模仿。",
        "patterns": [r"\bBFM\b", r"Behavior Foundation", r"Bfm", r"robot_motion", r"human_motion"],
    },
    {
        "id": "fsq",
        "name": "FSQ / Finite Scalar Quantization",
        "category": "离散表示",
        "why": "把连续 latent 量化为离散 token，常和 BFM 或动作表示学习配合。",
        "patterns": [r"\bFSQ\b", r"Finite Scalar", r"fsq_levels", r"\bfsq\b"],
    },
    {
        "id": "rnd",
        "name": "RND / Random Network Distillation",
        "category": "探索奖励",
        "why": "通过预测随机网络特征产生内在奖励，鼓励策略探索新状态。",
        "patterns": [r"\bRND\b", r"Random Network Distillation", r"intrinsic"],
    },
    {
        "id": "symmetry",
        "name": "Symmetry Augmentation",
        "category": "数据增强/归纳偏置",
        "why": "利用机器人左右对称性增强训练数据或约束策略，使行为更稳定对称。",
        "patterns": [r"symmetry", r"symmetric", r"mirror"],
    },
    {
        "id": "distillation",
        "name": "Teacher-Student Distillation",
        "category": "策略蒸馏",
        "why": "把教师策略、特权观测或多技能知识压缩到学生策略中。",
        "patterns": [r"distillation", r"teacher", r"student", r"CTS"],
    },
    {
        "id": "multi_critic",
        "name": "Multi-Critic",
        "category": "价值函数结构",
        "why": "用多个 critic 分别评估不同 reward 或任务目标，适合复杂任务分解。",
        "patterns": [r"MultiCritic", r"Multi-Critic", r"multi_critic", r"\bMuC\b"],
    },
    {
        "id": "gmm",
        "name": "GMM Policy",
        "category": "策略分布",
        "why": "用高斯混合分布表达多峰动作分布，比单高斯更灵活。",
        "patterns": [r"\bGMM\b", r"Gaussian Mixture", r"num_modes"],
    },
    {
        "id": "diffusion",
        "name": "Diffusion / Flow Matching Policy",
        "category": "生成式策略",
        "why": "用生成模型产生动作，适合复杂连续动作分布。",
        "patterns": [r"Diffusion", r"diffusion", r"flow matching", r"cfm"],
    },
    {
        "id": "depth_encoder",
        "name": "Depth Encoder / Vision Backbone",
        "category": "视觉感知",
        "why": "把深度图或相机观测变成策略可用特征，是视觉 locomotion 的关键。",
        "patterns": [r"depth", r"DepthActor", r"vision_backbone", r"RayCasterCamera", r"image_features"],
    },
    {
        "id": "esdf_sdf",
        "name": "ESDF / SDF",
        "category": "空间表示",
        "why": "用距离场表示障碍物和安全距离，常用于导航、避障和安全 reward。",
        "patterns": [r"\bESDF\b", r"\bSDF\b", r"signed distance"],
    },
    {
        "id": "curriculum",
        "name": "Curriculum Learning",
        "category": "训练策略",
        "why": "从简单任务逐步增加难度，提升复杂运动技能学习稳定性。",
        "patterns": [r"curriculum", r"CurrTerm", r"difficulty", r"terrain_levels"],
    },
    {
        "id": "domain_randomization",
        "name": "Domain Randomization",
        "category": "sim2real 鲁棒性",
        "why": "随机化物理、观测、地形和扰动，让策略更容易迁移到真实机器人。",
        "patterns": [r"randomize", r"EventTerm", r"enable_corruption", r"friction", r"mass", r"push_robot"],
    },
    {
        "id": "latency_delay",
        "name": "Latency / Action-Observation Delay",
        "category": "sim2real 鲁棒性",
        "why": "模拟真实系统的执行器、传感器和人类反应延迟。",
        "patterns": [r"delay", r"latency", r"DelayBuffer", r"time_lag", r"reaction_delay"],
    },
    {
        "id": "export",
        "name": "ONNX / JIT / MNN Export",
        "category": "部署",
        "why": "训练策略进入部署链路的关键格式，影响推理端 tensor 名称、精度和兼容性。",
        "patterns": [r"\bONNX\b", r"\bJIT\b", r"\bMNN\b", r"export_policy", r"onnx_export"],
    },
]


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def rel(path: Path, root: Path) -> str:
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return path.as_posix()


def should_skip_dir(path: Path) -> bool:
    return path.name in SKIP_DIR_NAMES or path.name.endswith(".egg-info")


def iter_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for path in root.rglob("*"):
        if any(should_skip_dir(parent) for parent in path.parents if parent != root.parent):
            continue
        if path.is_file():
            files.append(path)
    return sorted(files)


def read_text(path: Path, limit: int = 2_000_000) -> str | None:
    try:
        if path.stat().st_size > limit:
            return None
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None


def source_for(text: str, node: ast.AST) -> str:
    segment = ast.get_source_segment(text, node)
    if segment is not None:
        return " ".join(segment.split())
    if isinstance(node, ast.Constant):
        return repr(node.value)
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        return f"{source_for(text, node.value)}.{node.attr}"
    return node.__class__.__name__


def literal_or_source(text: str, node: ast.AST) -> Any:
    try:
        return ast.literal_eval(node)
    except Exception:
        return source_for(text, node)


def parse_python(path: Path, root: Path) -> dict[str, Any]:
    text = read_text(path)
    result: dict[str, Any] = {"classes": [], "functions": [], "gym_registers": [], "argparse_args": []}
    if text is None:
        return result
    try:
        tree = ast.parse(text)
    except SyntaxError as exc:
        result["parse_error"] = f"{exc.msg} at line {exc.lineno}"
        return result

    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef):
            result["classes"].append(
                {
                    "name": node.name,
                    "line": node.lineno,
                    "bases": [source_for(text, base) for base in node.bases],
                    "decorators": [source_for(text, dec) for dec in node.decorator_list],
                }
            )
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            result["functions"].append({"name": node.name, "line": node.lineno})
        elif isinstance(node, ast.Call):
            maybe_register = (
                isinstance(node.func, ast.Attribute)
                and node.func.attr == "register"
                and isinstance(node.func.value, ast.Name)
                and node.func.value.id == "gym"
            )
            if maybe_register:
                result["gym_registers"].append(extract_gym_register(text, node, path, root))

    for match in re.finditer(r"add_argument\(\s*(['\"])(--?[A-Za-z0-9_\-]+)\1", text):
        result["argparse_args"].append({"arg": match.group(2), "line": text.count("\n", 0, match.start()) + 1})

    return result


def extract_gym_register(text: str, node: ast.Call, path: Path, root: Path) -> dict[str, Any]:
    record: dict[str, Any] = {"file": rel(path, root), "line": node.lineno}
    if node.args:
        first = literal_or_source(text, node.args[0])
        if isinstance(first, str):
            record["id"] = first
    for keyword in node.keywords:
        if keyword.arg is None:
            continue
        value = literal_or_source(text, keyword.value)
        if keyword.arg == "id":
            record["id"] = value
        elif keyword.arg == "entry_point":
            record["entry_point"] = value
        elif keyword.arg == "kwargs":
            record["kwargs"] = value
            if isinstance(keyword.value, ast.Dict):
                for key_node, value_node in zip(keyword.value.keys, keyword.value.values):
                    if isinstance(key_node, ast.Constant) and isinstance(key_node.value, str):
                        key = key_node.value
                        if key in {"env_cfg_entry_point", "md_rl_cfg_entry_point", "rsl_rl_cfg_entry_point"}:
                            record[key] = literal_or_source(text, value_node)
    return record


def classify_script(path: Path) -> str | None:
    lower = path.as_posix().lower()
    name = path.name.lower()
    if not name.endswith(".py") and not name.endswith(".sh"):
        return None
    if "train" in name:
        return "train"
    if "play" in name:
        return "play"
    if "visualize" in name:
        return "visualize"
    if "export" in name or "onnx" in name or "jit" in name or "mnn" in name:
        return "export"
    if "eval" in name or "/evaluation/" in lower:
        return "evaluation"
    if "collect" in name:
        return "collect"
    if "test" in name:
        return "test"
    if "analyze" in name or "analyse" in name or "monitor" in name:
        return "analysis"
    return "other" if SCRIPT_KIND_RE.search(lower) else None


def is_asset_candidate(path: Path) -> bool:
    parts = set(path.parts)
    return bool(parts & MODEL_DIR_HINTS) and path.suffix.lower() in ASSET_SUFFIXES


def collect_domain_hits(path: Path, root: Path) -> list[dict[str, Any]]:
    text = read_text(path, limit=600_000)
    if text is None:
        return []
    hits: list[dict[str, Any]] = []
    for line_no, line in enumerate(text.splitlines(), start=1):
        line_lower = line.lower()
        matched = [keyword for keyword in DOMAIN_KEYWORDS if keyword.lower() in line_lower]
        if matched:
            hits.append(
                {
                    "file": rel(path, root),
                    "line": line_no,
                    "keywords": matched,
                    "snippet": line.strip()[:220],
                }
            )
        if len(hits) >= 8:
            break
    return hits


def collect_concept_hits(path: Path, root: Path) -> list[dict[str, Any]]:
    if path.suffix.lower() not in {".py", ".md", ".rst", ".txt", ".yaml", ".yml", ".toml"}:
        return []
    text = read_text(path, limit=800_000)
    if text is None:
        return []
    hits: list[dict[str, Any]] = []
    lines = text.splitlines()
    for concept in TECH_CONCEPTS:
        patterns = [re.compile(pattern, re.IGNORECASE) for pattern in concept["patterns"]]
        for line_no, line in enumerate(lines, start=1):
            if any(pattern.search(line) for pattern in patterns):
                hits.append(
                    {
                        "id": concept["id"],
                        "name": concept["name"],
                        "category": concept["category"],
                        "why": concept["why"],
                        "file": rel(path, root),
                        "line": line_no,
                        "snippet": line.strip()[:220],
                    }
                )
                break
    return hits


def summarize_classes(parsed: dict[str, Any], path: Path, root: Path) -> dict[str, list[dict[str, Any]]]:
    out = {
        "env_cfg_classes": [],
        "agent_cfg_classes": [],
        "algorithm_classes": [],
        "runner_classes": [],
        "policy_module_classes": [],
        "storage_classes": [],
        "network_classes": [],
        "mdp_functions": [],
    }
    path_rel = rel(path, root)
    parts = set(path.parts)
    for cls in parsed.get("classes", []):
        entry = {"file": path_rel, **cls}
        name = cls["name"]
        bases = " ".join(cls.get("bases", []))
        if name.endswith("EnvCfg") or "EnvCfg" in bases or path.name.endswith("_env_cfg.py"):
            out["env_cfg_classes"].append(entry)
        if name.endswith("RunnerCfg") or name.endswith("AlgorithmCfg") or name.endswith("ActorCriticCfg"):
            out["agent_cfg_classes"].append(entry)
        is_algorithm_impl = (
            "algorithms" in parts
            or name in {"PPO", "FPO", "PPO_CTS", "PPO_MuC", "PPOTrack", "Distillation"}
            or name.endswith("Algorithm")
        )
        if is_algorithm_impl:
            out["algorithm_classes"].append(entry)
        if "runners" in parts or name.endswith("Runner"):
            out["runner_classes"].append(entry)
        if "modules" in parts or re.search(r"(ActorCritic|Policy|Teacher|Student|MoE|BFM|RND|Decoder|Diffusion)", name, re.I):
            out["policy_module_classes"].append(entry)
        if "storage" in parts or "Storage" in name:
            out["storage_classes"].append(entry)
        if "networks" in parts or "Network" in name or name in {"MLP", "Memory"}:
            out["network_classes"].append(entry)
    if "mdp" in parts:
        for fn in parsed.get("functions", []):
            out["mdp_functions"].append({"file": path_rel, **fn})
    return out


def merge_lists(target: dict[str, list[Any]], source: dict[str, list[Any]]) -> None:
    for key, values in source.items():
        target.setdefault(key, []).extend(values)


def collect_repo(root: Path) -> dict[str, Any]:
    root = root.resolve()
    files = iter_files(root)
    repo: dict[str, Any] = {
        "name": root.name,
        "root": root.as_posix(),
        "generated_at": utc_now(),
        "file_count": len(files),
        "manifests": [],
        "docs": [],
        "assets": [],
        "scripts": [],
        "gym_registers": [],
        "argparse_args_by_script": [],
        "env_cfg_classes": [],
        "agent_cfg_classes": [],
        "algorithm_classes": [],
        "runner_classes": [],
        "policy_module_classes": [],
        "storage_classes": [],
        "network_classes": [],
        "mdp_functions": [],
        "domain_randomization_hits": [],
        "concept_hits": [],
        "important_dirs": [],
        "parse_errors": [],
    }

    for directory_name in [
        "source",
        "mdp",
        "tasks",
        "assets",
        "scripts",
        "algorithms",
        "modules",
        "runners",
        "storage",
        "networks",
        "isaaclab_rl",
        "deploy",
        "launch",
        "config",
        "docs",
        "doc",
    ]:
        matches = [rel(path, root) for path in root.rglob(directory_name) if path.is_dir() and not should_skip_dir(path)]
        repo["important_dirs"].extend(matches[:20])

    for path in files:
        path_rel = rel(path, root)
        lower_name = path.name.lower()
        if path.name in MANIFEST_NAMES or lower_name in MANIFEST_NAMES:
            repo["manifests"].append({"file": path_rel, "size": path.stat().st_size})
        if path.suffix.lower() in {".md", ".rst", ".txt"} and DOC_NAME_RE.search(path.name):
            repo["docs"].append({"file": path_rel, "size": path.stat().st_size})
        if is_asset_candidate(path):
            repo["assets"].append({"file": path_rel, "size": path.stat().st_size})
        script_kind = classify_script(path)
        if script_kind is not None:
            repo["scripts"].append({"file": path_rel, "kind": script_kind})
        if path.suffix == ".py":
            parsed = parse_python(path, root)
            if parsed.get("parse_error"):
                repo["parse_errors"].append({"file": path_rel, "error": parsed["parse_error"]})
            repo["gym_registers"].extend(parsed.get("gym_registers", []))
            if parsed.get("argparse_args") and script_kind is not None:
                repo["argparse_args_by_script"].append(
                    {"file": path_rel, "kind": script_kind, "args": parsed["argparse_args"]}
                )
            merge_lists(repo, summarize_classes(parsed, path, root))
            repo["domain_randomization_hits"].extend(collect_domain_hits(path, root))
        repo["concept_hits"].extend(collect_concept_hits(path, root))

    repo["concept_hits"] = dedupe_concept_hits(repo["concept_hits"])
    for key in [
        "manifests",
        "docs",
        "assets",
        "scripts",
        "gym_registers",
        "argparse_args_by_script",
        "env_cfg_classes",
        "agent_cfg_classes",
        "algorithm_classes",
        "runner_classes",
        "policy_module_classes",
        "storage_classes",
        "network_classes",
        "mdp_functions",
        "domain_randomization_hits",
        "concept_hits",
        "important_dirs",
    ]:
        repo[key] = repo[key][:500]
    return repo


def dedupe_concept_hits(hits: list[dict[str, Any]]) -> list[dict[str, Any]]:
    deduped: list[dict[str, Any]] = []
    seen: set[str] = set()
    for hit in hits:
        key = f"{hit['id']}::{hit['file']}"
        if key in seen:
            continue
        seen.add(key)
        deduped.append(hit)
    deduped.sort(key=lambda item: (item["category"], item["name"], item["file"]))
    return deduped


def md_table(headers: list[str], rows: list[list[Any]]) -> str:
    if not rows:
        return "_None found._\n"
    out = ["| " + " | ".join(headers) + " |", "| " + " | ".join(["---"] * len(headers)) + " |"]
    for row in rows:
        out.append("| " + " | ".join(str(cell).replace("\n", " ") for cell in row) + " |")
    return "\n".join(out) + "\n"


def write_summary(inventory: dict[str, Any], out_dir: Path) -> None:
    lines: list[str] = [
        "# Robot RL Inventory Summary",
        "",
        f"Generated: `{inventory['generated_at']}`",
        "",
        "## Repositories",
        "",
    ]
    lines.append(
        md_table(
            ["Repo", "Files", "Gym tasks", "Env cfgs", "Algorithms", "Scripts"],
            [
                [
                    repo["name"],
                    repo["file_count"],
                    len(repo["gym_registers"]),
                    len(repo["env_cfg_classes"]),
                    len(repo["algorithm_classes"]),
                    len(repo["scripts"]),
                ]
                for repo in inventory["repos"]
            ],
        )
    )
    for repo in inventory["repos"]:
        lines.extend(["", f"## {repo['name']}", "", f"Root: `{repo['root']}`", ""])
        lines.extend(["### Manifests", "", md_table(["File", "Size"], [[m["file"], m["size"]] for m in repo["manifests"][:30]])])
        lines.extend(["", "### Docs", "", md_table(["File", "Size"], [[d["file"], d["size"]] for d in repo["docs"][:30]])])
        lines.extend(
            [
                "",
                "### Gym Tasks",
                "",
                md_table(
                    ["Task id", "Entry point", "Env cfg", "Agent cfg", "File"],
                    [
                        [
                            task.get("id", ""),
                            task.get("entry_point", ""),
                            task.get("env_cfg_entry_point", ""),
                            task.get("md_rl_cfg_entry_point", task.get("rsl_rl_cfg_entry_point", "")),
                            f"{task.get('file', '')}:{task.get('line', '')}",
                        ]
                        for task in repo["gym_registers"][:80]
                    ],
                ),
            ]
        )
        lines.extend(
            [
                "",
                "### Scripts",
                "",
                md_table(["Kind", "File"], [[script["kind"], script["file"]] for script in repo["scripts"][:80]]),
            ]
        )
        lines.extend(
            [
                "",
                "### Algorithm and Runner Classes",
                "",
                md_table(
                    ["Kind", "Class", "File"],
                    [[kind, item["name"], f"{item['file']}:{item['line']}"] for kind, items in [
                        ("algorithm", repo["algorithm_classes"]),
                        ("runner", repo["runner_classes"]),
                        ("policy/module", repo["policy_module_classes"]),
                        ("storage", repo["storage_classes"]),
                    ] for item in items[:40]],
                ),
            ]
        )
        lines.extend(
            [
                "",
                "### Domain Randomization / Robustness Hits",
                "",
                md_table(
                    ["File", "Line", "Keywords", "Snippet"],
                    [
                        [hit["file"], hit["line"], ", ".join(hit["keywords"]), hit["snippet"]]
                        for hit in repo["domain_randomization_hits"][:60]
                    ],
                ),
            ]
        )
        lines.extend(
            [
                "",
                "### Technical Concept Hits",
                "",
                md_table(
                    ["Concept", "Category", "Why it matters", "Evidence"],
                    [
                        [
                            hit["name"],
                            hit["category"],
                            hit["why"],
                            f"{hit['file']}:{hit['line']}",
                        ]
                        for hit in repo["concept_hits"][:80]
                    ],
                ),
            ]
        )
    (out_dir / "inventory_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_evidence_index(inventory: dict[str, Any], out_dir: Path) -> None:
    lines = ["# Evidence Index", "", "Generated by `collect_robot_rl_inventory.py`.", ""]
    for repo in inventory["repos"]:
        lines.extend(["", f"## {repo['name']}", ""])
        for label, key in [
            ("Manifests", "manifests"),
            ("Docs", "docs"),
            ("Gym registrations", "gym_registers"),
            ("Env cfg classes", "env_cfg_classes"),
            ("Agent cfg classes", "agent_cfg_classes"),
            ("Algorithm classes", "algorithm_classes"),
            ("Runner classes", "runner_classes"),
            ("Policy/module classes", "policy_module_classes"),
            ("MDP functions", "mdp_functions"),
            ("Scripts", "scripts"),
            ("Assets", "assets"),
            ("Technical concept hits", "concept_hits"),
        ]:
            lines.extend([f"### {label}", ""])
            values = repo.get(key, [])
            if not values:
                lines.append("_None found._")
            for item in values[:120]:
                name = item.get("name") or item.get("id") or item.get("kind") or item.get("file")
                location = item.get("file", "")
                if item.get("line"):
                    location += f":{item['line']}"
                lines.append(f"- `{name}` -> `{location}`")
            lines.append("")
    (out_dir / "evidence_index.md").write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repos", nargs="+", help="Repository roots to scan.")
    parser.add_argument("--out", required=True, help="Output directory for inventory files.")
    args = parser.parse_args()

    out_dir = Path(args.out).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    inventory = {
        "generated_at": utc_now(),
        "repos": [collect_repo(Path(repo)) for repo in args.repos],
    }
    (out_dir / "inventory.json").write_text(json.dumps(inventory, ensure_ascii=False, indent=2), encoding="utf-8")
    write_summary(inventory, out_dir)
    write_evidence_index(inventory, out_dir)
    print(f"Wrote inventory to {out_dir}")
    for repo in inventory["repos"]:
        print(
            f"- {repo['name']}: tasks={len(repo['gym_registers'])}, "
            f"env_cfgs={len(repo['env_cfg_classes'])}, algorithms={len(repo['algorithm_classes'])}, "
            f"scripts={len(repo['scripts'])}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
