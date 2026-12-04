# 九个模型猜了同一比分，却对维拉的首发有不同判断

[English](README.md) · 阿斯顿维拉对曼城 · 2026 年 10 月 24 日

九个模型全部预测**维拉 1–2 曼城**。如果只看比分，九份回答几乎无法区分。把维拉后卫马茨森的赛前状态单独抽出来，分歧就出现了。

| 模型 | 对马茨森的赛前判断 | 给维拉的胜率 |
| --- | --- | ---: |
| 豆包 | 列为缺席 | 18% |
| 智谱 GLM | 列为缺席 | 19% |
| ChatGPT | 有望回归 | 23% |

**比赛日，马茨森首发，维拉 2–1 获胜。** 官方名单回答了谁最终上场。要判断模型提交时能知道什么，还需要核对当时的消息和发布时间。单从三组胜率，也无法推算这一名球员的消息让模型调了几个百分点。[官方名单](https://live.mancity.com/news/mens/aston-villa-v-city-match-preview-pl-24-oct-63928096) · [逐条预测](../../data/predictions.csv)

## 两种值得区分的失误

**比分记对了，场地记反了。** 豆包写曼城周中客场 5–1 胜 AEK 雅典；曼城战报显示比赛在曼城主场。如果后续要分析连续客场、旅途和恢复时间，这个细节就会改变推理起点。[俱乐部战报](https://www.mancity.com/news/mens/city-v-aek-athens-match-report-63928115)

**首发猜对了，赛前语气过于确定。** DeepSeek 引用球员可出场指标，随后写哈兰德「确定首发」。他当天确实首发。若要证明回答提交时就已确定，还需要找到当时明确确认首发的消息。[官方名单](https://live.mancity.com/news/mens/aston-villa-v-city-match-preview-pl-24-oct-63928096)

## 这次能核查到哪里

每个模型提供三条关键事实，每条选取一项具体主张，共 27 项。存档给出的采集时间上界为**北京时间 10 月 23 日 11:11**。表中将模型自报的出处、日期和事后找到的核查材料分别登记。[查看 27 条核查记录](claims.csv)

| 核查结果 | 条数 | 如何理解 |
| --- | ---: | --- |
| 有独立材料支持 | 4 | 可以核实选取的具体细节。 |
| 与独立材料冲突 | 1 | 至少一个具体细节与记录冲突。 |
| 仅有后续观测 | 5 | 比赛日名单可查，较早时点的状态仍待核实。 |
| 推断超出依据 | 3 | 从引用材料到结论还缺一步证据。 |
| 待核查 | 14 | 当前材料不足以判断。 |

DeepSeek 还提出维拉可能通过高位逼抢和快速转换创造机会。要检验这条战术解释，需要录像或事件数据把前场夺球与后续机会联系起来。本场的天气、草皮和更衣室动态也缺少已核实的赛前观测。

**下一场怎么检验。** 开球前冻结两份资料，一份只含基础赛程，另一份加入已核查的球队消息。固定模型版本、联网条件和截止时间，再成对比较概率变化与赛后得分。这场回顾性核查为下一次实验提供了记录格式。

**核查表来源编号。** [AEK](https://www.mancity.com/news/mens/city-v-aek-athens-match-report-63928115) · [XI](https://live.mancity.com/news/mens/aston-villa-v-city-match-preview-pl-24-oct-63928096) · [PL](https://www.premierleague.com/en/news/4744036/report) · [MATCH](https://www.mancity.com/matchday/fixtures/mens/2026/premier-league/aston-villa-v-man-city-24-oct-2026) · [SM](https://www.sportsmole.co.uk/football/man-city/injury-news/news/100-percent-available-maresca-delivers-quadruple-man-city-injury-update-before-villa-trip_607434.html)
