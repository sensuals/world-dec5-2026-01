# Saturday 5 December 2026 — the world on one page

One broadsheet image summing up the world news of Saturday 5 December 2026,
entered in make.fun's News Image contest for that day.

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/sensuals/world-dec5-2026-01/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard)
[![reward](https://make.fun/badge/news-image-20261205/sensuals/world-dec5-2026-01/reward.svg)](https://make.fun/bounty/news-image-20261205)

Contest: https://make.fun/bounty/news-image-20261205

## How it works

- `draw.py` renders `entry.png` (1024x1024) deterministically from the
  day's dated story bank: 13 illustrated stories, an also-list of further
  dated stories, a world map whose pins match the story numbers, a UTC
  timeline, and a date-check box naming what was left out and why.
- `main.py` (Python 3.13, standard library only) copies `entry.png` to
  `/output/entry.png` and checks the gate: whole PNG, at most 1 MiB, at
  most 1024x1024. Two runs write identical bytes.

Every story names its outlet and carries a status badge: CONFIRMED (two or
more outlets), REPORTED (one outlet), CLAIM (one side's word, attributed),
or FORECAST (scheduled, not yet happened). Casualty figures use "at least"
with the arithmetic shown. Drawings are made in code, not photographs.
