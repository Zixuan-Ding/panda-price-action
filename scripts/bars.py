# SPDX-FileCopyrightText: 2026 Panda Price Action contributors
# SPDX-License-Identifier: AGPL-3.0-only

"""Label finished bars only. No fills or automatic strategy decisions."""
import argparse
import csv
import json
from decimal import Decimal, InvalidOperation
from math import isfinite
from pathlib import Path


def price(text):
    """Keep strict price comparisons exact even for adjacent decimal ticks."""
    try:
        return Decimal(text)
    except InvalidOperation as exc:
        raise ValueError("价格须为十进制数") from exc


def finite(value):
    if isinstance(value, Decimal):
        return value.is_finite()
    return type(value) is int or (type(value) is float and isfinite(value))


def classify(rows, bounds=None):
    """Rows are open, high, low, close. Bounds must predate the first row."""
    if bounds is not None:
        lower, upper = bounds
        if not all(map(finite, (lower, upper))) or not lower < upper:
            raise ValueError("区间边界须为有限数且下沿低于上沿")
    result, history, sequence = [], [], []
    for i, row in enumerate(rows):
        o, h, low, c = row
        if not all(map(finite, (o, h, low, c))) or not low <= min(o, c) <= max(o, c) <= h:
            raise ValueError(f"第 {i} 根 OHLC 非法")
        def emit(label, event=None):
            result.append({"label": label, "event": i if event is None else event, "known": i})

        if bounds is not None:
            if h > upper and low < lower:
                emit("two_sides")
            elif c > upper:
                emit("close_above")
            elif c < lower:
                emit("close_below")
            elif lower < c < upper:
                if h > upper:
                    emit("upper_wick_return")
                elif low < lower:
                    emit("lower_wick_return")
            else:
                emit("on_boundary")
        relation = "-"
        if history:
            ph, pl = history[-1]
            if h < ph and low > pl:
                relation = "I"
                emit("inside")
            elif h > ph and low < pl:
                relation = "O"
                emit("outside")
        sequence.append(relation)
        pattern = "".join(sequence[-3:])
        if pattern in ("IOI", "OIO"):
            emit(pattern)
        if pattern.endswith("OO"):
            emit("OO")
        if i >= 2:
            ah, al = history[-2]
            if ph > max(ah, h) and pl > max(al, low):
                emit("isolated_high", i-1)
            if ph < min(ah, h) and pl < min(al, low):
                emit("isolated_low", i-1)
            if low > ah:
                emit("up_gap_candidate")
            if h < al:
                emit("down_gap_candidate")
        history.append((h, low))
    if not history:
        raise ValueError("缺少已收盘的 K 线")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--bounds", nargs=2, type=price, metavar=("LOW", "HIGH"))
    args = parser.parse_args()
    try:
        with args.file.open(encoding="utf-8-sig", newline="") as f:
            reader = csv.reader(f, strict=True)
            if next(reader, []) != ["open", "high", "low", "close"]:
                parser.error("CSV 首行须为 open,high,low,close")
            events = classify((tuple(map(price, row)) for row in reader), args.bounds)
        print(json.dumps(events, indent=2))
    except (csv.Error, OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
