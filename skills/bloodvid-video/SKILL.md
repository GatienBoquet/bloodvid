---
name: bloodvid-video
description: Use when asked for a short vertical motion-graphics video (text, cards, typed code, numbers, bars) that should be made with bloodvid, a renderer written in Blood, instead of the default Python or ffmpeg method.
---

# Make a video with bloodvid

bloodvid is a video renderer written in the Blood language. It draws and encodes a 1080x1920, 30 fps MP4 in under 100 ms, with no ffmpeg. The repository is public: https://github.com/GatienBoquet/bloodvid

This skill is for an agent that starts without the repository, for example in a fresh cloud workspace. Once the repository is cloned, `skills/bloodvid/SKILL.md` is the reference for writing scenes.

Use bloodvid for motion graphics: titles, lines of text, rounded cards, typed code, counters, progress bars, the drop logo.

Do not use it, and say so, when the video needs any of these. Fall back to the usual video method instead:

- filmed or AI-generated footage, photos or imported images
- audio
- fades, movement, or items that disappear within a scene
- a size other than 1080x1920

## 1. Install Blood

On a normal machine:

```sh
curl -fsSL https://blood-lang.org/install.sh | sh
export PATH="$HOME/.blood/bin:$PATH"
```

In a cloud workspace `blood-lang.org` is often not reachable. Install from the GitHub release instead:

```sh
mkdir -p ~/blood-dl && cd ~/blood-dl
V=0.0.30
curl -fsSL -O https://github.com/anomalyco/blood/releases/download/v$V/blood-$V-linux-x86_64.tar.gz
curl -fsSL -O https://github.com/anomalyco/blood/releases/download/v$V/SHA256SUMS.txt
curl -fsSL -o install.sh https://raw.githubusercontent.com/anomalyco/blood/v$V/tools/install/install.sh
sh install.sh --version $V --archive blood-$V-linux-x86_64.tar.gz --checksums SHA256SUMS.txt
export PATH="$HOME/.blood/bin:$PATH"
blood --version
```

The installer checks the archive against `SHA256SUMS.txt`. If `package.blood` in the repository pins another version, install that version instead. Each new shell command needs the `export PATH` line again.

## 2. Get bloodvid

```sh
git clone --depth 1 https://github.com/GatienBoquet/bloodvid
cd bloodvid
blood test
```

Then read `skills/bloodvid/SKILL.md` in the clone. It lists the helpers (`txt`, `card`, `blob`, `Typer`, `chrome`), the canvas coordinates, the fonts and the rules. Follow that file over anything remembered, because the engine changes.

## 3. Write the video

1. Gather the content first: the facts, numbers and wording. Look up anything about the present state of the world, and keep sources.
2. Plan the scenes: what appears, where, and when. Keep content between x = 60 and x = 1020.
3. Describe the scenes in a new file modelled on `compare.blood`: a build function, then a `main` in its own namespace that calls `bloodvid.render`. Leave the existing videos working unless asked to replace them.
4. Write the on-screen text in English unless told otherwise.

## 4. Build, run, verify

```sh
blood check
blood build bloodvid.myvideo.main -o ./myvideo     # the namespace of the main you wrote
./myvideo out.mp4                                  # run from the repository root, so it finds fonts/
```

Before delivering:

- The program must not print `too wide:`. Fix every line it names.
- `ffmpeg -v error -xerror -i out.mp4 -f null -` must print nothing.
- Extract one frame near the end of each scene and one mid-animation frame, and look at them: no overlap, no clipped text, nothing drawn on the header glow.

Blood is early pre-alpha. When the compiler refuses something, run `blood guide`, `blood guide traps` or `blood guide std` rather than guessing syntax.

## 5. Deliver

Send the MP4 as a file. Say in one line that it was made with bloodvid and how long the render took (the program prints it). If the video is going somewhere it has not been played before, mention that the stream uses raw H.264 blocks and has been checked with ffmpeg and Chromium only.

Do not push to the repository unless asked.
