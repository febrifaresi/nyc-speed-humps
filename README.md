# Do speed humps prevent injuries? New York City, 2012 to 2026

**Dashboard:** https://nyc-speed-humps.streamlit.app · **Slides:** [`deck/Do speed humps prevent injuries.pdf`](deck/Do%20speed%20humps%20prevent%20injuries.pdf) · **Findings:** [`reports/findings.md`](reports/findings.md)

![Year by year](reports/figures/event_study.png)

## Short answer
- Injury crashes fell **7.4%** (95% interval 3.5% to 11.5%) on and beside 1,810 blocks that got a speed hump, compared with similar blocks nearby. Stricter versions give about 4%.
- That is about **10 fewer injury crashes a year per 100 blocks**. The drop is still there in years 4 to 6, with no sign that crashes moved next door.
- Ordering the next 200 blocks on the waiting list by past crashes instead of request date would avoid **about twice as many** (19 a year against 10), or 1.4 times as many if long blocks gain less.
- A simple three-year crash count ranks blocks as well as machine learning.

## What makes it interesting
1. **A trap in the data.** The install date belongs to the project, not the block. More than half of the dated rows never got a hump.
2. **A method that failed its test.** Matching on past crashes gave a bigger effect (-11%), and also "found" -8% two years before any hump. It was dropped.
3. **A decision, not only an estimate.** The ranking is backtested on what really happened after Dec 2020 and Dec 2023.

## Layout
| Path | What |
|---|---|
| `src/` | bronze, silver, gold, effect model, priority list, figures, illustration |
| `notebooks/` | three executed notebooks: data and trap, effect, priority |
| `dashboard/` | Streamlit app and its small data files |
| `reports/`, `docs/` | results, figures, model card, data notes |
| `deck/` | slides as PDF and source |
| `tests/` | data, method and dashboard tests |

## Run it
Put the three CSV files in `data/raw` (see [`docs/data_notes.md`](docs/data_notes.md)), then:
```
pip install -r requirements.txt
python run_all.py
streamlit run dashboard/app.py
```
The dashboard runs without the raw files.

## Limits
Locations were not randomised, speed cameras are not controlled for, and most crashes are recorded at corners. Independent project, not affiliated with the City of New York.

Fonts: Limelight and Libre Franklin (SIL Open Font License). Illustration: original, drawn by `src/scene.py`.
