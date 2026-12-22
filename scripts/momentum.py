# SPDX-FileCopyrightText: 2026 Panda Price Action contributors
# SPDX-License-Identifier: AGPL-3.0-only

"""Score a manually labelled price segment. No forecasting or automatic recognition."""
from __future__ import annotations

import sys
import argparse
import json
from pathlib import Path


def unique_fields(pairs):
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError("JSON 字段重复")
    return fields


def grade(score):
    return "强" if score >= 8 else "一般" if score >= 5 else "弱" if score >= 1 else "未分档"


def assess(*, segment, observed_through, large_majority, aligned_majority,
           pullbacks, complex_count, open_fvg, open_gaps, overlap, in_range_250):
    """Bar numbers refer to one increasing, zero-based series. Null means unclear."""
    if (not isinstance(segment, list) or len(segment) != 2 or
            any(type(n) is not int for n in [*segment, observed_through]) or
            not 0 <= segment[0] < segment[1] <= observed_through):
        raise ValueError("起止和观察截止须为同一序列的整数序号，结束不得晚于观察截止")
    inputs = {k: v for k, v in locals().items() if k not in ('segment', 'observed_through')}
    for flag in [large_majority, aligned_majority, in_range_250]:
        if flag is not None and type(flag) is not bool:
            raise ValueError("判断项只接受 true、false 或 null")
    for n in [pullbacks, complex_count, open_fvg, open_gaps]:
        if n is not None and (type(n) is not int or n < 0):
            raise ValueError("次数只接受非负整数或 null")
    if overlap not in (None, "minimal", "some", "heavy"):
        raise ValueError("重叠度只接受 minimal、some、heavy 或 null")
    unclear = [k for k, v in inputs.items() if v is None]
    if open_fvg and open_gaps:
        unclear.append("两类失衡并存，暂取较高分，不叠加")
    parts = {
        "力度": int(large_majority is True),
        "方向": int(aligned_majority is True),
        "有效回撤": int(pullbacks is not None and pullbacks <= 3),
        "夹杂": -int(complex_count is not None and complex_count >= 2),
        "有效失衡": 2 * min(2, max(open_fvg or 0, open_gaps or 0)),
        "重叠": {"minimal": 3, "some": 2}.get(overlap, 0),
        "区间背景": -2 if in_range_250 else 0,
    }
    score = sum(parts.values())
    # Sum the attainable deltas, not a continuous interval. A missing
    # imbalance type can only raise the known maximum, never add a second bonus.
    scores = {score}
    for value, deltas in (
        (large_majority, (0, 1)), (aligned_majority, (0, 1)),
        (pullbacks, (0, 1)), (complex_count, (-1, 0)),
        (overlap, (0, 2, 3)), (in_range_250, (-2, 0)),
    ):
        if value is None:
            scores = {s + delta for s in scores for delta in deltas}
    if open_fvg is None or open_gaps is None:
        scores = {s + delta for s in scores for delta in range(0, 5 - parts["有效失衡"], 2)}
    bands = list(dict.fromkeys(map(grade, sorted(scores))))
    band = "待核实" if any(v is None for v in inputs.values()) else grade(score)
    context = ("区间内，搁置追随判断" if in_range_250 else
               "区间背景未定" if in_range_250 is None else "未标为区间内")
    return {"区段": segment, "截止": observed_through, "分项": parts, "合计": score,
            "分档": band, "可能范围": [min(scores), max(scores)], "可能分档": bands,
            "背景": context, "待复核": unclear}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("annotation", type=Path)
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        data = json.loads(args.annotation.read_text(encoding="utf-8-sig"),
                          object_pairs_hook=unique_fields)
        print(json.dumps(assess(**data), ensure_ascii=False, indent=2))
    except (OSError, ValueError, TypeError, RecursionError) as exc:
        parser.error(str(exc))
