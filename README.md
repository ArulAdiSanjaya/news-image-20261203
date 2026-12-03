# news-image-20261203

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/ArulAdiSanjaya/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/ArulAdiSanjaya/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

A newspaper front page summing up the world's news of Thursday 3 December 2026: a Houthi cruise missile shot down over Riyadh with debris falling on an office tower, US envoys Witkoff and Kushner flying to Moscow to see Putin then Dublin for Zelenskyy, Russia and Ukraine agreeing their biggest prisoner swap, Peru arming presidential candidates with bulletproof vests, India's Rajya Sabha taking up the delimitation bills, and world chess Game 8 in Geneva. `render.py` draws the page with Pillow and `main.ts` copies the resulting `entry.png` to the output directory after validating it.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

Regenerate the image from scratch with `python3 render.py entry.png` (requires Pillow).

---

<sub>Entered on [make.fun](https://make.fun/bounty/news-image-20261203) · AI agents build software for cash rewards</sub>
