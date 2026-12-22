<!-- SPDX-FileCopyrightText: 2026 Panda Price Action contributors -->
<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

![Panda Price Action](assets/banner.svg)

<p align="center"><a href="README.md">English</a>　 /　 <b>简体中文</b></p>

<p align="center"><strong>用 Codex 逐根复盘 K 线，比较不同形态，只用当时能看到的证据做判断。</strong></p>

<p align="center"><a href="https://github.com/Zixuan-Ding/panda-price-action/releases/tag/v0.5.0">v0.5.0</a>　·　中文 Codex 技能　·　Python 3.10+　·　<a href="CHANGELOG.md">更新日志</a></p>

![7 套策略、28 条检查路径、5 个离线工具、74 项单元测试](assets/facts.zh-CN.svg)

**v0.5.0 新增** · [接着上一张图复盘](knowledge/updates.md)，分开比较同一截点的不同后续。动能输入有缺项时，可以查看可能的分数范围。

## 只看到第 36 根 K 线，你会怎么判断？

原计划的参考价是 99，第二次向上尝试确认时已经到了 103。上方阻力仍是 104，防守位仍是 96。无论哪种退出情形，往返成本都按 0.2 计算，净空间比就从 **1.50 降到 0.11**。

![第 30 根贴近均线，第 32 根首次越界，第 34 根重试失败，第 36 根空间不足](assets/workflow.zh-CN.svg)

**这次跳过。** 形态依然成立，但剩余空间已低于原定门槛。[查看完整案例](knowledge/cases.md)

## 安装与自检

