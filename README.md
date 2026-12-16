# Panda Price Action · 熊猫价格行为研究

<!-- SPDX-FileCopyrightText: 2026 Panda Price Action contributors -->
<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

**独立、非官方的中文 Codex Skill**，用于把逐 K 复盘里的观察、假设和可验证条件分开。原理和示例可直接阅读。四个离线工具只用 Python 标准库。无需课程库、账号、行情服务或 API 密钥。

版本 **0.1.0** ｜ 7 套策略 · 1 个跨周期执行框架 · 28 条可检查路径

[软件 AGPL-3.0-only](LICENSE) · [文档 CC BY-SA 4.0](LICENSE-DOCS) · [署名与分区](NOTICE.md) · [品牌使用](TRADEMARK.md) · [安全与隐私](SECURITY.md)

## 一分钟看懂

一段上升趋势回调后出现两次向上尝试。第二次确认时价格已从 99 走到 103，最近压力仍是 104，防守位仍是 96。若每个退出情形都要付出 0.2 的成本，原先设想的净空间比 1.5 只剩约 0.11。形态可以成立，计划仍应按原门槛跳过。[完整案例](knowledge/cases.md)

在此目录运行以下命令，第一条用合成标注复查同类问题。建议 Python 3.10+，Windows 可用 py -3。

```sh
python3 scripts/review.py check assets/case.json
python3 scripts/review.py show M3
python3 scripts/review.py find 二次尝试
python3 scripts/bars.py assets/bars.csv --bounds 40 50
python3 scripts/momentum.py assets/momentum.json
python3 scripts/check_replay.py assets/replay.json
python3 -I -B -m unittest discover -s tests -q
```

第一条应返回“跳过”，动能示例得 8 分但处于区间。时间检查通过只代表三条记录自洽。详见[填写自己的复盘记录](scripts/usage.md)。

## 从候选版升级

- [下载 v0.1.0](https://github.com/Zixuan-Ding/panda-price-action/releases/tag/v0.1.0) 的 ZIP 和同名校验文件，在下载目录执行 `shasum -a 256 -c panda-price-action-0.1.0.zip.sha256`，确认通过后解压。
- M4 新增失效条件。用 `python3 scripts/review.py template M4 回试` 或 `python3 scripts/review.py template M4 直接` 重新生成模板，按[手册](scripts/usage.md)迁移。保留原记录与版本，避免覆盖旧结论。
- M3 再确认只接受下一根。若剩余时间不足以完成所有步骤，检查器会提前判为到期。见[跨策略案例](knowledge/cases.md)。

## 安装和使用

将包含 [SKILL.md](SKILL.md) 的目录命名为 `panda-price-action`，放入 Codex 的个人技能目录，例如 `~/.codex/skills/panda-price-action/`。保持子目录完整。若 ZIP 解压后已有同名外层文件夹，无需再套一层。已有同名安装时先比对本地修改。也可直接阅读文档或单独运行命令，不需要安装软件包。

示例请求

> 用 $panda-price-action 复盘这张图。只看到右侧标记为止。分别说清母趋势、调整段和防守位。比较 M5 与 M6，哪条证据会使当前判断作废？

> 用 $panda-price-action 检查一次区间收回。先说是影线、快速回收还是回试失守，再说明第一次可以知道的时间。没有账户信息时保留未知。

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
