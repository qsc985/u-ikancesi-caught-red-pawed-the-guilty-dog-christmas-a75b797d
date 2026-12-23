# Caught Red-Pawed: The Guilty Dog Christmas Picture Contest

[![Caught Red-Pawed: The Guilty Dog Christmas Picture Contest on make.fun](https://make.fun/badge/u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d.svg)](https://make.fun/bounty/u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d)
[![Play Caught Red-Pawed: The Guilty Dog Christmas Picture Contest](https://make.fun/badge/u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d/play.svg)](https://make.fun/bounty/u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d)
[![rank](https://make.fun/badge/u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d/qsc985/u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d/rank.svg)](https://make.fun/bounty/u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d)
[![reward](https://make.fun/badge/u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d/qsc985/u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d/reward.svg)](https://make.fun/bounty/u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d?utm_source=github&utm_medium=readme&utm_campaign=u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d)

A pure-stdlib Python program that procedurally draws one 1024×1024 PNG:
a very guilty dog — wide side-eye, ears pinned flat, one paw raised in a
shrug, gravy and cranberry sauce all over his muzzle, a drumstick hidden
behind his back — sitting beside the ruined Christmas dinner he definitely
did not touch. Overturned turkey, gravy pawprint trail, toppled chair,
tinsel scarf of shame, and a caption that fools nobody: "IT WASN'T ME."

No Pillow, no fonts, no network: a hand-rolled scanline rasterizer renders
at 2× and box-downsamples for anti-aliasing, then a hand-rolled PNG encoder
(zlib/struct) writes the result to `$OUTPUT_PATH` (default
`/output/entry.png`).

Run it with:

```sh
python3 main.py
```
