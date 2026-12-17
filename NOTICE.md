# Panda Price Action · 许可与署名

<!-- SPDX-FileCopyrightText: 2026 Panda Price Action contributors -->
<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

- **项目名称**　Panda Price Action（熊猫价格行为研究）
- **署名**　Panda Price Action contributors
- **版权声明**　Copyright © 2026 Panda Price Action contributors
- **当前版本**　0.3.0 · 2026-12-17

本项目对有权授权的原创内容按文件用途分别授权。署名采用项目贡献者的集体称谓，各贡献者依法享有的权利由其保留。以下说明便于使用，具体条款以两份随包许可全文为准。不同许可分别适用于各自材料，不能任选一种用于整个项目。

## 软件分区

适用 **AGPL-3.0-only**，即 GNU Affero General Public License 第 3 版，仅此版本。见[随包全文](LICENSE)或 [GNU 官方文本](https://www.gnu.org/licenses/agpl-3.0.html)。

- `SKILL.md` 为技能指令，`agents/openai.yaml` 为运行配置。
- `scripts/*.py`、`tests/*.py` 为程序和测试。
- `rules/M1.json` 至 `rules/M8.json` 为程序读取的规则。随包 `assets/` 中的四份 JSON、CSV 合成输入作为测试与演示材料归入软件分区。
- `.gitignore`、`.gitattributes` 为仓库配置。

保留适用的版权、许可和无担保声明。向他人传递程序时按 AGPL 提供许可副本，传递修改版时显著标明所作修改及相关日期，并履行相应的源码提供义务。提供非源码形式时遵循第 6 条。若修改了程序且修改版支持通过网络远程交互，第 13 条要求向所有这样交互的用户显著提供通过网络免费取得该版本对应源码的机会。仅提供一个无法取得所部署修改版本的上游链接并不能满足这一要求。

第 3 版全文末尾的通用示范措辞不改变本项目选定的 only 范围。运行时产生的输出仅在其内容构成受许可作品的情形下受 AGPL 约束。用户自行提供的行情和账户数据不会因检查文件的操作自动纳入本项目许可。

## 文档分区

适用 **CC-BY-SA-4.0**，即知识共享署名—相同方式共享 4.0 国际版。见[随包全文](LICENSE-DOCS)或 [Creative Commons 法律文本](https://creativecommons.org/licenses/by-sa/4.0/legalcode.en)。

- `README.md`、`NOTICE.md`、`TRADEMARK.md`、`SECURITY.md` 的项目原创说明文字。
- `knowledge/*.md`、`strategies/*.md`、`backtesting/*.md`、`tests/*.md` 及 `scripts/usage.md`。

对外分享时以适合媒介的方式保留已提供的创作者标识、版权和许可声明、免责信息、修改记录及合理可行的原材料链接。提供许可文本或链接。修改过的材料还应注明改动。分享改编作品时使用符合第 3(b) 条的相同要素许可或兼容许可。不得附加限制获许权利的法律条款或有效技术措施。

## 复用示例

**引用完整文档章节**。下面以未改动的离线副本为例。在线发布时，若已经提供对应来源网址，应在合理可行时保留原文链接。

> 《Panda Price Action · 熊猫价格行为研究》之《M3 · 水平区间内的假突破》，© 2026 Panda Price Action contributors。来源为 0.1.0 版 strategies/M3.md。原文未改动。按 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) 分享，按现状提供，无担保。

**改编文档**。保留上面的来源与署名，将“原文未改动”替换为真实改动说明，例如“调整了示例数值并新增一张示意图”。注明改编者与改编许可，同时保留先前已提供的修改记录。

**分发程序**。保留对应源码中的版权和 SPDX 标识，附带 LICENSE。对修改版明确标注修改者、日期和修改范围。若同时分发文档，保留 LICENSE-DOCS 和适用署名。上述示例不要求使用固定格式或额外宣传项目。

## 来源、边界与免责

本项目源于对价格行为、市场结构和交易研究方法的独立研读，使用自主组织的说明、程序和合成案例。项目名称及框架术语用于识别与讨论。项目与任何讲师、培训机构或交易平台均无官方隶属或背书关系。未附第三方课程原件、原文转写、课件截图或第三方指标源码。项目许可不代为授予任何第三方作品的权利。

两份许可正文按各自发布方的条款原样收录。项目标识适用[品牌说明](TRADEMARK.md)。以上许可不限制依法无须许可即可实施的用途。本项目在适用法律允许的范围内按现状提供，不保证准确性、适用性、成交或盈利。仅用于学习与研究。
