---
name: problem-recorder
description: Use when solving a concrete bug, runtime failure, build issue, integration problem, or confusing behavior in any project and the user wants durable problem records, issue notes, troubleshooting notes, or reusable lessons. Creates or updates a project-local PROBLEMS.md with concise Chinese-first symptom/cause/fix/verification entries.
metadata:
  short-description: Record solved project problems in Chinese
---

# Problem Recorder

When a problem has been diagnosed and fixed, keep a compact project-local record. Use Chinese as the primary language unless the project already uses another language for operational docs.

## Project File

Use root-level `PROBLEMS.md` by default. If the project already has an obvious problem log, use the existing file only when the user asks to preserve that convention. Prefer keeping this file near `README.md` so future agents see it early.

## Entry Format

Append a newest-relevant entry with:

```markdown
## YYYY-MM-DD - 简短问题标题

- **现象**：用户看到的异常行为。
- **原因**：根因，不只写表层报错。
- **解决方法**：最小可靠修复或命令序列。
- **验证方式**：如何证明已经修好。
- **预防措施**：可选，避免复发的保护逻辑、习惯或代码改动。
```

Keep entries concise and operational. Prefer exact commands, paths, log phrases, topic names, parameter names, and file names when they matter. Do not paste long logs; quote only key lines.

## Workflow

1. After fixing a problem, check for `PROBLEMS.md`.
2. Add one entry only for problems worth remembering.
3. If the file does not exist, create it with a short Chinese introduction.
4. If an older `docs/problem_records.md` exists and the user asks for this convention, migrate the useful entries into `PROBLEMS.md`.
5. If the user asks for a global/common setup, create or sync this skill under the global Codex skills directory so future projects can use the same convention.
