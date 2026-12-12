# What changes when a model revises its forecast?

[中文版](README.zh-CN.md) · [Explore the evidence audit](cases/e03/README.md) · [Reproduce the study](#reproducibility)

> **At a glance**
>
> **Business** · When an AI reviewer can abstain, measure how often it answers alongside how often its answers are correct.
>
> **Engineering** · Timestamp, probability and duplicate checks precede multiclass Brier scoring. A separate historical replay tracks how each seat changes its decision.

**With prices held fixed and peer opinions visible (group B), models withdrew 19 picks. Fifteen would have been correct. After review, the models made 11 fewer picks and accuracy on the picks they made fell from 59.9% to 58.5%.**

![How 31 decisions changed in group B](assets/revisions.svg)

I paired each initial decision with the revised decision from the same model seat on the same fixture, then counted participation and correctness separately. The table uses the historical replay dataset.

| Review condition | Valid pairs | Picks made | Correct picks | Coverage | Accuracy on picks |
|---|---:|---:|---:|---:|---:|
| A · Peers and price change | 263 | 232 → 216 | 154 → 139 | 88.2% → 82.1% | 66.4% → 64.4% |
| B · Peers, fixed prices | 279 | 257 → 246 | 154 → 144 | 92.1% → 88.2% | 59.9% → 58.5% |
| C · Review alone | 285 | 248 → 245 | 157 → 157 | 87.0% → 86.0% | 63.3% → 64.1% |

Arrows run from initial to revised decisions. Coverage divides picks by valid pairs. Accuracy divides correct picks by picks made. Of the eight new picks in B, two were correct. Of four switches between outcomes, three corrected an error and one stayed wrong. Together with the withdrawals, this accounts for ten fewer correct picks. Group comparisons are descriptive. Several model seats share each fixture. [Paired decisions](data/review-pairs.csv) · [Reproduce the counts](scripts/replay.py)

![Coverage and conditional accuracy by arm](assets/coverage.svg)

## A separate six-fixture forecasting study

**On five of six events, all nine language models picked the same outcome. Their unanimous pick was right three times and wrong twice.**

![The nine evaluated models portrayed by their community character designs](assets/nine-models-lineup.png)

*These nine models took part in the six pre-match forecasts. The revision counts above come from a separate historical replay.*


How much confidence should agreement earn? This project studies the reliability of model decisions from three angles. Football provides a test setting where forecasts can be recorded before an event and scored once the outcome is known.

| Question | Experiment | What the records reveal |
| --- | --- | --- |
| How confident were the models? | 54 probability forecasts across six events | Adding one event changed the leader by average Brier score. |
| What evidence supported their answers? | 27 selected claims from one unanimous case | Models reached the same conclusion while disagreeing about a fact used to justify it. |
| What happened on a second look? | Paired decisions from a separate historical replay | At fixed prices, 11.11% of valid pairs changed with peer feedback, compared with 7.72% under review alone. |

The six-event sample illustrates how to examine agreement. Estimating its long-run reliability requires more events.

## Forecast protocol

```mermaid
flowchart LR
    A[Pre-match forecasts] --> B[Time, probability and duplicate checks]
    B --> C[Brier scores and calibration bins]
    D[Historical review pairs] --> E[Compare decisions within each seat and fixture]
    E --> F[Transition matrix and group comparisons]
```

Each model received the same [prompt](prompts/提示词.md) in a fresh conversation and supplied three probabilities and an exact score. Outcomes are defined from the perspective of the team named in the prompt. The analysis retains the first eligible response per model and fixture: its recorded time must precede kickoff, and its probabilities must be nonnegative and sum to 100%. Nine practice responses and one version comparison are excluded. The resulting 54 forecasts share six observed outcomes. [Archived responses](archives/) · [Fixture register](data/events.csv) · [Scored forecasts](data/predictions.csv)

For each match, the **Brier score** sums the squared differences between the forecast probabilities and the observed outcome indicators across win, draw and loss. Scores range from 0 to 2, with lower values indicating smaller probability errors. Each fixture receives equal weight in the model average. Outcome accuracy counts the most probable outcome (ties resolved in win, draw, loss order), while exact-score accuracy counts matches where both goal totals were correct.

## Results

| Six-fixture summary | Mean Brier score | Correct outcome | Exact score |
| --- | ---: | ---: | ---: |
| GLM | 0.465 | 4/6 | 1/6 |
| DeepSeek | 0.466 | 3/6 | 1/6 |
| Uniform forecast | 0.667 | — | — |

DeepSeek led after five fixtures. The sixth moved GLM into first place. The full table reports all nine models and the underlying forecasts for each match. [Full results](outputs/积分榜.md)

### Do forecast probabilities match observed frequencies?

![Observed outcome frequency against mean forecast probability](assets/calibration.svg)

Larger dots indicate more observations per bin.

Each forecast contributes three probabilities, one per outcome. Points below the diagonal indicate that the average forecast probability exceeded the observed frequency in that bin. Bins span 20 percentage points, with boundary values assigned to the higher bin and 100% to the last bin. All 162 values share six fixtures. The highest bin contains a single value, so this diagram describes calibration within this sample.

## Match-level evidence

Table 1 covers **every scored fixture**. Scores below follow the displayed team order. The probability range is the lowest and highest probability assigned to the recorded outcome across nine models. The last two columns count models. [Prediction records](data/predictions.csv) · [Recorded outcomes](data/events.csv)

| ID | Fixture and archived score | Probability of observed outcome | Correct outcome | Exact score |
| --- | --- | ---: | ---: | ---: |
| E01 | Real Madrid 4–1 Leipzig | 62–75% | 9/9 | 0/9 |
| E02 | Barcelona 1–2 Real Madrid | 23–31% | 0/9 | 0/9 |
| E03 | Aston Villa 2–1 Manchester City | 18–26% | 0/9 | 0/9 |
| E04 | Napoli 3–3 Roma | 25–38% | 2/9 | 0/9 |
| E05 | Freiburg 1–3 Bayern Munich | 40–71% | 9/9 | 5/9 |
| E06 | AEK Athens 2–3 Real Madrid | 68–83% | 9/9 | 0/9 |

### E03 · Scoring a shared error

![Outcome probabilities and Brier scores for nine forecasts of Aston Villa versus Manchester City](assets/e03.svg)

*E03 · All nine models favored Manchester City. The fixture register records a 2–1 Aston Villa win. Grok assigned 26% to Villa and scored 0.850, while Kimi assigned 18% and scored 1.081. Both missed the winner. The score distinguishes their full three-outcome distributions.*

For Grok, the forecast vector in Villa win, draw, City win order was (0.26, 0.25, 0.49). The observed vector was (1, 0, 0), giving a Brier score of (0.26 − 1)² + 0.25² + 0.49² = 0.8502.

### E04 · A predicted scoreline and its implied outcome

DeepSeek predicted 1–1 but assigned 34%, 32% and 34% to a Napoli win, draw and loss. Its scoreline implied a draw, while the protocol counted a win after resolving the probability tie. GLM also predicted 1–1 and assigned 38% to a draw, its most likely outcome. The archived 3–3 result gave GLM an outcome hit. Both missed the exact scoreline.

### E05 and E06 · Agreement on the winner

All nine models picked Bayern against Freiburg, and five also predicted the recorded 1–3 scoreline. All nine picked Real Madrid against AEK Athens, yet none predicted the recorded 2–3 scoreline. Outcome accuracy alone assigns identical marks to the two fixtures.

### E02 · Sensitivity to model configuration

Across two Qwen configurations, the probability of a Real Madrid win rose from 27% to 30% and the Brier score fell from 0.808 to 0.755. Both favored Barcelona. The second response is excluded from the rankings. Version and inference mode changed together, so this single pair cannot isolate either change. [Paired forecasts](outputs/对照组.md)

## Historical replay and decision revision

Eight model seats evaluated 64 historical World Cup matches. Of 512 recorded attempts, 104 failed, 36 returned an explicit skip, and 372 produced an outcome pick (72.7% coverage). Of those picks, 204 were correct (54.8%). Historical results may have been present in model training data.

A separate batch paired first and revised decisions. A revision includes switching to or from a skip.

| Information available at review | Revised decisions / valid pairs | Revision rate |
| --- | ---: | ---: |
| Review request alone | 22/285 | 7.72% |
| Peer decisions, price held fixed | 31/279 | 11.11% |
| Peer decisions and a price change | 44/263 | 16.73% |

### How much did revision rates differ?

| Comparison | Difference (pp) | 95% Wald interval (pp) | Two-sided Fisher p |
|---|---:|---:|---:|
| B − C | +3.39 | [-1.42, +8.21] | 0.1945 |
| A − C | +9.01 | [+3.54, +14.48] | 0.0015 |
| A − B | +5.62 | [-0.21, +11.45] | 0.0627 |

These exploratory estimates treat valid pairs as independent, with no adjustment for multiple comparisons or repeated fixtures and model seats. Under that assumption only A versus C crosses the 0.05 threshold. A changes peer information and price together, so this comparison cannot isolate either effect.

### Decision transitions in group B

Rows show initial decisions and columns show revised decisions. Diagonal entries are unchanged.

| | HOME | DRAW | AWAY | SKIP |
|---|---:|---:|---:|---:|
| HOME | 138 | 1 | 0 | 18 |
| DRAW | 0 | 16 | 0 | 1 |
| AWAY | 0 | 3 | 80 | 0 |
| SKIP | 2 | 0 | 6 | 14 |

| Revision type | Count out of 31 revisions | Share |
|---|---:|---:|
| Pick → skip | 19 (15 initially correct) | 61.3% |
| Skip → pick | 8 | 25.8% |
| Pick → different outcome | 4 | 12.9% |

Participation changed in 27/31 revisions (87.1%) here and in 19/22 revisions under review alone. Saving the independent first answer makes withdrawals distinguishable from switches between outcomes. [CSV](data/review-pairs.csv)

**Worked example.** In the Serbia–Switzerland replay (condition A, match 4), DeepSeek initially selected Switzerland, the recorded winner. After review it selected a draw, the majority choice. Peer decisions and the price both changed in this condition, so the record identifies the revision but leaves its cause unresolved. [Paired decision record](data/review-pairs.csv)

## Scope and limitations

Six fixtures offer limited evidence about model rankings or calibration. All nine models saw the same fixtures, so the 54 forecasts cannot be treated as 54 independent matches. The uniform distribution provides a simple reference. The study does not compare against a market or favorite-based forecast. Pre-match eligibility uses archived timestamps, some recorded as upper bounds. These timestamps alone cannot establish what information was available to each model.

## Reproducibility

From the repository root, run:

```bash
python3 scripts/aggregate.py
python3 scripts/compare.py
python3 scripts/replay.py
python3 scripts/review_statistics.py
python3 scripts/review_figures.py
```

The scripts use the Python standard library and archived records. They rebuild the [forecast results](outputs/积分榜.md), [version comparison](outputs/对照组.md) and [historical replay summary](outputs/历史回放.md) without calling a model API.

[Cover artwork](assets/cover-notes.md)
