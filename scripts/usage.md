# 离线命令与输入

<!-- SPDX-FileCopyrightText: 2026 Panda Price Action contributors -->
<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

以下命令从包含 SKILL.md 的目录运行。建议 Python 3.10+。Windows 可将 python3 换成 py -3。输入用 UTF-8。查看策略 Markdown 就能手工完成相同复盘。

```sh
python3 scripts/review.py list
python3 scripts/review.py show M3
python3 scripts/review.py find 逆向重试
python3 scripts/review.py template M4 回试
python3 scripts/review.py check assets/case.json
python3 scripts/momentum.py assets/momentum.json
python3 scripts/check_replay.py assets/replay.json
```

## 策略检查

`list` 枚举所有分支，`show` 查看一张卡的规则，`find` 在同一文档内跨行查找全部关键词，例如 `find 假破 再确认`。每份文档给出代表性命中、行号及别名或相关词提示。相关词只用于检索，不保证概念等价。需完整定义时打开原文。用 `template` 生成空输入，将其保存为自己的 JSON 文件，再填写下列字段。不要修改示例。检查器从独立的 rules/M1.json 至 rules/M8.json 读取机器条件。find 同时检索策略说明和 JSON。步骤按可知时间排列，不要将这些数据文件遗漏在安装目录之外。

|字段|填写方法|
|---|---|
|model、path|M1 到 M8 及一个路径名。一次只检查一个假设，方向由标注者归一为顺向或逆向|
|through、deadline|同一基础时间轴上，当前可见末端与事先冻结的最迟确认序号，非负整数。截止根可完成最后一步。更晚截点不应重算此前已定的决定|
|context、invalid|模板中的每个条件都保留。true 为看到该事实，false 为已核实不成立，null 为未知。失效条件一旦出现不回滚。背景针对候选发生当时，不能借后来条件补齐|
|steps|按 show 给出的路径前缀，逐项填入 [条件名, 首次可知序号]。不清楚时停在上一步。条件发生在过去、现在才确认，填写现在。未发生的未来步骤不要填|
|net_space|扣除往返成本后到最近阻碍的空间是否满足预先门槛|
|eligible|余额、最小数量、费币及风控规则是否允许该模拟|
|conflict|是否有同根先后不明、不同层级相互否决或无法解决的证据冲突|

结果会同时列出未知、已失效、背景不符和待观察。优先处理失效、背景否决和歧义。随后核对有效期、步骤顺序、空间、资格及缺项。已知否决可与未知并存。只有所有检查齐备才返回“候选”，预挂分支的候选只代表可以研究挂单，不表示已经触及或成交。空模板须先填时间，布尔值用 JSON 的 true、false、null。

**迁移 M4**。从 0.1.0-rc.2 升级时，旧模板缺少 `invalid` 下的 `回试等待中快速回归`。直接路径填 false。回试路径若在外侧收盘后 1–2 根内无跟随并收回内部，填 true，原等待作废。已核实未发生填 false，无法核实填 null。不可因 M4 作废就自动确认 M3。

**严格代理**。同根发生多个需要顺序的动作标歧义。原本可以同根确认的复合动作，例如刺穿并收回，使用组合标签。M1/SB 的三次动作必须分根，两次越界序号差为 2–4。M3 再确认只接受影线收回后的下一根。M3 快速回归只给外侧收盘后的两根。若每个剩余步骤各占一根仍无法赶上截止根，立即到期。同根歧义优先于到期。其余形态、趋势与区域由人标注。脚本不会从 OHLC 自动画线，不能验证人工填写的布尔值或隐藏的未来数据。

## 动能与时序

[动能示例](../assets/momentum.json) 字段按[动能说明](../knowledge/momentum.md)填写。JSON 中同名字段不得重复。缺项为 null，分数暂算。背景否决独立生效。不要把“强”直接映射到下单。

[时序示例](../assets/replay.json) 的 through 是已完成的最后一根。records 非空，每项含唯一 id、非空说明 basis、reason、状态 status 和四个时间。event 为候选发生，known 为证据齐备，decision 为收盘决定，fill 为后续模拟成交。使用同一基础时间轴的非负整数。

