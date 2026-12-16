# 安全与隐私

<!-- SPDX-FileCopyrightText: 2026 Panda Price Action contributors -->
<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

发现安全漏洞或疑似泄露，请通过 [GitHub 私密漏洞报告](https://github.com/Zixuan-Ding/panda-price-action/security/advisories/new) 提供版本、受影响的文件、复现步骤及合成输入。请勿在公开 Issue、提交或截图里粘贴敏感内容。若凭据已暴露，请先在签发方撤销或轮换，再报告位置，不要转发原值。

## 本地复盘

四个工具均可离线运行，无需任何账号、密钥或联网授权。把自己的记录、行情、图表和账户信息保存在仓库之外。分享复现样例时只保留最少的合成数据，检查报错中的本机路径。

## 提交与发布前

- 用 `git status --short` 和 `git diff --cached` 逐项核对文件、内容和署名邮箱。忽略规则无法保护已跟踪的文件。
- 检查拟公开的每次提交、标签及发布附件。不要上传课程原文、截图、字幕、个人记录、凭据或本地配置。
- 从干净的版本标签打包，保留两份许可、署名和品牌说明。在解压后的目录运行 README 的测试与示例，并核对 ZIP 的 SHA-256。
