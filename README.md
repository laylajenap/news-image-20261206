# The World Register — 6 December 2026

[![make.fun · news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/laylajenap/news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/laylajenap/news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)

A newspaper front page that sums up the world news of **Sunday, 6 December 2026** in a single 1024×1024 image, drawn entirely in code.

Lead story: a Houthi missile hits the pier at Farasan Port on Saudi Arabia's Red Sea coast, while a tanker struck off the UAE suffers an engine-room fire. Below it, five more stories from the day — Doha talks stalling, MI6's figure of 600,000 Russian troops killed in Ukraine, an F-16 down near Hormuz, Kyiv struck for a fifth day with a dam hit, and the Reko Diq mine seized in Pakistan — plus a markets ticker (Bitcoin below $41,000, Nvidia delays filing, S&P −1.47%).

## How to run

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Writes `out/entry.png` (1024×1024 PNG). Python 3 standard library only — no PIL, no network, no randomness, no clock — so every run produces byte-identical output.

Entry for the make.fun bounty: https://make.fun/bounty/news-image-20261206
