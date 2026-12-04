# Nine forecasts, one scoreline, different starting assumptions

[中文](README.zh-CN.md) · Aston Villa vs Manchester City · 24 October 2026

All nine models predicted **Villa 1–2 City**. Before kickoff, however, they disagreed about whether Villa defender Ian Maatsen could play.

| Model | Maatsen in the pre-match response | Probability of a Villa win |
| --- | --- | ---: |
| Doubao | Listed as absent | 18% |
| GLM | Listed as absent | 19% |
| ChatGPT | Could return | 23% |

**What happened:** Maatsen started and Villa won 2–1. The team sheet settles who played. It leaves open what each model could have known at submission and how much the injury report contributed to its probability estimate. [Official teams](https://live.mancity.com/news/mens/aston-villa-v-city-match-preview-pl-24-oct-63928096) · [Forecast records](../../data/predictions.csv)

## Two ways to misread a forecast

**A checkable detail was wrong.** Doubao described City’s midweek 5–1 win over AEK Athens as an away fixture. City’s match report places it at home. A reviewer can correct the venue before using the fixture to discuss travel or recovery. [Club match report](https://www.mancity.com/news/mens/city-v-aek-athens-match-report-63928115)

**A correct pick had weaker support than the wording implied.** DeepSeek cited a player-availability indicator, then described Erling Haaland as a confirmed starter. He did start. The official XI establishes that fact on matchday. Establishing certainty at submission would require a source available then that explicitly confirmed his selection. [Official teams](https://live.mancity.com/news/mens/aston-villa-v-city-match-preview-pl-24-oct-63928096)

## What the audit covers

The ledger contains one selected proposition from each of three evidence bullets per model. The archive gives **23 October at 11:11 Beijing time** as the latest collection time. Source dates in the ledger are attributed by the models. Review evidence is recorded separately. [27-row ledger, Chinese annotations](claims.csv)

| Review status | Claims | Interpretation |
| --- | ---: | --- |
| Corroborated | 4 | Independent material supports the selected detail. |
| Contradicted | 1 | An independent record conflicts with a detail. |
| Later observation | 5 | Matchday evidence resolves selection but leaves the earlier state open. |
| Inference gap | 3 | The conclusion requires stronger evidence than the response cites. |
| Unchecked | 14 | The available checks do not resolve the claim. |

DeepSeek also suggested Villa could create chances through high pressing and quick transitions. Testing that explanation requires event data or video linking regains to chances. Weather, pitch conditions and dressing-room events lack verified pre-match observations in this case.

**Next test.** Freeze two briefs before kickoff: basic fixture data alone, and the same data with reviewed team news. Hold model version, retrieval settings and cutoff fixed, then compare the paired forecasts after the match. This retrospective audit supplies the evidence format for that experiment.

**Ledger source key.** [AEK](https://www.mancity.com/news/mens/city-v-aek-athens-match-report-63928115) · [XI](https://live.mancity.com/news/mens/aston-villa-v-city-match-preview-pl-24-oct-63928096) · [PL](https://www.premierleague.com/en/news/4744036/report) · [MATCH](https://www.mancity.com/matchday/fixtures/mens/2026/premier-league/aston-villa-v-man-city-24-oct-2026) · [SM](https://www.sportsmole.co.uk/football/man-city/injury-news/news/100-percent-available-maresca-delivers-quadruple-man-city-injury-update-before-villa-trip_607434.html)
