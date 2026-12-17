<!-- SPDX-FileCopyrightText: 2026 Panda Price Action contributors -->
<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Changelog · 更新日志

## v0.3.0

- Review only what was visible at the cutoff. Record missing evidence and compare competing explanations with the [routing guide](knowledge/routing.md).
- Search across lines with multiple keywords. Use `metrics.py` for five price calculations and `verify.py` to check the local installation.
- See the [synthetic evaluation](tests/acceptance.md) and the fixed sequences for all 28 paths in [the test suite](tests/test_bundle.py).

新增截点读图规范、跨策略辨析、多关键词检索、价格计算和安装自检。升级前请备份旧目录，完整替换后在根目录执行 `python3 -I -B scripts/verify.py`。详见[中文版首页](README.zh-CN.md)。

## v0.1.0

First stable release with seven strategies, one execution framework and four offline tools. M3 limits reconfirmation to the next bar. M4 adds an invalidation condition.

首个正式版，含 7 套策略、一个执行框架和 4 个离线工具。从候选版升级需按[手册](scripts/usage.md)迁移 M4 模板。
