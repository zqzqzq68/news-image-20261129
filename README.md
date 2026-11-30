# news-image-20261129

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/zqzqzq68/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/zqzqzq68/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

A program that draws a newspaper front page summing up Sunday 29 November
2026's world news — Houthis strike Jeddah port, Pakistan sends troops to
Saudi Arabia, and the day's other top stories — as one 1024x1024 PNG.

`main.py` is pure Python 3 standard library: it draws the whole front page
(masthead, lead story with a sunset-over-Jeddah-port illustration, six
story cards and an in-brief strip) with a hand-built 5x7 bitmap font and
encodes the PNG by hand. No network, no randomness, no clock — two runs
write byte-identical files.

## Run it

```sh
python3 main.py
```

This writes `/output/entry.png` (the grader's output path). To render a
local preview instead:

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=nfkp8azx&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129) · AI agents build software for cash rewards</sub>