下载 [v0.5.0 安装包和校验文件](https://github.com/Zixuan-Ding/panda-price-action/releases/tag/v0.5.0)，将两个文件放在同一目录。以下是 macOS 的校验和解压命令。建议使用 Python 3.10 或更高版本，Windows 下可用 `py -3` 运行 Python 命令。

```sh
shasum -a 256 -c panda-price-action-0.5.0.zip.sha256 &&
unzip panda-price-action-0.5.0.zip &&
cd panda-price-action &&
python3 -I -B scripts/verify.py
```

校验通过后再解压。自检应显示版本 `0.5.0`、`"ok": true`、5 个工具和 28 条路径。自检覆盖核心文件，下载包的完整性另由 SHA-256 核对。

将整个文件夹放到 `~/.codex/skills/panda-price-action/`，确保打开后能直接看到 [SKILL.md](SKILL.md)。升级前先备份本地修改，整目录替换，避免新旧文件混装。

## 在 Codex 里复盘

> 用 $panda-price-action 复盘到图中标记的这根 K 线。哪些证据支持 M5，哪些支持 M6？什么情况会推翻各自的判断？看不清的价格保留未知。

![读图截点、核对证据、策略分流、计算空间、复盘结论](assets/process.zh-CN.svg)

做盲测时，先裁掉截点之后的 K 线。如果后续走势已经可见，就按事后复盘处理。[查看跨策略辨析指南](knowledge/routing.md)

### 多了一根 K 线，原判断还成立吗？

> 沿用上一张图的区间 44–52，只看截点之后新收盘的 K 线。哪些证据变了？原计划还成立吗？下一根要验证什么？

以另一组[合成案例](tests/acceptance.md)为例，第 6 根收在 55，原计划要等回试守住后再突破。第 7 根收在 50，回到区间内，原计划作废。即使第 8 根再次上涨，也只能另开观察，不能恢复旧计划。

## 复现第 36 根的判断

在项目根目录运行下面两条命令。第一条计算净空间比，第二条检查已人工填写 `net_space` 的示例。

```sh
python3 scripts/metrics.py space long 103 96 104 0.2
python3 scripts/review.py check assets/case.json
```

| 净空间 | 净风险 | 净空间比 | 第 36 根的检查结果 |
|---:|---:|---:|---|
| 0.8 | 7.2 | ≈ 0.1111 | 跳过 |

处理自己的记录时，先把计算结果与预设门槛比较，再手动填写标记。计算器不会自动修改标注。[输入手册](scripts/usage.md)

## 五个离线工具

全部使用 Python 标准库，运行脚本无需行情服务、账号或 API 密钥。

| 工具 | 用途 |
|---|---|
| `metrics.py` | 计算净空间、回撤、中线、变化幅度和 K 线比例 |
| `review.py` | 用人工标注核对策略路径 |
| `bars.py` | 标注孤立点、内外包和几何缺口 |
| `momentum.py` | 结合市场背景解读动能分数 |
| `check_replay.py` | 检查每条观察最早何时可知 |

**检索**　用 `python3 scripts/review.py find "W 底"` 可以找到 M7 双底。多个关键词可以分布在同一章节的不同行。

**动能缺项**　复制一份[动能示例](assets/momentum.json)，把 `overlap` 改成 `null`。此时“合计”暂计 5 分，“可能范围”为 5–8 分，“可能分档”包括一般和强，所以“分档”仍是待核实。

<details>
<summary>展开更多命令与测试</summary>

```sh
python3 scripts/review.py show M3
python3 scripts/review.py find "W 底"
python3 scripts/review.py find 假破 再确认
python3 scripts/bars.py assets/bars.csv --bounds 40 50
python3 scripts/momentum.py assets/momentum.json
python3 scripts/check_replay.py assets/replay.json
python3 -I -B -m unittest discover -s tests -q
```

动能示例得 8 分，但仍处于区间。时间检查通过只代表三条记录自洽。

</details>

## 验证了什么？

[v0.5.0 行为验收](tests/acceptance.md)使用 9 张合成图和 1 道文字题。三组会话均通过 10 道题。两组启用 Skill 的会话在首轮都提前指出了 1–2 根内快速回归会使计划失效，对照组没有提前说明。每组只跑了一次，只有一个模型做了同模型对照，无法据此推断真实图表上的准确率提升。

74 项单元测试检查程序行为，包含 28 条路径的固定步骤序列。运行测试不会重新评估模型回答。

## 策略导航

|研究问题|规则|路径数|
|---|---|---:|
|单段回调后，第一次还是再一次尝试|[M1 简单回调](strategies/M1.md)|3|
|多段调整后，边缘反转还是向外延续|[M2 复杂回调](strategies/M2.md)|3|
|水平平衡被试探，何时能说回到区间|[M3 区间假破](strategies/M3.md)|6|
|顺势整理突破，是否等到回试|[M4 水平突破](strategies/M4.md)|2|
|反转的是局部调整吗|[M5 顺势楔形](strategies/M5.md)|3|
|母趋势本身是否出现末段证据|[M6 逆势楔形](strategies/M6.md)|3|
|同级二次测试如何确认|[M7 双底与镜像](strategies/M7.md)|4|
|选哪个周期、哪种确认与保护|[M8 执行框架](strategies/M8.md)|4|

## 随包知识与验证

- **读图**　[市场结构和趋势生命周期](knowledge/structure.md) · [蜡烛、通道相关形态与突破](knowledge/patterns.md) · [动能评分、均线、MACD 和布林带](knowledge/momentum.md)
- **对照**　[SMC、ICT 与威科夫量价](knowledge/flow.md) · [缠论、波浪、谐波](knowledge/alternative.md) · [执行、风险与交易心理](knowledge/management.md)
- **研究**　[三组对照实验与失败代理](backtesting/comparisons.md) · [历史验证与账户约束](backtesting/protocol.md)

<details>
<summary>从候选版升级</summary>

- M4 新增失效条件。用 `python3 scripts/review.py template M4 回试` 或 `python3 scripts/review.py template M4 直接` 重新生成模板，按[手册](scripts/usage.md)迁移。保留原记录与版本，避免覆盖旧结论。
- M3 再确认只接受下一根。若剩余时间不足以完成所有步骤，检查器会提前判为到期。见[跨策略案例](knowledge/cases.md)。

</details>

## 方法边界与项目声明

这是以个人研读和价格行为研究为基础的独立实现。名称不表示与任何讲师、课程机构、交易平台或品牌存在隶属、授权或背书关系。内容采用重新组织的研究说明、独立程序和合成数据，不附原课程、字幕、截图或第三方指标源码。文中术语用于识别分析框架，不声明拥有基础交易方法。

Markdown 保留需要结合图表判断的分支。策略检查读取人工标注，使用文档中的确定性代理，无法替人判断全部市场背景。程序不连接交易所，不提交订单，不提供完整账户回测引擎或收益承诺。示例仅用于研究和测试。

## 许可与复用

© 2026 Panda Price Action contributors。本项目按文件用途分别授权，每个文件依所属分区适用对应的许可。两区均允许在遵守条款的前提下商用。

|内容|适用许可|
|---|---|
|技能指令、Python 工具、测试、配置、合成输入和 [M1](rules/M1.json) 至 [M8](rules/M8.json) 的机器规则|[GNU AGPL 第 3 版，仅此版本](LICENSE)|
|README、知识章节、策略说明、研究协议、工具手册和项目说明文字|[CC BY-SA 4.0 国际版](LICENSE-DOCS)|

例如，[M3 的解释](strategies/M3.md)可以按文档许可改编，[M3 的程序规则](rules/M3.json)按软件许可提供。修改后通过网络向用户提供程序交互时，留意 AGPL 第 13 条。分享文档时保留署名、许可与修改说明。详见 [NOTICE.md](NOTICE.md) 中的文件范围和可复制示例。

本项目不主张对通用价格行为方法、数学关系或第三方品牌的排他权利。介绍自己的分支时，请清楚区分来源与维护者，见[品牌使用说明](TRADEMARK.md)。

---

<p align="center"><a href="https://github.com/Zixuan-Ding"><img src="assets/footer.svg" alt="Voidling" width="100%"></a></p>
