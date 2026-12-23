# Model card

## Effect estimate
- **What:** matched difference-in-differences on injury crashes within 20 m of a block; 3 years before vs 3 years after.
- **Sample:** 1,810 hump blocks (installs Jul 2015 to Nov 2023), five controls each.
- **Intervals:** bootstrap of matched sets over 2 km grid cells, 2,000 draws.
- **Result:** -7.4% (-11.5 to -3.5). Placebo -2.3% (-7.2 to +3.1).
- **Rejected:** matching on past crash counts (placebo -8.0%, interval excludes zero).

## Priority list
- **Order:** injury crashes in the last 3 years. Ties: expected crashes, from a Poisson regression.
- **Expected crashes:** Poisson regression trained on Dec 2023 to Nov 2026, scaled by 0.90 because it over-predicted by 11% in the latest backtest.
- **Benefit:** expected crashes times the average effect. A corner shared by two chosen blocks counts once.

## Use
For: deciding which feasible requests to review first. Not for: approving a hump without a site visit, or comparing neighborhoods or people.

## Known weaknesses
- Not randomised; speed cameras and other changes are not controlled for. The two strictest versions give about -4%.
- One average effect for every block. Exploratory splits suggest long blocks gain less.
- Feasibility status can be years old.
- The top of the list is busier than the typical treated block.
