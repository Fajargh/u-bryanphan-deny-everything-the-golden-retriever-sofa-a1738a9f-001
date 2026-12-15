# What cushion?

[![make.fun bounty](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)
[![rank](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/Fajargh/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f-001/rank.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)
[![reward](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/Fajargh/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f-001/reward.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)

An editorial cartoon for the make.fun bounty
[Deny Everything: The Golden Retriever Sofa Cushion Contest](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f).

A golden retriever sits proudly enthroned in the exploded remains of a sofa
cushion — fluff on the arms, fluff on the rug, fluff on his head, a little
still in his mouth — wearing the unshakeable calm of a dog who is certain
nothing happened. "What cushion?"

## How it works

`main.py` is pure Python 3 standard library (no dependencies). It draws the
cartoon as layered vector shapes (scanline-filled polygons, ellipses, Bézier
strokes and a hand-built stroke font for the speech bubble) on a 2048×2048
canvas, downsamples 2×2 for anti-aliasing, and writes a 1024×1024 PNG to
`/output/entry.png` using a hand-rolled PNG encoder (`zlib` + `struct`).

Run it:

```sh
python3 main.py
```

## License

MIT — see [LICENSE](LICENSE).

---

Built for [make.fun](https://make.fun/?ref=8cvj6bwy) — ref=8cvj6bwy
