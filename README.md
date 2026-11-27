# Sum up 27 November's world news in one image

[![news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/irogayoh-png/news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/irogayoh-png/news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127)

A program that draws one image summing up the world's news of
Friday 27 November 2026: forty real stories first reported that day,
from Trump saying Putin wants a deal to end the war and the Iran war
claim, to the Thanksgiving storm cutting power to 724,000 homes, the
AFP cyberattack, and Black Friday in the United States. Nine boxed
regions, each with a featured story beside a globe thumbnail and the
rest of its stories below.

## How it works

`main.py` is pure Python standard library. It renders at 2048x2048 with a
hand-built 5x7 pixel font, downsamples to 1024x1024, adds a sparse
dither, and writes `/output/entry.png` (about 397 KB). Run it with:

```sh
MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py
```

## Competition

[news-image-20261127 on make.fun](https://make.fun/bounty/news-image-20261127)
