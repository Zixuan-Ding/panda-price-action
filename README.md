<!-- SPDX-FileCopyrightText: 2026 Panda Price Action contributors -->
<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

![Panda Price Action](assets/banner.svg)

<p align="center"><b>English</b>　 /　 <a href="README.zh-CN.md">简体中文</a></p>

<p align="center"><strong>A Codex skill for reading price action, comparing setups, and reviewing charts without looking ahead.</strong></p>

<p align="center"><a href="https://github.com/Zixuan-Ding/panda-price-action/releases/tag/v0.3.0">v0.3.0</a>　·　Chinese Codex skill　·　Python 3.10+　·　<a href="CHANGELOG.md">Changelog</a></p>

![7 strategies, 28 rule paths, 5 offline tools, 63 unit tests](assets/facts.svg)

## What could you tell at bar 36?

The second attempt confirms at 103. The original plan assumed 99. Resistance is still at 104 and the protective level is still 96. With a round-trip cost of 0.2 on either exit, the reward-to-risk ratio falls from **1.50 to 0.11**.

![Bar 30 touches EMA20, bar 32 breaks out, the retry fails at 34 and there is too little room at 36](assets/workflow.svg)

**Skip this setup.** The pattern still fits, but the remaining room falls short of the original threshold. [Read the case](knowledge/cases.md).

## Get started