- pending 的 known 可以未知，decision 和 fill 必须为空。
- skipped、missed、invalidated、rejected、ambiguous 均要有判断依据和决定，fill 为空。歧义表示不宣称确切成交。
- filled 要求 event ≤ known ≤ decision < fill ≤ through。仅覆盖收盘后决定、后续 K 线成交的模型，不用于原先已挂订单或盘中成交。
- 检查器退出码 0 仅表示时间自洽，1 表示冲突，2 表示文件解析错误。形态检查返回“跳过”等正常研究状态也会退出 0。请读取实际状态。

## OHLC 预标注

`python3 scripts/bars.py assets/bars.csv --bounds 40 50` 读取升序、连续、全部收完的同周期数据。价格和边界按十进制精确比较。只接收表头 open,high,low,close 四列。调用方先处理时间、缺失与去重。序号从 0 开始。可选的下沿和上沿必须在第一行之前已知，切勿从整份文件的最高最低价反推。相邻高低完全相等时不算严格突破或严格包含。

- inside、outside、IOI、OIO、OO 只比较范围。isolated_high / isolated_low 记录中央线 event 及右邻完成时 known。用最后一根做候选时不能得到右侧确认。
- up_gap_candidate、down_gap_candidate 只标首尾价格之间的空隙。另核实中间线是否强势位移。
- close_above / close_below 标当前收在外侧的每一根，不等同于新机会。upper_wick_return / lower_wick_return 要求刺穿并收在内部。two_sides 优先表示同时穿两侧，on_boundary 表示等于边界。示例第 2 根上刺收回，第 4 根收在上方，第 4 根虽有更高的高点，但低点低于第 5 根，不能标成严格孤立高点。
- 程序没有从几何形状自动生成主趋势、供需区、成交或胜率。请将能确认的事实和无法核对的项目分别填入复盘。

## 价格几何

以下参数依次为十进制数，同一品种、单位与价格口径。返回 JSON 字符串数值，内部用分数计算，有限小数完整保留，循环小数取 34 位有效数字（半偶舍入）。输入最多 128 字符，解析后的十进制指数绝对值不超过 1000。输入不合法或分母为零退出 2。

|在 python3 scripts/metrics.py 后追加|含义与预期|
|---|---|
|`space long 103 96 104 0.2`|方向、参考价、保护价、最近阻碍、盈利情形完整往返成本。净空间 0.8，净风险 7.2，净空间比约 0.1111|
|`space short 100 104 94 0.3 --loss-cost 0.5`|空头示例。亏损情形另计往返成本 0.5，净空间比为 5.7 ÷ 4.5|
|`pullback 100 120 115`|推进起点、终点、当前价。回撤 0.25，反向推进同理。超过起点可大于 1，创新极值可为负|
|`midpoint 40 50`|下沿、上沿，区间中线 45|
|`change 80 84`|基准价、当前价。相对基准绝对值的有符号变化，change_pct 为 5，即 5%|
|`candle 43 50 40 48`|开、高、低、收。上影、实体、下影分别占全幅 0.2、0.5、0.3|

净空间比 = （到阻碍距离 − 盈利情形成本）÷（到保护距离 + 亏损情形成本）。成本换算为每单位价格差，默认两种情形相同。未给成本时先询问或保留公式。结果可为负。按用户事先给出的门槛再填写 net_space，工具不会自动修改标注。不能据此证明成交。

## 检查安装

在安装根目录运行 `python3 -I -B scripts/verify.py`。成功退出 0，返回版本、五项分析工具、路径总数和 ok。失败退出 1 时先检查目录是否混装，保留本地修改。检查覆盖清单内的核心文件，忽略换行差异。首页、美术、测试、自检脚本本身和额外文件不参与摘要。它只帮助发现缺失或版本差异，不能认证发布者身份。

维护时先审阅变更、运行测试并核对文件清单，再用输出的 sha256 更新 verify.py 中的 EXPECTED，重新验收。不要在安装副本上修改预期摘要来消除错误。
