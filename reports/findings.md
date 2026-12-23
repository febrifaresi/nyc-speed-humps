# Findings so far (stage 2)

**Speed humps cut injury crashes on and beside the block by about 7% (95% interval 3% to 11%).**
1,810 New York City blocks, humps installed Jul 2015 to Nov 2023, 3 years after vs 3 years before, compared with nearby
blocks that asked for a hump and did not have one. That is about 10 fewer injury crashes a year per 100 treated blocks (5 to 15).

| Check | Result |
|---|---|
| Crashes that hurt a pedestrian | -9.9% (-16.2 to -2.8) |
| Years 4 to 6 after installation (1,215 blocks) | -8.3% (-14.5 to -1.3) |
| Placebo, 2 years too early | -2.3% (-7.2 to +3.1), as it should be |
| Never-hump blocks within 150 m | -1.9% (-5.5 to +1.9): no sign that crashes moved next door |
| Baseline of the last year only | -3.9% (-8.8 to +1.1): weaker |
| Feasible-but-declined controls only | -4.3% (-8.4 to -0.4): weaker |

## What did not work
Matching on past crash counts gave a larger effect (-11%) but also "found" -8% two years before any hump. It was dropped.

## Where it works better (exploratory)
- Short blocks (under 174 m) -15.8%, long blocks -2.7%; difference p = 0.014, before correcting for several splits.
- Bronx and Queens about -16%, Brooklyn and Manhattan about -1%. This grouping was chosen after seeing the borough results.
- No clear difference by one-way/two-way, number of humps, or busy/quiet area.

## Limits
- Locations were not randomised. Speed cameras and other street changes are not controlled for.
- About 9.5% of injury crashes have no usable location. Most located crashes are at corners, so the result mixes in cross-street traffic.
- Mid-block crashes alone are too rare for a conclusion.

# Which blocks first (stage 3)
- Tested in Dec 2020 and Dec 2023: ranking feasible blocks by injury crashes in the last 3 years caught as many later crashes as Poisson regression or gradient boosting. For 300 blocks chosen in Dec 2023: 3,097 (count), 3,033 (Poisson), 2,987 (boosting), 941 (random), 766 (oldest request first).
- Next 200 blocks from the waiting list: about 19 injury crashes avoided a year by crash count (9 to 29), 10 by request date (5 to 16).
- Top 300 of all feasible blocks: about 63 a year (30 to 99). Most of these requests were closed, and each needs a fresh review.
- 77 parkways and very busy blocks fall outside the study range and are set aside.
- If long blocks really gain less, the 19 falls to about 16 while the 10 becomes about 11, so reordering gives 1.4 times the benefit, not twice. The 63 falls to about 51.
