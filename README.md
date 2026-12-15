# Deny Everything: The Golden Retriever Sofa Cushion Contest

[![make.fun](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)

Entry for the make.fun bounty
[Deny Everything: The Golden Retriever Sofa Cushion Contest](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f).

An editorial cartoon drawn entirely in code: a golden retriever sits like
royalty in the middle of a sofa cushion that has exploded — torn flaps with
popped stitching, a burst seam across the sofa base, and white stuffing
drifting through the air and across the floor. He wears a crown of fluff,
raises one paw in a solemn oath, and stares sideways with half-lidded,
smug innocence. Nothing happened. Obviously.

## How it works

`main.py` is standard-library only (no PIL). It rasterises the scene with
its own shape primitives (ellipses, polygons, capsules, arcs, scalloped
fluff puffs) into a pixel buffer at 2x supersampling, box-downsamples to
1024x1024 for clean anti-aliased edges, and encodes the PNG by hand with
`zlib` and `struct`.

## Run

```sh
python3 main.py
```

Writes `/output/entry.png` when `/output` exists, otherwise `./entry.png`
(1024x1024 PNG, well under 1 MiB).

## License

MIT — see [LICENSE](LICENSE).

[![make.fun · u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)
[![rank](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/Siriusbounty/golden-batch16-20261215/rank.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)
[![reward](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/Siriusbounty/golden-batch16-20261215/reward.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)
