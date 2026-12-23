# NYC Speed Humps: Causal Impact and Installation Priority

[![Dashboard](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://nyc-speed-humps.streamlit.app)

A causal evaluation of New York City's speed hump program, and a backtested rule for deciding which blocks should be treated next. Built on 582,656 injury crashes and 61,681 hump requests from NYC Open Data, July 2012 to December 2026.

[**Dashboard**](https://nyc-speed-humps.streamlit.app) · [**Slide deck (PDF)**](deck/Do%20speed%20humps%20prevent%20injuries.pdf) · [**Findings**](reports/findings.md) · [**Model card**](docs/model_card.md) · [**Data notes**](docs/data_notes.md)

## Executive summary

| Question | Result |
|---|---|
| Do speed humps reduce injury crashes? | **Yes, by 7.4%** (95% CI 3.5% to 11.5%) on and beside treated blocks. The strictest specifications give about 4%. |
| What is that worth? | About **10 fewer injury crashes a year per 100 treated blocks** (5 to 15). |
| Which blocks should come first? | Those with the most injury crashes in the last three years. This rule performs as well as machine learning. |
| What would the city gain? | For the next 200 blocks on the waiting list, about **19 injury crashes avoided a year instead of 10** under request-date order. |

**Recommendation.** Order the waiting list by recent injury crashes instead of request date. Then review closed requests that were rated feasible, where most of the highest-crash blocks are found.

![Injury crashes on treated blocks relative to matched blocks, by year before and after installation](reports/figures/event_study.png)

## Methodology

### 1. Defining treatment

The installation date in the source data is recorded per project, and one project often covers several blocks. Of 9,978 rows with an installation date, only 4,388 refer to blocks rated feasible. A block counts as treated only if it was rated feasible, had at least one hump proposed and had no cancelled sign order. Without this rule, thousands of untreated blocks would be counted as treated.

### 2. Estimating the effect

The estimator is a matched difference-in-differences.

- **Treated:** 1,810 blocks with humps installed between July 2015 and November 2023.
- **Controls:** five per treated block, matched exactly on borough and traffic direction, then by nearest location and length. All controls requested a hump and had none during the study window.
- **Outcome:** crashes with an injury or death within 20 meters of the block, three years after installation against three years before.
- **Inference:** 2,000 bootstrap draws of matched sets over 2 km grid cells, because neighboring blocks share intersections and crashes.

### 3. Setting priorities

Candidate rules were backtested from two past dates, December 2020 and December 2023. Each rule ranked feasible blocks without a hump using only the information available then. It was scored on the injury crashes recorded there over the next three years.

## Validation

| Check | Change in injury crashes (95% CI) | Reading |
|---|---:|---|
| **Main estimate** | **−7.4% (−11.5 to −3.5)** | |
| Crashes injuring a pedestrian | −9.9% (−16.2 to −2.8) | Consistent |
| Years 4 to 6 after installation | −8.3% (−14.5 to −1.3) | The effect persists |
| Controls rated feasible but declined | −4.3% (−8.4 to −0.4) | Smaller |
| Baseline limited to the last year | −3.9% (−8.8 to +1.1) | Smaller, not significant |
| Placebo date, two years early | −2.3% (−7.2 to +3.1) | Null, as expected |
| Untreated blocks within 150 m | −1.9% (−5.5 to +1.9) | No sign of displacement |

**Rejected specification.** Matching on past crash counts gave a larger estimate (−11.3%) but failed the placebo test, showing −8.0% two years before any hump existed. It was excluded.

**Ranking backtest.** Injury crashes from December 2023 to November 2026 near the 300 blocks each rule selected:

| Rule | Crashes captured |
|---|---:|
| **Most crashes in the last three years (selected)** | **3,097** |
| Poisson regression | 3,033 |
| Gradient boosting | 2,987 |
| Random order | 941 |
| Oldest request first | 766 |

The simplest rule was selected because the models did not improve on it.

## Limitations

- Hump locations were not randomized. Speed cameras and other street changes are not controlled for.
- Most crashes are recorded at intersections, so the outcome includes some cross-street traffic. Mid-block crashes alone are too rare to support a conclusion.
- About 9.5% of injury crashes have no usable coordinates.
- Benefits assume the average effect applies to every block. Exploratory results suggest that long blocks gain less, in which case reordering the waiting list yields about 1.4 times the benefit, not twice.
- The priority list supports review. It does not replace an engineering assessment.

## Architecture

```mermaid
flowchart LR
    A[NYC Open Data<br/>3 CSV files] --> B[Bronze<br/>raw, stored as text]
    B --> C[Silver<br/>cleaned, treatment defined]
    C --> D[Gold<br/>block by month panel]
    D --> E[Effect model<br/>and validation]
    E --> F[Priority ranking<br/>and backtest]
    E --> G[Reports, notebooks,<br/>dashboard, slides]
    F --> G
```

| Path | Contents |
|---|---|
| `src/` | Data pipeline, effect model, priority ranking, figures |
| `notebooks/` | Executed walkthroughs: data, effect, priority |
| `dashboard/` | Streamlit application with an installation planner |
| `reports/`, `docs/` | Results, figures, model card, data notes |
| `deck/` | Presentation (PDF and source) |
| `tests/` | 22 tests covering data integrity, estimation and the dashboard |

The tests include an independent recomputation of the main estimate and a brute-force check of the spatial matching.

## Reproducing the results

The raw files (about 190 MB) are not stored in this repository. Download them as described in the [data notes](docs/data_notes.md) and place them in `data/raw/`, then run:

```bash
pip install -r requirements.txt
python run_all.py                    # full pipeline, reports, notebooks and tests
```

The dashboard runs without the raw files:

```bash
pip install -r dashboard/requirements.txt
streamlit run dashboard/app.py
```

The source datasets are updated continuously, so a later download will give slightly different figures.

## Data sources

| Dataset | NYC Open Data ID | Records |
|---|---|---:|
| [Speed Reducer Tracking System](https://data.cityofnewyork.us/d/9n6h-pt9g) | `9n6h-pt9g` | 61,681 |
| [Motor Vehicle Collisions](https://data.cityofnewyork.us/d/h9gi-nx95) (injury crashes) | `h9gi-nx95` | 582,656 |
| [Leading Pedestrian Interval Signals](https://data.cityofnewyork.us/d/xc4v-ntf4) | `xc4v-ntf4` | 6,817 |

Downloaded December 23, 2026.

## Author

**Febri Faresi** · [GitHub](https://github.com/febrifaresi)

Independent analysis, not affiliated with or endorsed by the City of New York. Fonts: Limelight and Libre Franklin, SIL Open Font License.
