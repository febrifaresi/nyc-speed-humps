# Data notes

| File in `data/raw` | NYC Open Data id | Rows (23 Dec 2026) |
|---|---|---:|
| `speed_humps.csv` | `9n6h-pt9g` | 61,681 |
| `crashes_injury.csv` | `h9gi-nx95`, filtered to injured > 0 or killed > 0 | 582,656 |
| `lpi_signals.csv` | `xc4v-ntf4` | 6,817 |

The files are not in this repository (159 MB). They are live, so a later download will give slightly different numbers.

- `installationdate` belongs to the project. A block counts as treated only if it is Feasible, has at least one proposed hump and no cancelled sign order.
- 9.5% of injury crashes have no usable coordinates.
- Crash address recording changed in 2016, so mid-block counts are not comparable over time. Both groups are measured in the same months, which removes a citywide change.
- Radar results are pass/fail at 30 mph; the measured speed is not published.
- Blocks shorter than 40 m or longer than 600 m are left out.
