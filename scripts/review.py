# SPDX-FileCopyrightText: 2026 Panda Price Action contributors
# SPDX-License-Identifier: AGPL-3.0-only

"""Offline, annotated case review. No market connection or order execution."""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODELS = tuple(f"M{i}" for i in range(1, 9))
FIELDS = {"model", "path", "through", "deadline", "context", "steps", "invalid",
          "net_space", "eligible", "conflict"}
GUARDS = ("net_space", "eligible", "conflict")


def unique(items):
    result = {}
    for k, v in items:
        if k in result:
            raise ValueError(f"重复字段 {k}")
        result[k] = v
    return result


def rules(model):
    if model not in MODELS:
        raise ValueError("model 须为 M1 至 M8")
    source = ROOT / "rules" / f"{model}.json"
    data = json.loads(source.read_text(encoding="utf-8"), object_pairs_hook=unique)
    if set(data) != {"路径", "背景", "失效"} or not isinstance(data["路径"], dict) or not data["路径"]:
        raise ValueError("规则卡字段不完整")
    for group in (data["背景"], data["失效"], *data["路径"].values()):
        if (not isinstance(group, list) or not group or not all(isinstance(v, str) and v for v in group)
                or len(group) != len(set(group))):
            raise ValueError("条件须为非空、无重复的字符串列表")
    return data


def bar(n):
    return type(n) is int and n >= 0


def template(model, branch):
    spec = rules(model)
    if not isinstance(branch, str) or branch not in spec["路径"]:
        raise ValueError("路径应选 " + "、".join(spec["路径"]))
    return dict(model=model, path=branch, through=None, deadline=None,
                context=dict.fromkeys(spec["背景"]), steps=[], invalid=dict.fromkeys(spec["失效"]),
                net_space=None, eligible=None, conflict=None)


def review(case):
    if not isinstance(case, dict) or set(case) != FIELDS:
        raise ValueError("字段须与 template 完全一致")
    model, branch = case["model"], case["path"]
    form = template(model, branch)
    path = rules(model)["路径"][branch]
    cut, end = case["through"], case["deadline"]
    if not bar(cut) or not bar(end):
        raise ValueError("through 与 deadline 需要非负整数")
    for k in ("context", "invalid"):
        if not isinstance(case[k], dict) or set(case[k]) != set(form[k]):
            raise ValueError(f"{k} 缺项或存在不属于本策略的条件")
    flags = {**case["context"], **case["invalid"], **{k: case[k] for k in GUARDS}}
    if any(v is not None and type(v) is not bool for v in flags.values()):
        raise ValueError("条件只接受 true、false 或 null")
    steps = case["steps"]
    if not isinstance(steps, list) or len(steps) > len(path):
        raise ValueError("步骤数量异常")
    last = -1
    for expected, step in zip(path, steps):
        if (not isinstance(step, list) or len(step) != 2 or step[0] != expected
                or not bar(step[1]) or not last <= step[1] <= cut):
            raise ValueError(f"检查步骤顺序和可知时间，期望 {expected}")
        last = step[1]
    unknown = [k for k, v in flags.items() if v is None]
    invalid = [k for k, v in case["invalid"].items() if v]
    failed = [k for k, v in case["context"].items() if v is False]
    remaining = path[len(steps):]
    result = {"策略": model, "路径": branch, "截止": cut, "未知": unknown,
              "待观察": remaining, "背景不符": failed, "已失效": invalid}

    def finish(state, reason):
        return {**result, "状态": state, "说明": reason}

    if invalid:
        return finish("作废", "失效条件已出现，不复活原版本")
    if failed:
        return finish("背景不符", "改判须建立新记录")
    if case["conflict"]:
        return finish("歧义", "无法确认先后或证据冲突")
    # Cases are open observations at the cutoff. The final bar is inclusive.
    if cut > end or (cut == end and remaining):
        return finish("到期", "未在有效窗口形成完整候选")
    if model == "M3" and branch == "快速回归" and steps:
        delta = (cut if remaining else last) - steps[0][1]
        if not remaining and delta == 0:
            return finish("歧义", "同根回收须另看影线路径")
        if delta > 2 or (remaining and delta == 2):
            return finish("到期", "已超出两根快速回归观察窗")
    if model == "M1" and branch == "SB" and len(steps) >= 3:
        first = steps[2][1]
        if len({t for _, t in steps[2:]}) < len(steps[2:]):
            return finish("歧义", "首次、逆向重试、再次越界需分属不同 K 线")
        if (cut if remaining else last) - first + len(remaining) > 4:
            return finish("到期", "超过本代理的四根重试窗口")
    if any(a[1] == b[1] for a, b in zip(steps, steps[1:])):
        return finish("歧义", "严格代理不推断同根内多个步骤的先后")
    if case["net_space"] is False:
        return finish("跳过", "到最近阻碍的净空间不足")
    if case["eligible"] is False:
        return finish("拒绝", "账户或最小订单约束未通过")
    if unknown:
        return finish("待核实", "不能用缺项替代已确认条件")
    if remaining:
        return finish("等待", remaining[0])
    return finish("候选", "仅表示本截点标注符合路径，另核对生效时间、价格与可成交性")


def search(terms):
    hits = []
    for folder in ("knowledge", "strategies", "backtesting", "rules"):
        pattern = "*.json" if folder == "rules" else "*.md"
        for p in sorted((ROOT / folder).glob(pattern)):
            title = f"参见 strategies/{p.stem}.md" if folder == "rules" else ""
            for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
                if line.startswith("<!-- SPDX-"):
                    continue
                if line.startswith("#"):
                    title = line.lstrip("# ")
                if all(t.casefold() in line.casefold() for t in terms):
                    hits.append(f"{p.relative_to(ROOT).as_posix()}:{i}  {title}  {line.strip()}")
    return hits


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cmds = cli.add_subparsers(dest="action", required=True)
    cmds.add_parser("list")
    cmds.add_parser("show").add_argument("model", choices=MODELS)
    form = cmds.add_parser("template")
    form.add_argument("model", choices=MODELS)
    form.add_argument("branch")
    cmds.add_parser("check").add_argument("file", type=Path)
    cmds.add_parser("find").add_argument("terms", nargs="+")
    args = cli.parse_args()
    try:
        if args.action == "find":
            print("\n".join(search(args.terms)) or "没有同一行匹配，试试更少的关键词。")
            return
        if args.action == "list":
            data = {m: list(rules(m)["路径"]) for m in MODELS}
        elif args.action == "show":
            data = rules(args.model)
        elif args.action == "template":
            data = template(args.model, args.branch)
        else:
            data = review(json.loads(args.file.read_text(encoding="utf-8-sig"), object_pairs_hook=unique))
        print(json.dumps(data, ensure_ascii=False, indent=2))
    except (ValueError, OSError, TypeError, RecursionError) as exc:
        cli.error(str(exc))


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
