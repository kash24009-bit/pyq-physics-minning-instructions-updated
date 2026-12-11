# Instructor calibration · Physics (042) · vault batch B13 · board years 2022, 2023, 2024, 2025, 2026 · years closed: 2022, 2023, 2024, 2025, 2027, 2026
_TOOL OUTPUT - regenerate with mining_instructor.py analyse; never edit by hand_

Weights chosen (backtested on 2024, 2025, 2026): frac 0.5, last 0.5, sqp 0.5, spread 2, fam 0.5
frac = share of eligible earlier years it was asked in; last = asked the year before; sqp = in that session's sample paper; spread = share of that year's board papers carrying it; fam = its skill family's frac.

## Chance by score group (pooled over the backtest years)

| group | patterns | came back | share of marks it held |
|---|---|---|---|
| 1 | 220 | 20% | 3% |
| 2 | 221 | 28% | 5% |
| 3 | 221 | 25% | 5% |
| 4 | 220 | 32% | 5% |
| 5 | 221 | 33% | 5% |
| 6 | 221 | 33% | 6% |
| 7 | 220 | 42% | 9% |
| 8 | 221 | 46% | 10% |
| 9 | 221 | 47% | 10% |
| 10 | 221 | 67% | 20% |

Return groups: 1 (together 3% of the backtest years' marks; the limit is 5%).

## Against the baselines (same number of patterns studied)

Predicting 2024:
| baseline | patterns | baseline covers | instructor covers |
|---|---|---|---|
| last year only | 455 | 57% | 57% |
| sample paper only | 56 | 10% | 15% |
| kit default score | 225 | 31% | 33% |
| random x100 (mean) | 225 | 26% | 33% |

Predicting 2025:
| baseline | patterns | baseline covers | instructor covers |
|---|---|---|---|
| last year only | 454 | 60% | 63% |
| sample paper only | 57 | 9% | 15% |
| kit default score | 302 | 45% | 52% |
| random x100 (mean) | 302 | 33% | 52% |

Predicting 2026:
| baseline | patterns | baseline covers | instructor covers |
|---|---|---|---|
| last year only | 495 | 63% | 64% |
| sample paper only | 54 | 8% | 19% |
| kit default score | 356 | 56% | 54% |
| random x100 (mean) | 356 | 33% | 54% |

Patterns - trust NOT claimed: at least one baseline matched or beat the instructor in a backtest year.

## Skill families against the baselines (same number of families studied)

Predicting 2024:
| baseline | families | baseline covers | instructor covers |
|---|---|---|---|
| last year only | 171 | 94% | 94% |
| sample paper only | 47 | 38% | 42% |
| kit default score | 73 | 64% | 63% |
| random x100 (mean) | 73 | 39% | 63% |

Predicting 2025:
| baseline | families | baseline covers | instructor covers |
|---|---|---|---|
| last year only | 172 | 95% | 95% |
| sample paper only | 48 | 38% | 44% |
| kit default score | 77 | 62% | 63% |
| random x100 (mean) | 77 | 38% | 63% |

Predicting 2026:
| baseline | families | baseline covers | instructor covers |
|---|---|---|---|
| last year only | 176 | 97% | 95% |
| sample paper only | 45 | 28% | 42% |
| kit default score | 80 | 62% | 64% |
| random x100 (mean) | 80 | 40% | 64% |

Families - trust NOT claimed: at least one baseline matched or beat the instructor in a backtest year.

## How often a pattern came back, by how many earlier years it was asked in

| predicting | level | asked in | came back |
|---|---|---|---|
| 2024 | pattern | 1 of 2 years | 172/454 = 38% |
| 2024 | pattern | 2 of 2 years | 44/85 = 52% |
| 2024 | family | 1 of 2 years | 93/117 = 79% |
| 2024 | family | 2 of 2 years | 58/62 = 94% |
| 2025 | pattern | 1 of 3 years | 157/457 = 34% |
| 2025 | pattern | 2 of 3 years | 119/231 = 52% |
| 2025 | pattern | 3 of 3 years | 34/53 = 64% |
| 2025 | family | 1 of 3 years | 16/33 = 48% |
| 2025 | family | 2 of 3 years | 87/100 = 87% |
| 2025 | family | 3 of 3 years | 58/60 = 97% |
| 2026 | pattern | 1 of 4 years | 81/401 = 20% |
| 2026 | pattern | 2 of 4 years | 102/291 = 35% |
| 2026 | pattern | 3 of 4 years | 76/146 = 52% |
| 2026 | pattern | 4 of 4 years | 26/38 = 68% |
| 2026 | family | 1 of 4 years | 7/20 = 35% |
| 2026 | family | 2 of 4 years | 18/29 = 62% |
| 2026 | family | 3 of 4 years | 82/93 = 88% |
| 2026 | family | 4 of 4 years | 53/58 = 91% |

## Asked last year, or not

| predicting | asked in | incl. last year | not last year |
|---|---|---|---|
| 2024 | 1 yrs | 145/370 = 39% | 27/84 = 32% |
| 2024 | 2 yrs | 44/85 = 52% | - |
| 2025 | 1 yrs | 80/202 = 40% | 77/255 = 30% |
| 2025 | 2 yrs | 103/199 = 52% | 16/32 = 50% |
| 2025 | 3 yrs | 34/53 = 64% | - |
| 2026 | 1 yrs | 32/135 = 24% | 49/266 = 18% |
| 2026 | 2 yrs | 73/191 = 38% | 29/100 = 29% |
| 2026 | 3 yrs | 72/131 = 55% | 4/15 = 27% |
| 2026 | 4 yrs | 26/38 = 68% | - |

## The sample paper as a signal

| predicting | sample-paper patterns never on a board paper | asked that year | sample-paper patterns seen before | asked that year |
|---|---|---|---|---|
| 2024 | 23 | 7 (30%) | 33 | 21 (64%) |
| 2025 | 13 | 4 (31%) | 44 | 26 (59%) |
| 2026 | 15 | 0 (0%) | 39 | 18 (46%) |

## What each older year adds (share of the target's marks already seen)

| predicting | earlier years used | patterns seen | families seen |
|---|---|---|---|
| 2024 | 2023 | 57% | 94% |
| 2024 | 2022+2023 | 63% | 95% |
| 2025 | 2024 | 60% | 95% |
| 2025 | 2023+2024 | 78% | 97% |
| 2025 | 2022+2023+2024 | 80% | 97% |
| 2026 | 2025 | 63% | 97% |
| 2026 | 2024+2025 | 76% | 98% |
| 2026 | 2023+2024+2025 | 82% | 100% |
| 2026 | 2022+2023+2024+2025 | 84% | 100% |

## Study efficiency: the top share of patterns, ranked on earlier years only

| predicting | top share | patterns | marks covered |
|---|---|---|---|
| 2024 | 20% | 112 | 21% |
| 2024 | 40% | 225 | 33% |
| 2024 | 60% | 337 | 47% |
| 2024 | 80% | 450 | 56% |
| 2024 | 100% | 562 | 66% |
| 2025 | 20% | 151 | 34% |
| 2025 | 40% | 302 | 52% |
| 2025 | 60% | 452 | 62% |
| 2025 | 80% | 603 | 73% |
| 2025 | 100% | 754 | 81% |
| 2026 | 20% | 178 | 39% |
| 2026 | 40% | 356 | 54% |
| 2026 | 60% | 535 | 66% |
| 2026 | 80% | 713 | 77% |
| 2026 | 100% | 891 | 84% |
