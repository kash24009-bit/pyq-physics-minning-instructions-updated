# Instructor calibration · Physics (042) · vault batch B13 · board years 2022, 2023, 2024, 2025, 2026 · years closed: 2022, 2023, 2024, 2025, 2027, 2026
_TOOL OUTPUT - regenerate with mining_instructor.py analyse; never edit by hand_

Weights chosen (backtested on 2024, 2025, 2026): frac 0.5, last 0.5, sqp 0.5, spread 2, fam 0.5
frac = share of eligible earlier years it was asked in; last = asked the year before; sqp = in that session's sample paper; spread = share of that year's board papers carrying it; fam = its skill family's frac.

## Chance by score group (pooled over the backtest years)

| group | patterns | came back | share of marks it held |
|---|---|---|---|
| 1 | 222 | 20% | 3% |
| 2 | 222 | 27% | 4% |
| 3 | 222 | 25% | 5% |
| 4 | 222 | 34% | 6% |
| 5 | 223 | 30% | 4% |
| 6 | 222 | 35% | 7% |
| 7 | 222 | 43% | 9% |
| 8 | 222 | 47% | 10% |
| 9 | 222 | 47% | 10% |
| 10 | 223 | 66% | 20% |

Return groups: 1 (together 3% of the backtest years' marks; the limit is 5%).

## Against the baselines (same number of patterns studied)

Predicting 2024:
| baseline | patterns | baseline covers | instructor covers |
|---|---|---|---|
| last year only | 459 | 57% | 57% |
| sample paper only | 57 | 10% | 14% |
| kit default score | 226 | 31% | 34% |
| random x100 (mean) | 226 | 26% | 34% |

Predicting 2025:
| baseline | patterns | baseline covers | instructor covers |
|---|---|---|---|
| last year only | 459 | 61% | 63% |
| sample paper only | 57 | 9% | 16% |
| kit default score | 303 | 46% | 53% |
| random x100 (mean) | 303 | 32% | 53% |

Predicting 2026:
| baseline | patterns | baseline covers | instructor covers |
|---|---|---|---|
| last year only | 499 | 63% | 64% |
| sample paper only | 59 | 8% | 20% |
| kit default score | 359 | 55% | 54% |
| random x100 (mean) | 359 | 34% | 54% |

Patterns - trust NOT claimed: at least one baseline matched or beat the instructor in a backtest year.

## Skill families against the baselines (same number of families studied)

Predicting 2024:
| baseline | families | baseline covers | instructor covers |
|---|---|---|---|
| last year only | 172 | 95% | 95% |
| sample paper only | 47 | 38% | 43% |
| kit default score | 74 | 64% | 64% |
| random x100 (mean) | 74 | 39% | 64% |

Predicting 2025:
| baseline | families | baseline covers | instructor covers |
|---|---|---|---|
| last year only | 172 | 95% | 95% |
| sample paper only | 48 | 38% | 45% |
| kit default score | 77 | 62% | 63% |
| random x100 (mean) | 77 | 38% | 63% |

Predicting 2026:
| baseline | families | baseline covers | instructor covers |
|---|---|---|---|
| last year only | 176 | 97% | 95% |
| sample paper only | 47 | 29% | 44% |
| kit default score | 80 | 62% | 64% |
| random x100 (mean) | 80 | 41% | 64% |

Families - trust NOT claimed: at least one baseline matched or beat the instructor in a backtest year.

## How often a pattern came back, by how many earlier years it was asked in

| predicting | level | asked in | came back |
|---|---|---|---|
| 2024 | pattern | 1 of 2 years | 174/456 = 38% |
| 2024 | pattern | 2 of 2 years | 46/87 = 53% |
| 2024 | family | 1 of 2 years | 95/118 = 81% |
| 2024 | family | 2 of 2 years | 58/62 = 94% |
| 2025 | pattern | 1 of 3 years | 155/456 = 34% |
| 2025 | pattern | 2 of 3 years | 121/234 = 52% |
| 2025 | pattern | 3 of 3 years | 36/55 = 65% |
| 2025 | family | 1 of 3 years | 14/30 = 47% |
| 2025 | family | 2 of 3 years | 89/102 = 87% |
| 2025 | family | 3 of 3 years | 58/60 = 97% |
| 2026 | pattern | 1 of 4 years | 80/404 = 20% |
| 2026 | pattern | 2 of 4 years | 105/290 = 36% |
| 2026 | pattern | 3 of 4 years | 75/148 = 51% |
| 2026 | pattern | 4 of 4 years | 27/40 = 68% |
| 2026 | family | 1 of 4 years | 6/19 = 32% |
| 2026 | family | 2 of 4 years | 16/27 = 59% |
| 2026 | family | 3 of 4 years | 85/95 = 89% |
| 2026 | family | 4 of 4 years | 53/58 = 91% |

## Asked last year, or not

| predicting | asked in | incl. last year | not last year |
|---|---|---|---|
| 2024 | 1 yrs | 147/372 = 40% | 27/84 = 32% |
| 2024 | 2 yrs | 46/87 = 53% | - |
| 2025 | 1 yrs | 77/202 = 38% | 78/254 = 31% |
| 2025 | 2 yrs | 106/202 = 52% | 15/32 = 47% |
| 2025 | 3 yrs | 36/55 = 65% | - |
| 2026 | 1 yrs | 31/137 = 23% | 49/267 = 18% |
| 2026 | 2 yrs | 74/189 = 39% | 31/101 = 31% |
| 2026 | 3 yrs | 71/133 = 53% | 4/15 = 27% |
| 2026 | 4 yrs | 27/40 = 68% | - |

## The sample paper as a signal

| predicting | sample-paper patterns never on a board paper | asked that year | sample-paper patterns seen before | asked that year |
|---|---|---|---|---|
| 2024 | 23 | 7 (30%) | 34 | 22 (65%) |
| 2025 | 13 | 4 (31%) | 44 | 26 (59%) |
| 2026 | 16 | 1 (6%) | 43 | 19 (44%) |

## What each older year adds (share of the target's marks already seen)

| predicting | earlier years used | patterns seen | families seen |
|---|---|---|---|
| 2024 | 2023 | 57% | 95% |
| 2024 | 2022+2023 | 64% | 96% |
| 2025 | 2024 | 61% | 95% |
| 2025 | 2023+2024 | 77% | 97% |
| 2025 | 2022+2023+2024 | 80% | 97% |
| 2026 | 2025 | 63% | 97% |
| 2026 | 2024+2025 | 75% | 99% |
| 2026 | 2023+2024+2025 | 82% | 100% |
| 2026 | 2022+2023+2024+2025 | 84% | 100% |

## Study efficiency: the top share of patterns, ranked on earlier years only

| predicting | top share | patterns | marks covered |
|---|---|---|---|
| 2024 | 20% | 113 | 21% |
| 2024 | 40% | 226 | 34% |
| 2024 | 60% | 340 | 47% |
| 2024 | 80% | 453 | 57% |
| 2024 | 100% | 566 | 66% |
| 2025 | 20% | 152 | 34% |
| 2025 | 40% | 303 | 53% |
| 2025 | 60% | 455 | 63% |
| 2025 | 80% | 606 | 73% |
| 2025 | 100% | 758 | 81% |
| 2026 | 20% | 180 | 39% |
| 2026 | 40% | 359 | 54% |
| 2026 | 60% | 539 | 66% |
| 2026 | 80% | 718 | 77% |
| 2026 | 100% | 898 | 84% |
