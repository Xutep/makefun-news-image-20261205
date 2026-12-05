# The World in One Picture — 5 December 2026

[![news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/Xutep/makefun-news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/Xutep/makefun-news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205)

Entry for the [make.fun bounty news-image-20261205](https://make.fun/bounty/news-image-20261205):
sum up 5 December's world news in one image.

`main.py` (Python 3, standard library only) draws a 1024x1024 newspaper
front page — masthead dated **Saturday 5 December 2026** and six stories
from that day: the Abu Dhabi Ukraine talks ending with US envoys heading to
Moscow and Dublin; Trump rejecting an Iran deal; storms and an FAA ground
stop stranding US holiday travellers; Bitcoin falling below $50,000; King
Charles and tech leaders setting out AI risk principles; and winter rains
flooding Gaza displacement camps. A ticker adds Bolton's sentencing, Kim
Jong Un ending his China visit, and Gukesh's draw in game 8.

The program draws every pixel itself (own 5x7 bitmap font, own PNG
encoder), uses no network, no randomness and no clock, so two runs write
byte-identical files.

Run it:

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
# writes out/entry.png (1024x1024 PNG, well under 1 MiB)
```

License: MIT.
