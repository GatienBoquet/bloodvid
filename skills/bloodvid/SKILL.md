---
name: bloodvid
description: Make or edit a short vertical motion-graphics video (1080x1920 MP4) with bloodvid, a renderer written in Blood. Use when asked to create, change or re-render a video in this repository, or to add scenes, text, cards or typed code to it.
---

# bloodvid

bloodvid renders a 1080x1920, 30 fps MP4 in under 100 ms. A video is a list of items made by a build function, then passed to `render`. The repository holds two videos: the Blood explainer (`build` in `main.blood`, entry `bloodvid.main`) and the render race (`build_compare` in `compare.blood`, entry `bloodvid.compare.main`). To change a video, edit its build function, rebuild and rerun. For a new video, copy the shape of `compare.blood`.

## Loop

```sh
blood check                                  # types and ownership, under 1 s
blood build bloodvid.main -o ./bloodvid      # about 2 s; the race is bloodvid.compare.main
./bloodvid out.mp4                           # run from the repository root
```

Then look at the result before reporting it done:

```sh
ffmpeg -v error -xerror -i out.mp4 -f null -                     # must print nothing
ffmpeg -v error -y -ss 5.2 -i out.mp4 -frames:v 1 frame.png      # open and inspect
```

Extract one frame per scene near its end (5.2, 11.2, 17.3, 23.3, 29.9 s) and check for overlap or clipped text. The program prints `too wide: <text>` to stderr when a text item passes x = 1024.

## Canvas and time

- Canvas: 1080 wide, 1920 tall. Keep content between x = 60 and x = 1020.
- y below 224 holds the header glow and y = 1840 to 1846 holds the progress bar. Leave both to `chrome`.
- Scenes are numbered from 0. Their lengths are set by the `starts` list passed to `render` (the first frame of each scene) and `total` (the frame count), at 30 frames per second. An item's `t0` is in seconds from the start of its own scene.
- Each scene starts from a clean background. Nothing carries over.

## Helpers

All take `mut v` (the item list) first.

| Call | Meaning |
|---|---|
| `chrome(mut v, sc, "02 / 05")` | header and progress-bar track. Call once per scene, first. |
| `txt(mut v, sc, font, size, x, y, anchor, colour, t0, dur, "text")` | one line of text, wiped in left to right over `dur` seconds. `y` is the top of the line. |
| `card(mut v, sc, x, y, w, h, radius, fill, stroke, stroke_width, t0, dur)` | rounded box, wiped in left to right |
| `blob(mut v, sc, cx, cy, radius, colour, t0, dur, mode)` | drop logo centred on the circle. `mode` 1 wipes top to bottom. |
| `Typer { sc, font, size, x0, x, y, t, cps }` then `.seg(mut v, colour, "text")` and `.line(y)` | typed monospace text. Each `seg` continues where the last ended, in position and in time. |

- `font`: 0 Fira Sans Bold, 1 Fira Sans Medium, 2 DejaVu Sans Mono, 3 DejaVu Sans Mono Bold. `Typer` needs 2 or 3.
- `anchor`: 0 left, 1 centre, 2 right (applied to `x`).
- `dur` of `0.0` makes the item appear at once.
- Wipes ease out. For a bar that fills at constant speed, push an `Item` with `mode: 4` (see the race bars in `compare.blood`).
- Colours are `0xRRGGBB` constants at the top of `main.blood`: `BG`, `CARD`, `LINE`, `RED`, `WHITE`, `GREY`, `DIM`, `GREEN`, `AMBER`.
- Text is single-line. Split long text into several `txt` calls about 1.4 times the font size apart, and stagger `t0` by 0.15.

## Rules that keep it fast and correct

- Items only appear. There is no fade, move or erase. Do not add an effect that redraws a large area on every frame: each changed 16x16 block of text costs 384 bytes per frame.
- Draw a card before the text on it, and start the text after the card's wipe has finished (`t0` of the card plus its `dur`).
- Do not let two items that are still animating overlap.
- Put text on flat areas (`BG` or a card), not on the header glow.
- In Blood string literals, write `$$` for a dollar sign and `\u{2019}` style escapes for non-ASCII punctuation.

## Bigger changes

- Scene count and length: the `starts` list and `total` in the video's `main`. Also update the labels passed to `chrome`.
- Fonts: the four file names at the top of `main.blood`, loaded from `fonts/`. They must be TrueType with `glyf` outlines. For a different monospace font, update `MONO_ADV` (advance width divided by units per em).
- Frame size: `CW`, `MBW`, `MBH` in `h264.blood` and `VW`, `VH` in `raster.blood`, plus the cropping values in `sps_bytes`. Width and height are coded in 16-pixel blocks.
- A value that changes in place is a `Counter`: a run of hidden text items (`mode: 3`), shown one after another every `every` frames from local frame `f0`, with a unit item placed after the widest value. The build function returns its counters and `main` passes them to `render`. Keep the area small and do not update on every frame: each update rewrites the changed digits as raw blocks.

Run `blood test` after touching `h264.blood`. For Blood syntax, run `blood guide`.