Download the [v0.3.0 ZIP and checksum](https://github.com/Zixuan-Ding/panda-price-action/releases/tag/v0.3.0). Save both in the same folder. Use these commands on macOS to verify and extract the archive. Python 3.10+ is recommended. On Windows, use `py -3` for Python commands.

```sh
shasum -a 256 -c panda-price-action-0.3.0.zip.sha256 &&
unzip panda-price-action-0.3.0.zip &&
cd panda-price-action &&
python3 -I -B scripts/verify.py
```

Only extract the archive after the checksum passes. Look for version `0.3.0`, `"ok": true`, five tools and 28 paths. The self-check covers core files. The archive checksum covers the download.

Copy the entire folder to `~/.codex/skills/panda-price-action/` with [SKILL.md](SKILL.md) directly inside. Back up any local edits and replace the previous folder as a unit. The skill, reference material and tool output are primarily in Chinese.

## Review a chart in Codex

> Use $panda-price-action to review this chart through the marked candle. Which observations support M5 or M6? What would rule each one out? Leave any unreadable prices unknown.

![Read chart, check evidence, select a path, measure room and review the conclusion](assets/process.svg)

For a blind review, crop out later candles before sharing the chart. If the future is already visible, treat the exercise as a retrospective. See the [strategy comparison guide](knowledge/routing.md).

## Reproduce the example

Run both commands from the project root. The first computes the ratio. The second checks a sample with a manually supplied `net_space` flag.

```sh
python3 scripts/metrics.py space long 103 96 104 0.2
python3 scripts/review.py check assets/case.json
```

| Net reward | Net risk | Ratio | Decision at bar 36 |
|---:|---:|---:|---|
| 0.8 | 7.2 | ≈ 0.1111 | 跳过 (skip) |

Compare the ratio with your own predefined threshold before setting the flag. The calculator leaves your annotations untouched. [Input guide](scripts/usage.md)

## Five offline tools

All five use only the Python standard library. No market feed, account or API key is required to run them.

| Tool | What to check |
|---|---|
| `metrics.py` | Calculate net room, retracement, midpoint, change and candle proportions |
| `review.py` | Compare manual annotations with a rule path |
| `bars.py` | Label pivots, inside bars and gaps |
| `momentum.py` | Read the score alongside the market context |
| `check_replay.py` | Check when each observation became available |

<details>
<summary>More commands and tests</summary>

```sh
python3 scripts/review.py show M3
python3 scripts/review.py find 假破 再确认
python3 scripts/bars.py assets/bars.csv --bounds 40 50
python3 scripts/momentum.py assets/momentum.json
python3 scripts/check_replay.py assets/replay.json
python3 -I -B -m unittest discover -s tests -q
```

The momentum sample scores 8 in a range. Passing the replay check only confirms internal consistency across three records.

</details>

## What the tests cover

The [behavior checks](tests/acceptance.md) use synthetic charts. The baseline and both skill runs each met all six criteria in the first set. One skill session also identified the expected paths for five more charts without a control group. These checks cannot establish an accuracy gain or predict performance on real screenshots.

The 63 unit tests cover the software, including fixed sequences for 28 paths. They do not rerun the model evaluations.

## Seven strategies, one framework and 28 paths

| Module | Question | Paths |
|---|---|---:|
| [M1 · Simple pullback](strategies/M1.md) | First attempt or retry? | 3 |
| [M2 · Complex pullback](strategies/M2.md) | Reversal at the edge or continuation? | 3 |
| [M3 · Failed breakout](strategies/M3.md) | When is a return to the range confirmed? | 6 |
| [M4 · Horizontal breakout](strategies/M4.md) | Wait for a retest? | 2 |
| [M5 · With-trend wedge](strategies/M5.md) | Is the correction reversing? | 3 |
| [M6 · Countertrend wedge](strategies/M6.md) | Is the parent trend ending? | 3 |
| [M7 · Double bottom and mirror](strategies/M7.md) | What confirms a second test? | 4 |
| [M8 · Execution framework](strategies/M8.md) | Which timeframe, confirmation and protection fit? | 4 |

## Reference library

- **Charts** · [Structure](knowledge/structure.md) · [Patterns](knowledge/patterns.md) · [Momentum](knowledge/momentum.md)
- **Comparisons** · [SMC, ICT and Wyckoff](knowledge/flow.md) · [Alternative frameworks](knowledge/alternative.md) · [Risk and psychology](knowledge/management.md)
- **Research** · [Controlled comparisons](backtesting/comparisons.md) · [Historical validation](backtesting/protocol.md)

<details>
<summary>Upgrading from a release candidate</summary>

M4 adds invalidation conditions. Regenerate templates with `python3 scripts/review.py template M4 回试` or `python3 scripts/review.py template M4 直接`. Follow the [migration guide](scripts/usage.md) and keep versioned originals. M3 only accepts reconfirmation on the next bar. The checker can expire a path early if the remaining steps no longer fit the deadline. See [cases](knowledge/cases.md).

</details>

## Scope and limitations

This independent, unofficial research project has no affiliation with or endorsement from instructors, course providers, platforms or brands. It uses original explanations, independent code and synthetic data. It includes no course materials, subtitles, screenshots or third-party indicator source code.

The checks use deterministic rules and manual annotations. Chart context still requires judgment. The tools do not connect to exchanges, place orders, provide full account backtests or promise returns. Examples are for research and testing only.

## Licensing and reuse

© 2026 Panda Price Action contributors. Each file belongs to one partition. Both allow commercial use subject to their terms.

| Material | License |
|---|---|
| Skill instructions, Python, tests, configuration, synthetic inputs and [M1](rules/M1.json) through [M8](rules/M8.json) rules | [AGPL-3.0-only](LICENSE) |
| README, research notes, strategy explanations, protocols and manuals | [CC BY-SA 4.0](LICENSE-DOCS) |

Compare the [M3 explanation](strategies/M3.md) with its [machine rules](rules/M3.json). See AGPL section 13 for modified software offered over a network. Retain attribution, license and change notices when sharing documentation. See [attribution](NOTICE.md), [brand guidance](TRADEMARK.md) and [security](SECURITY.md). No exclusive rights are claimed over general methods, mathematical relationships or third-party brands.

---

<p align="center"><a href="https://github.com/Zixuan-Ding"><img src="assets/footer.svg" alt="Voidling" width="100%"></a></p>
