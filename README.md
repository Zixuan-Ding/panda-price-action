<!-- SPDX-FileCopyrightText: 2026 Panda Price Action contributors -->
<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

![Panda Price Action](assets/banner.svg)

<p align="center"><b>English</b>　 /　 <a href="README.zh-CN.md">简体中文</a></p>

<p align="center"><strong>Review a chart one candle at a time. Separate what you saw from what you assumed, then check the idea against the evidence available at that bar.</strong></p>

<p align="center"><sub>Chinese Codex skill　·　v0.1.0　·　Python 3.10+　·　AGPL-3.0-only / CC BY-SA 4.0</sub></p>

## Why skip a valid setup?

In the sample, the second attempt confirms at bar 36. The reference price is now 103 instead of the planned 99. Resistance is still at 104 and the protective level is 96. After a cost of 0.2 on either exit, the ratio falls from 1.5 to **0.11**. The pattern holds, but the remaining room falls short of the original requirement.

![Bar 30 to 36](assets/workflow.svg)

## Run the example

Download and extract [v0.1.0](https://github.com/Zixuan-Ding/panda-price-action/releases/tag/v0.1.0). From the project root, run the following command with Python 3.10 or later (recommended). On Windows, try `py -3`. All four tools use the standard library and work offline. No account or API key is required.

```sh
python3 scripts/review.py check assets/case.json
```

The sample encodes the room check as a manual annotation. The checker reads that flag and returns the following fields in Chinese.

```text
"截止": 36,
…
"状态": "跳过",
"说明": "到最近阻碍的净空间不足"
```

**Result** — Skip at bar 36. See the [worked example](knowledge/cases.md) and [input guide](scripts/usage.md). The skill, reference material and tool output are primarily in Chinese.

## Four offline tools

| Tool | What to check |
|---|---|
| `review.py` | Compare manual annotations with a rule path |
| `bars.py` | Inspect candles within a price range |
| `momentum.py` | Read the score alongside the market context |
| `check_replay.py` | Check when each observation became available |

<details>
<summary>More commands and tests</summary>

```sh
python3 scripts/review.py show M3
python3 scripts/review.py find 二次尝试
python3 scripts/bars.py assets/bars.csv --bounds 40 50
python3 scripts/momentum.py assets/momentum.json
python3 scripts/check_replay.py assets/replay.json
python3 -I -B -m unittest discover -s tests -q
```

The momentum sample scores 8 in a range. Passing the replay check only confirms internal consistency across three records.

</details>

## Use it in Codex

Place the folder containing [SKILL.md](SKILL.md) at `~/.codex/skills/panda-price-action/`. Keep the subdirectories intact and avoid nesting a second copy. Compare any local changes before replacing an installation. You can also read the material or run the scripts independently.

> Use $panda-price-action to review this chart up to the marker. Identify the parent trend, pullback and protective level. Compare M5 with M6. What would invalidate your reading?

> Use $panda-price-action to review a range reclaim. Distinguish a wick from a quick reclaim or a failed retest. When could you first tell? Leave missing account details unknown.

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

Download the [release ZIP and checksum](https://github.com/Zixuan-Ding/panda-price-action/releases/tag/v0.1.0). Run `shasum -a 256 -c panda-price-action-0.1.0.zip.sha256` before extracting.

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
