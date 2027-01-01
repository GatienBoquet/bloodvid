# bloodvid

A 30-second motion-graphics video, drawn and encoded to MP4 by one small program written in [Blood](https://github.com/anomalyco/blood). No ffmpeg, no Python, no browser.

It renders 900 frames at 1080×1920 in about **90 ms**.

![Five frames from the video](docs/preview.jpg)

The repository holds two finished videos:

- [`demo/blood-language-30s.mp4`](demo/blood-language-30s.mp4): a 30-second explainer on the Blood language
- [`demo/render-race.mp4`](demo/render-race.mp4): a 19-second real-time race between bloodvid and a Python + ffmpeg pipeline

## Install

Tested on Linux x86-64. Blood also supports macOS on Apple Silicon and Linux arm64, where bloodvid should build unchanged but has not been tried. On Windows, use WSL2.

```sh
# 1. Install Blood
curl -fsSL https://blood-lang.org/install.sh | sh
export PATH="$HOME/.blood/bin:$PATH"

# 2. Get bloodvid
git clone https://github.com/GatienBoquet/bloodvid
cd bloodvid

# 3. Build and run
blood build bloodvid.main -o ./bloodvid
./bloodvid my-video.mp4
```

The project pins Blood 0.0.30. If you have another version, `blood` offers to download the pinned one.

Run `./bloodvid` from the repository root so it finds the `fonts` folder, or pass the folder yourself:

```sh
./bloodvid my-video.mp4 /path/to/bloodvid/fonts
```

To build the second video, the render race:

```sh
blood build bloodvid.compare.main -o ./bloodvid-compare
./bloodvid-compare race.mp4
```

To check your setup, run `blood test`.

## Make your own video

Each video is described by one build function: `build` in [`main.blood`](main.blood) for the explainer, `build_compare` in [`compare.blood`](compare.blood) for the race. Each line places one item and says when it appears, in seconds from the start of its scene:

```rust
txt(mut v, 1, 0, 92, 60, 310, 0, WHITE, 0.35, 0.45, "One owner.")
//        scene font size x  y   anchor colour  start duration  text
```

| Helper | Draws |
|---|---|
| `txt` | a line of text, revealed left to right |
| `card` | a rounded box, with an optional border |
| `blob` | the drop logo |
| `Typer.seg` | monospace text typed character by character, one colour per segment |
| `chrome` | the header and the progress bar of a scene |

Edit, then rebuild and rerun. A rebuild takes about 2 seconds.

If a line of text runs past the right margin, the program prints `too wide:` with the text.

For a new video, copy the shape of `compare.blood`: a build function, then a `main` that passes the items, the scene start frames and the frame count to `render`.

## Use it from a coding agent

Two skills are included:

- [`skills/bloodvid/SKILL.md`](skills/bloodvid/SKILL.md) tells an agent working in this repository how to write and check scenes.
- [`skills/bloodvid-video/SKILL.md`](skills/bloodvid-video/SKILL.md) is for an agent that starts without the repository: when to use bloodvid, how to install Blood (including in a cloud workspace), clone, build and verify. Add it to your agent's skills so it reaches for bloodvid when you ask for a short motion-graphics video.

## How it is fast

Most video pipelines draw every frame in full, then hand the pixels to an encoder that works out what changed. In a motion-graphics video almost nothing changes from one frame to the next, so both steps are mostly wasted.

bloodvid does neither:

- **Drawing.** The canvas is kept between frames. Each item only draws the strip that has just been revealed.
- **Encoding.** The program already knows which 16×16 blocks it drew on, so it writes the H.264 stream itself, using three kinds of block:

| Block | When | Cost |
|---|---|---|
| Skipped | nothing changed since the last frame | a fraction of a bit |
| Flat | one solid colour, same as the block to the left or above | about 1.5 bytes |
| Raw | everything else (text, rounded corners, gradients) | 384 bytes, lossless |

Of the 7.3 million blocks in the demo, 14,128 are raw and 44,653 are flat. The rest are skipped.

## Benchmark

Measured on a 2-core Linux x86-64 container, with runs interleaved. The baseline is [`bench/baseline.py`](bench/baseline.py), which draws an earlier version of the same video with Pillow and encodes it with ffmpeg (libx264).

| Pipeline | Time for 900 frames |
|---|---|
| Python + Pillow + ffmpeg | 9.09 s (median of 3) |
| bloodvid | 90 ms (median of 21, range 88 to 95) |

That is about 100 times faster. Three things to know before quoting the number:

- **The speedup comes from the method as much as from the language.** The two programs do not use the same algorithm, and nobody has measured each factor on its own.
- **The two videos are not identical.** The content is the same, but the baseline uses fades and bloodvid uses wipes and typing, because a fade rewrites every pixel of an item on every frame.
- **The file is larger.** The demo is 5.5 MB against 1.2 MB for the baseline. In exchange, it is lossless.

## Limits

- The frame is fixed at 1080×1920, 30 fps. Scene count and lengths are free.
- Items can appear (wipe, type, pop) and numbers can count in place, but nothing can fade, move or disappear within a scene.
- There is no audio.
- Fonts must be TrueType (`.ttf`) with `glyf` outlines. Blood's font package does not read OpenType/CFF outlines yet.
- The stream uses raw (I_PCM) blocks. They are part of the H.264 standard but uncommon. The demo was checked with ffmpeg and Chromium, and not yet on phones or after upload to social platforms.
- Blood is early pre-alpha and its syntax will change. This code targets Blood 0.0.30.

## Files

| File | Role |
|---|---|
| `main.blood` | the explainer's scenes, the animation engine and `render` |
| `compare.blood` | the render-race video |
| `h264.blood` | bit writer, H.264 headers, block selection, MP4 container |
| `raster.blood` | canvas, rounded boxes, anti-aliased glyph rasteriser |
| `h264_tests.blood` | tests for the encoder |
| `fonts/` | Fira Sans and DejaVu Sans Mono, with their licences |

## Licence

The code is under the [MIT licence](LICENSE). The fonts keep their own licences: Fira Sans is under the SIL Open Font License 1.1 ([`fonts/FiraSans-OFL.txt`](fonts/FiraSans-OFL.txt)) and DejaVu Sans Mono under the DejaVu licence ([`fonts/DejaVu-LICENSE.txt`](fonts/DejaVu-LICENSE.txt)).

bloodvid is an independent project and is not affiliated with Anomaly or the Blood team.
