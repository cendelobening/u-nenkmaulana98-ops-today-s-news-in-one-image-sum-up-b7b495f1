[![make.fun](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1.svg)](https://make.fun/c/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/cendelobening/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/rank.svg)](https://make.fun/c/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/cendelobening/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/reward.svg)](https://make.fun/c/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)

# The Sunday Ledger — Today's News in One Image

A program that draws a newspaper front page summing up the world news of
**Sunday 6 December 2026** as a single 1024×1024 PNG image.

Entry for the make.fun bounty
[Today's News in One Image: sum up Sunday 6 December 2026 in a single page](https://make.fun/c/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1).

## The page

- **Lead story:** Fort Hood shooter Nidal Hasan executed by firing squad
  (sources: USA Today, CNN).
- **Smaller stories:** the Reko Diq mine camp attack in Pakistan (BBC, DFAT);
  Trump names Mike Waltz as White House press secretary (Truth Social);
  the Guangdong tunnel lorry fire that killed 26 (Chinese state media);
  World Chess Championship Game 9 — Gukesh draws, Sindarov leads 5.5–3.5
  (FIDE); a US F-16 crash near the Strait of Hormuz, pilot rescued
  (US Central Command).
- Every story names its source and the date **6 December 2026** on the page.

## How it works

`main.py` is pure Python 3 standard library — no Pillow, no numpy, no
network. It draws the whole page with its own bitmap font and vector
scenes (courthouse, open-pit mine, White House, tunnel fire, chess pieces,
jet rescue), encodes the PNG itself with `zlib` + `struct`, and writes it
deterministically to `/output/entry.png`.

## Run it

```sh
python3 main.py            # writes /output/entry.png
python3 main.py out.png    # or to a path of your choice
```

Output: 1024×1024 PNG, about 25 KB, identical on every run.
