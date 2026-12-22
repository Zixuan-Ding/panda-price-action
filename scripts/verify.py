# SPDX-FileCopyrightText: 2026 Panda Price Action contributors
# SPDX-License-Identifier: AGPL-3.0-only

"""Check a local Skill bundle offline. No Git, user data or imports from the bundle."""
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
VERSION = "0.5.0"
# After reviewing changes, replace with the digest printed by this tool.
EXPECTED = "c73a9c66e8562942331b7e5a14dbad20c82358e82be15f8008439b54f9c35429"
TOOLS = ("bars", "check_replay", "metrics", "momentum", "review")
CHAPTERS = ("alternative", "cases", "flow", "management", "momentum", "patterns", "routing", "structure", "updates")
FILES = (
    "SKILL.md", "agents/openai.yaml", "scripts/usage.md", "NOTICE.md", "TRADEMARK.md",
    "LICENSE", "LICENSE-DOCS", "SECURITY.md", "backtesting/comparisons.md", "backtesting/protocol.md",
    "assets/case.json", "assets/momentum.json", "assets/replay.json", "assets/bars.csv",
    *(f"scripts/{tool}.py" for tool in TOOLS),
    *(f"knowledge/{name}.md" for name in CHAPTERS),
    *(f"strategies/M{i}.md" for i in range(1,9)),
    *(f"rules/M{i}.json" for i in range(1,9)),
)


def check(root):
    digest = hashlib.sha256()
    issues = []
    counts = []
    for name in FILES:
        path = root/name
        if path.is_symlink() or path.parent.is_symlink() or not path.is_file():
            issues.append(f"缺失或不是普通文件 {name}")
            continue
        try:
            data = path.read_bytes().replace(b"\r\n", b"\n")
            digest.update(name.encode() + b"\0" + hashlib.sha256(data).digest())
            if name.startswith("rules/"):
                counts.append(len(json.loads(data)["路径"]))
        except (OSError, KeyError, ValueError, TypeError, RecursionError):
            issues.append(f"无法读取 {name}")
    if counts != [3, 3, 6, 2, 3, 3, 4, 4]:
        issues.append("策略路径数不符")
    if digest.hexdigest() != EXPECTED:
        issues.append("核心文件与该版本清单不一致")
    return {"version": VERSION, "tools": list(TOOLS), "paths": sum(counts),
            "sha256": digest.hexdigest(), "ok": not issues, "issues": issues}


if __name__ == "__main__":
    result = check(ROOT)
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    sys.exit(0 if result["ok"] else 1)
