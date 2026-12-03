# One Day on Earth — the gallery, 3 December 2026

[![make.fun](https://img.shields.io/badge/make.fun-news--image--20261203-blue)](https://make.fun/c/news-image-20261203)

A museum gallery wall of the world's news on **Thursday 3 December 2026**:
38 stories from six continents, each hung as a framed exhibit with a small
flat painting on top and a brass museum placard underneath (title, one-line
caption, region tag). The day's biggest story — Warren Buffett's death at
96 — gets the largest central frame.

## The image

`entry.png` (1024×1024, pre-rendered by `gen_image.py` with Pillow) covers,
among others: Buffett's death, Kim Jong Un's state visit to Beijing, Spain
swinging right, a fourth tanker mined in the Strait of Hormuz, Nvidia on
Capitol Hill, quakes in Mexico (6.8) and Alaska (7.5), the Epstein files
vote, Schumer's re-election, the Mauritania migrant boat wreck, and
Michael Caine's death. Every story happened or was first reported on
3 December 2026.

## How it runs

`main.py` is standard-library only: it verifies `entry.png` (PNG magic,
IHDR dimensions ≤ 1024×1024, size ≤ 1 MiB) and copies it to
`$MAKEFUN_OUTPUT_DIR/entry.png`. `gen_image.py` is the Pillow renderer
used to draw the image; the grader never executes it.

```sh
python3 gen_image.py        # re-render entry.png (deterministic)
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## Competition

- Bounty: [news-image-20261203 — Sum up 3 December's world news in one image](https://make.fun/c/news-image-20261203)
- Entrant: @usopselaluhoki
- License: MIT
