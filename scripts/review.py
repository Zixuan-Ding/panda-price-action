# SPDX-FileCopyrightText: 2026 Panda Price Action contributors
# SPDX-License-Identifier: AGPL-3.0-only

"""Offline, annotated case review. No market connection or order execution."""
import argparse
import json
import re
import sys
import unicodedata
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
    if any(a[1] == b[1] for a, b in zip(steps, steps[1:])):
        return finish("歧义", "严格代理不推断同根内多个步骤的先后")
    # The deadline is inclusive. Each missing step needs its own future bar.
    if cut + len(remaining) > end:
        return finish("到期", "有效窗口不足以完成路径或已过截止根")
    earliest_finish = cut + len(remaining) if remaining else last
    if model == "M3" and steps:
        if branch == "再确认" and earliest_finish > steps[0][1] + 1:
            return finish("到期", "影线收回后的下一根未确认")
        if branch == "快速回归" and earliest_finish > steps[0][1] + 2:
            return finish("到期", "已超出两根快速回归观察窗")
    if model == "M1" and branch == "SB" and len(steps) >= 3:
        if earliest_finish > steps[2][1] + 4:
            return finish("到期", "超过本代理的四根重试窗口")
    if case["net_space"] is False:
        return finish("跳过", "到最近阻碍的净空间不足")
    if case["eligible"] is False:
        return finish("拒绝", "账户或最小订单约束未通过")
    if unknown:
        labels = {"net_space": "净空间", "eligible": "模拟资格", "conflict": "先后或条件冲突"}
        first = next(k for k in (*case["invalid"], *case["context"], "conflict",
                                 "net_space", "eligible") if k in unknown)
        return finish("待核实", "先核实「" + labels.get(first, first) + "」，未知不能当作通过")
    if remaining:
        return finish("等待", remaining[0])
    return finish("候选", "仅表示本截点标注符合路径，另核对生效时间、价格与可成交性")


# Terms in one group are interchangeable for lookup only. Related terms
# below are marked in results and never substituted in a rule card.
ALIASES = (
    ("假破", "假突破"), ("w底", "w 底", "双底", "双重底"), ("m顶", "m 顶", "双顶", "双重顶"),
    ("三推", "三次推动", "三次推进"), ("二次尝试", "第二次尝试"), ("ob", "订单块"), ("fvg", "公允价值缺口"),
    ("bsl", "买方流动性"), ("ssl", "卖方流动性"), ("h1", "高一"), ("h2", "高二"),
    ("l1", "低一"), ("l2", "低二"), ("十字星", "十字线", "十字"),
    ("内包线", "内包"), ("外包线", "外包"), ("数k", "数 k"), ("ema20", "ema 20", "20ema", "20 ema"),
)
RELATED = {"箱体": ("区间",), "二次入场": ("SB", "二次尝试"), "二次尝试": ("SB",),
           "多周期共振": ("多周期",), "大小周期": ("多周期",), "失衡": ("FVG",),
           "三推": ("楔形", "三重推进"), "假破": ("快速收回", "影线回收"),
           "回踩": ("回试", "回测"), "止损": ("保护价",), "盈亏比": ("空间比",),
           "背离": ("背驰",), "回撤": ("回调",)}


def normalize(text):
    return unicodedata.normalize("NFKC", text).casefold()


# Only split a compound if the entire phrase is recognized. An unfamiliar
# qualifier must not silently disappear from an AND query.
VOCABULARY = {w for group in ALIASES for w in group} | set(RELATED) | {
    "区间", "箱体", "水平", "整理", "边界", "上沿", "下沿", "影线", "收回", "快速回归",
    "再确认", "突破", "回试", "回调", "顺势", "逆势", "简单", "复杂", "趋势", "反转",
    "调整", "楔形", "颈线", "保护", "中线", "净空间", "多周期", "执行", "确认", "失效",
    "高点", "低点", "动能", "均线", "缺口", "吞没", "回测", "二次测试", "二次验证",
    "fb", "sb", "dd", "smc", "ict", "macd", "2b", "123", *(m.lower() for m in MODELS),
}
TERM_PATTERN = re.compile("(" + "|".join(map(re.escape, sorted(VOCABULARY, key=lambda w: (-len(w), w)))) + ")")
CONNECTORS = re.compile(r"(?:的|和|与|及|后|如何|怎么|需要|要不要|是否|是不是|还是|要|才算|才是)*")


