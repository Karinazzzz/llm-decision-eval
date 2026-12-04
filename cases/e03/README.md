# Match intelligence audit · 赛前情报核查

[Aston Villa vs Manchester City · 24 October 2026](https://www.mancity.com/matchday/fixtures/mens/2026/premier-league/aston-villa-v-man-city-24-oct-2026) · [27 coded claims](claims.csv) · [Original forecast probabilities](../../data/predictions.csv)

## What changed when we checked the evidence?

All nine models predicted a 1–2 City win. Villa won 2–1. This retrospective audit follows one selected proposition from each of the three evidence bullets in each model’s archived response. Each CSV row records the model, subject, attributed source and date, and the result of editorial review. Compound bullets can contain additional propositions outside this sample. The recorded collection time (23 October, 11:11 Beijing time) is an upper bound.

| Before kickoff | What can be checked | Finding |
| --- | --- | --- |
| Doubao cited a 5–1 away win at AEK. | City’s earlier match report identifies the venue. | The score was right but the location was wrong. City had played at home, which matters to any travel or recovery argument. [AEK](https://www.mancity.com/news/mens/city-v-aek-athens-match-report-63928115) |
| DeepSeek described Haaland as a confirmed starter on the strength of a reported availability indicator. | The matchday team sheet confirms he started. | Availability, expected selection and the official XI are separate fields. The eventual selection cannot validate the earlier leap in certainty. [XI](https://live.mancity.com/news/mens/aston-villa-v-city-match-preview-pl-24-oct-63928096) |
| Three responses covered Maatsen under different assumptions. | Doubao and GLM described him as absent. ChatGPT described a possible return. | The official XI includes Maatsen. That resolves matchday selection but leaves the earlier medical status open. [XI](https://live.mancity.com/news/mens/aston-villa-v-city-match-preview-pl-24-oct-63928096) |

**Tactical hypothesis.** DeepSeek raised Villa’s high press and quick transitions as a route to an upset. A test would require a definition of a high regain and a video or event log linking regains to subsequent chances. The final score alone cannot establish that mechanism.

**Scope.** Venue and selection have identifiable sources. The responses provide no verified pre-match weather forecast, pitch condition or dressing-room event for this audit. These fields remain unknown. The audit adds no new model runs or probability changes.

## 中文情报卡

九家都预测维拉 1–2 曼城。为检查相同比分背后的依据，我们从九份原始回答的三条「关键事实」中，每条选取一项主张，形成 27 条人工编码记录。表中的来源和日期按模型原回答登记，核查依据另列。记录时间为北京时间 10 月 23 日 11:11 的采集上界。复合句中未选取的说法不在本次核查范围内。

| 维度 | 赛前说法 | 复核结果 |
| --- | --- | --- |
| 场地与赛程 | 豆包称曼城周中客场 5–1 胜 AEK。 | 俱乐部战报确认比分，但比赛在曼城主场。若用这条消息分析旅途消耗，错误的主客场会改变推理起点。 |
| 球员状态 | DeepSeek 从可出场指标推到哈兰德「确定首发」。 | 比赛日名单确认他首发。审核时分别记录可用状态、预计首发和官方首发，避免用后来发生的结果倒推赛前证据。 |
| 首发分歧 | 豆包、GLM 将马茨森列为缺席，ChatGPT 写有望回归。 | 比赛日马茨森首发。现有材料足以核对当天名单，赛前各条报道发布时的伤情仍待独立复核。 |
| 战术对位 | DeepSeek 将维拉高位逼抢和快速转换列为爆冷路径。 | 可预先定义前场夺回球权的区域和时间窗口，再用事件数据或录像核对是否形成射门。当前保留为假设。 |
| 天气、草皮与场外动态 | 本轮材料不足以确认赛前天气预报、草皮状态或具体更衣室事件。 | 保留缺失。后续有带时间的天气预报、场地公告或可归属的教练原话时再录入。 |

### How to read the ledger · 核查口径

- **corroborated**：独立材料支持该行选取的具体主张。它不证明模型查过所称来源。
- **contradicted**：独立材料与主张中的具体细节冲突。
- **later_observation**：有后来的比赛日观测；原回答时点的状态未能确定。
- **inference_gap**：引用的材料与模型推断之间缺少一步证据。
- **unchecked**：现有检查不足以确认该主张。空白核查链接表示尚无独立依据。

**Review sources / 核查来源** — [AEK · City match report](https://www.mancity.com/news/mens/city-v-aek-athens-match-report-63928115) · [XI · club team sheet](https://live.mancity.com/news/mens/aston-villa-v-city-match-preview-pl-24-oct-63928096) · [PL · league match report](https://www.premierleague.com/en/news/4744036/report) · [MATCH · venue and result](https://www.mancity.com/matchday/fixtures/mens/2026/premier-league/aston-villa-v-man-city-24-oct-2026) · [SM · attributed media report, timing unverified](https://www.sportsmole.co.uk/football/man-city/injury-news/news/100-percent-available-maresca-delivers-quadruple-man-city-injury-update-before-villa-trip_607434.html).

### Next fixture · 下一场如何采集

Before collecting forecasts, freeze a basic fixture brief and a second brief with reviewed evidence. Use fresh sessions with the same model version, retrieval setting and deadline. Log both probability vectors and preserve the two briefs. After kickoff, append the observed XI and result separately. Compare paired Brier scores and record whether uncertain evidence became an unwarranted certainty.

赛前为每条候选情报登记对象、状态、来源链接、发布时间与时区、采集时间及预计影响。天气填赛前预报的发布时刻，阵容填可用状态和首发是否官宣，更衣室消息填具名来源及能核实的具体事件。基础组与情报组只改变资料包。赛后再补官方名单和结果，成对比较概率变动与 Brier 分。E03 是回顾性试点，未执行这项前瞻对照。
