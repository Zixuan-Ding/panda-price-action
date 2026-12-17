# SPDX-FileCopyrightText: 2026 Panda Price Action contributors
# SPDX-License-Identifier: AGPL-3.0-only

"""Offline price geometry. Costs are full round trips in price units."""
import argparse
import json
import re
from decimal import Context, Decimal, InvalidOperation, ROUND_HALF_EVEN
from fractions import Fraction


def number(text):
    # Bound both coefficient size and exponent before building integer ratios.
    if len(text) <= 128 and re.fullmatch(r"[+-]?(?:[0-9]+\.?[0-9]*|\.[0-9]+)(?:[eE][+-]?[0-9]+)?", text):
        try:
            value = Decimal(text)
            if abs(value.as_tuple().exponent) <= 1000:
                return Fraction(value)
        except InvalidOperation:
            pass
    raise argparse.ArgumentTypeError("需要有限十进制数（最多 128 字符，十进制指数绝对值不超过 1000）")


def render(value):
    # A reduced fraction terminates exactly when its denominator divides
    # a power of ten. Preserve all its digits, even on very large prices.
    rest = value.denominator
    for factor in (2, 5):
        while rest % factor == 0:
            rest //= factor
    precision = 34 if rest != 1 else len(str(abs(value.numerator))) + value.denominator.bit_length()
    context = Context(prec=precision, rounding=ROUND_HALF_EVEN)
    return format(context.divide(Decimal(value.numerator), Decimal(value.denominator)), "f")


def space(side, entry, stop, target, cost, loss_cost=None):
    direction = {"long": 1, "short": -1}[side]
    reward = direction * (target - entry)
    risk = direction * (entry - stop)
    if reward <= 0 or risk <= 0:
        raise ValueError("多头须保护价 < 入场价 < 目标价，空头相反")
    if loss_cost is None:
        loss_cost = cost
    if min(cost, loss_cost) < 0:
        raise ValueError("往返成本不能为负")
    reward -= cost
    risk += loss_cost
    return dict(net_reward=reward, net_risk=risk, net_space_ratio=reward / risk)


def pullback(start, end, current):
    if start == end:
        raise ValueError("推进起点与终点不能相同")
    return dict(pullback_ratio=(end - current) / (end - start))


def midpoint(low, high):
    if low >= high:
        raise ValueError("区间下沿须低于上沿")
    return dict(midpoint=(low + high) / 2)


def change(base, price):
    if base == 0:
        raise ValueError("基准价不能为零")
    return dict(change_pct=(price - base) * 100 / abs(base))


def candle(opening, high, low, close):
    if high <= low or not low <= min(opening, close) <= max(opening, close) <= high:
        raise ValueError("OHLC 须满足高点高于低点且开收在范围内")
    span = high - low
    return dict(upper_wick_ratio=(high - max(opening, close)) / span,
                body_ratio=abs(opening - close) / span,
                lower_wick_ratio=(min(opening, close) - low) / span)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(required=True)
    for function, names in ((space, "entry stop target cost"), (pullback, "start end current"),
                            (midpoint, "low high"), (change, "base price"),
                            (candle, "opening high low close")):
        cmd = commands.add_parser(function.__name__)
        cmd.set_defaults(function=function)
        if function is space:
            cmd.add_argument("side", choices=("long", "short"))
            cmd.add_argument("--loss-cost", type=number, help="亏损路径往返成本，默认同 cost")
        for name in names.split():
            cmd.add_argument(name, type=number, metavar="OPEN" if name == "opening" else name.upper())
    args = vars(parser.parse_args())
    function = args.pop("function")
    try:
        result = function(**args)
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps({k: render(v) for k, v in result.items()}))


if __name__ == "__main__":
    main()