def query_words(terms):
    text = " ".join(normalize(" ".join(terms)).split())
    text = re.sub(r"(?<![a-z0-9])(w 底|m 顶|ema 20|20 ema|数 k)(?![a-z0-9])",
                  lambda m: m[0].replace(" ", ""), text)
    text = re.sub(r"^(?:(?:请问|请帮我|帮我|我想知道|查一下|怎么判断|如何判断|"
                  r"怎么识别|如何识别|如何区分|怎么区分|什么是)\s*)+", "", text)
    text = re.sub(r"(?:是什么|什么意思|怎么判断|如何判断|怎么看|怎么识别|如何识别|怎么区分|"
                  r"有什么区别|的区别|怎么做|怎么用|怎么办)?[吗呢]?[?。!]*$", "", text)
    for word in re.split(r"[\s,、?。!]+", text):
        if not word or CONNECTORS.fullmatch(word):
            continue
        parts = TERM_PATTERN.split(word)
        if len(parts) > 1 and all(CONNECTORS.fullmatch(gap) for gap in parts[::2]):
            yield from parts[1::2]
        else:
            yield word


def matcher(word):
    # Chinese may touch English abbreviations, but OB must not hit "object".
    left = r"(?<![a-z0-9])" if word[0].isascii() and word[0].isalnum() else ""
    right = r"(?![a-z0-9])" if word[-1].isascii() and word[-1].isalnum() else ""
    if word == "突破":
        left = r"(?<!假)"
    return re.compile(left + re.escape(word) + right)


def lookups(word):
    group = next((g for g in ALIASES if word in g), (word,))
    return [(matcher(w), 0 if w == word else 1) for w in group] + [
        (matcher(normalize(w)), 2) for w in RELATED.get(group[0], ())]


def excerpt(line, evidence, found):
    if len(line) <= 110:
        return line
    plain = normalize(line)
    if len(plain) != len(line):
        return line
    windows = []
    for start, end in sorted(evidence[t][2] for t in found):
        left, right = max(0, start - 36), min(len(line), end + 48)
        if windows and left <= windows[-1][1]:
            windows[-1] = (windows[-1][0], max(right, windows[-1][1]))
        else:
            windows.append((left, right))
    body = "…".join(line[a:b] for a, b in windows)
    return ("…" if windows[0][0] else "") + body + ("…" if windows[-1][1] < len(line) else "")


def document_hit(path, queries):
    title = f"参见 strategies/{path.stem}.md" if path.suffix == ".json" else ""
    sections = [[]]
    for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip() or line.startswith(("<!--", "[查看 ")):
            continue
        if line.startswith("#"):
            title = line.lstrip("# ")
            sections.append([])
        plain = normalize(re.sub(r"\]\([^)]+\)", lambda m: "]" + " " * (len(m[0]) - 1), line.strip()))
        evidence = {}
        for term, variants in queries.items():
            for regex, level in variants:
                hit = regex.search(plain)
                if hit and (term not in evidence or level < evidence[term][0]):
                    evidence[term] = (level, hit.group(), hit.span())
        if evidence:
            sections[-1].append((i, title, line.strip(), evidence))

    hits = (section_hit(path, queries, rows) for rows in sections if rows)
    return min((hit for hit in hits if hit), default=None)


def section_hit(path, queries, matches):
    # Choose the strongest evidence per term, sharing a line where possible.
    best = {term: min((ev[term][0] for _, _, _, ev in matches if term in ev), default=3)
            for term in queries}
    if 3 in best.values():
        return None
    missing = set(queries)
    selected = []
    while missing:
        def coverage(row):
            return [t for t, (level, _, _) in row[3].items() if t in missing and level == best[t]]
        row = max(matches, key=lambda r: (len(coverage(r)), r[2].startswith("#")))
        found = coverage(row)
        missing.difference_update(found)
        selected.append((row, found))

    excerpts = []
    for (i, heading, line, evidence), found in sorted(selected):
        notes = [f"{'相关' if best[t] == 2 else '别名'} {t}→{evidence[t][1]}" for t in found if best[t]]
        source = f"{path.relative_to(ROOT).as_posix()}:{i}"
        context = "" if line.startswith("#") else heading
        excerpts.append("  ".join(filter(None, (source, context, "、".join(notes), excerpt(line, evidence, found)))))
    rank = (max(best.values()) == 2, path.parent.name != "strategies",
            len(selected), not any(row[2].startswith("#") for row, _ in selected),
            sum(best.values()), -len(matches))
    return rank, "  ｜  ".join(excerpts)


def search(terms):
    queries = {word: lookups(word) for word in query_words(terms)}
    if not queries:
        raise ValueError("请输入非空关键词")
    hits = []
    for folder in ("knowledge", "strategies", "backtesting", "rules"):
        pattern = "*.json" if folder == "rules" else "*.md"
        for path in (ROOT / folder).glob(pattern):
            hit = document_hit(path, queries)
            if hit:
                hits.append(hit)
    return [line for _, line in sorted(hits)]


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
            print("\n".join(search(args.terms)) or "没有同一章节匹配，试试更少的关键词。")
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
