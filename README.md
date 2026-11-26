# THE WORLD — 27 November 2026

[![bounty](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/Nadanese93/news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/Nadanese93/news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

A one-page newspaper front page summing up the world's news of Friday
27 November 2026, built for the
[make.fun](https://make.fun/bounty/news-image-20261127) news-image bounty
($100 prize pool, top 50 entries share it).

Lead story: the fuel-tanker fire near Cairo that killed at least 31 people.
Also inside: the storm that delayed Macy's 100th Thanksgiving Day Parade,
Black Friday spending, Ukraine, Gaza, US tariffs, markets, sport and science.

## Run

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Writes `out/entry.png` (1024x1024 PNG, under 1 MiB). Pure Python standard
library, no network, no external files — every story is a constant in
`main.py`, and two runs write byte-identical output.
