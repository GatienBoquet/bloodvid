#!/usr/bin/env python3
"""30 s vertical explainer on the Blood language. Pillow draws frames, ffmpeg encodes.
usage: make.py still <t> [<t> ...]   -> stills.jpg contact sheet (global seconds)
       make.py render                 -> scene_N.mp4 + timings.json
"""
import sys, os, json, time, subprocess, math
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, SCENE = 1080, 1920, 30, 6.0
NF = int(SCENE * FPS)
HERE = os.path.dirname(os.path.abspath(__file__))
BG = (11, 8, 10); CARD = (24, 18, 21); LINE = (66, 40, 46)
RED = (232, 38, 56); WHITE = (246, 240, 240); GREY = (158, 146, 150); DIM = (104, 94, 98)
GREEN = (126, 211, 148); AMBER = (240, 190, 110)
FD = "/usr/share/fonts/opentype/inter/"; MD = "/usr/share/fonts/truetype/dejavu/"
_fc = {}
def font(kind, size):
    k = (kind, size)
    if k not in _fc:
        path = {"bold": FD + "InterDisplay-Bold.otf", "med": FD + "InterDisplay-Medium.otf",
                "mono": MD + "DejaVuSansMono.ttf", "monob": MD + "DejaVuSansMono-Bold.ttf"}[kind]
        _fc[k] = ImageFont.truetype(path, size)
    return _fc[k]

def clamp(x): return 0.0 if x < 0 else 1.0 if x > 1 else x
def ease(p): return 1 - (1 - p) ** 3
def A(t, s, d=0.5): return ease(clamp((t - s) / d))
def mix(a, b, p): return tuple(int(a[i] + (b[i] - a[i]) * p) for i in range(3))

def make_bg():
    small = Image.new("RGB", (54, 96))
    px = small.load()
    for y in range(96):
        for x in range(54):
            d = math.hypot((x - 27) / 40, (y + 6) / 60)
            g = max(0.0, 1 - d) ** 2 * 0.55
            px[x, y] = mix(BG, (120, 12, 24), g)
    return small.resize((W, H), Image.BICUBIC)
BGIMG = None

def drop(d, cx, cy, r, col):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
    d.polygon([(cx - r * 0.86, cy - r * 0.5), (cx + r * 0.86, cy - r * 0.5), (cx, cy - r * 2.3)], fill=col)

def wrap(s, f, width):
    out = []
    for para in s.split("\n"):
        cur = ""
        for w in para.split(" "):
            trial = (cur + " " + w).strip()
            if f.getlength(trial) <= width or not cur: cur = trial
            else: out.append(cur); cur = w
        out.append(cur)
    return out

def text(d, x, y, s, f, col, a=1.0, dy=36, bg=BG, anchor="la", width=None, lh=1.18):
    """Fade + rise. Returns y after the block."""
    lines = wrap(s, f, width) if width else s.split("\n")
    step = int(f.size * lh)
    if a > 0:
        c = mix(bg, col, a); yy = y + (1 - a) * dy
        for i, ln in enumerate(lines):
            d.text((x, yy + i * step), ln, font=f, fill=c, anchor=anchor)
    return y + len(lines) * step

def card(d, x, y, w, h, a=1.0, r=28):
    if a > 0:
        d.rounded_rectangle([x, y + (1 - a) * 36, x + w, y + h + (1 - a) * 36], r,
                            fill=mix(BG, CARD, a), outline=mix(BG, LINE, a), width=2)

def typed(d, x, y, segs, f, n, cursor=False, t=0.0):
    """segs: [(text, colour)]. Draw first n chars. Returns total length."""
    adv = f.getlength("M"); cx = x; left = n
    for s, col in segs:
        if left <= 0: break
        part = s[:left]
        d.text((cx, y), part, font=f, fill=col); cx += adv * len(part); left -= len(part)
    total = sum(len(s) for s, _ in segs)
    if cursor and 0 <= n <= total and int(t * 3) % 2 == 0:
        d.rectangle([cx + 3, y + 4, cx + 3 + adv * 0.55, y + f.size], fill=RED)
    return total

def chrome(d, i, gt):
    drop(d, 74, 122, 13, RED)
    d.text((100, 96), "BLOOD", font=font("bold", 34), fill=WHITE)
    d.text((W - 60, 98), f"0{i + 1} / 05", font=font("mono", 30), fill=DIM, anchor="ra")
    d.rounded_rectangle([60, 1838, W - 60, 1844], 3, fill=(40, 30, 33))
    d.rounded_rectangle([60, 1838, 60 + (W - 120) * clamp(gt / 30.0), 1844], 3, fill=RED)

def head(d, t, kicker, title):
    text(d, 60, 250, kicker, font("monob", 32), RED, A(t, 0.2))
    return text(d, 60, 310, title, font("bold", 92), WHITE, A(t, 0.35), width=960, lh=1.08)

# ---------------------------------------------------------------- scenes
def s1(d, t):
    fall = ease(clamp((t - 0.2) / 0.7))
    drop(d, W // 2, int(-80 + fall * 640), 62, RED)
    text(d, W // 2, 690, "Blood", font("bold", 300), WHITE, A(t, 0.8, 0.6), anchor="ma")
    y = text(d, W // 2, 1080, "\u201cA stupidly fast language\nfor building anything.\u201d", font("med", 62), WHITE,
             A(t, 1.6), anchor="ma")
    text(d, W // 2, y + 14, "\u2014 the project README", font("med", 34), DIM, A(t, 2.0), anchor="ma")
    for k, (s, st) in enumerate([("systems language", 2.6), ("native + WebAssembly", 3.0), ("by Anomaly", 3.4)]):
        a = A(t, st); yy = 1370 + k * 96
        if a > 0:
            f = font("mono", 38); w = f.getlength(s) + 72; x0 = W / 2 - w / 2; o = (1 - a) * 36
            d.rounded_rectangle([x0, yy + o, x0 + w, yy + 72 + o], 36, outline=mix(BG, RED, a), width=3)
            d.text((W / 2, yy + 36 + o), s, font=f, fill=mix(BG, WHITE, a), anchor="mm")

def s2(d, t):
    head(d, t, "MEMORY", "One owner.\nNo GC. No lifetime syntax.")
    rows = [("f(x)", "read-only borrow", 1.5), ("f(mut x)", "exclusive, mutable", 2.3), ("f(move x)", "ownership moves", 3.1)]
    for k, (code, lab, st) in enumerate(rows):
        a = A(t, st); y = 800 + k * 200
        card(d, 60, y, 960, 164, a)
        if a > 0:
            o = (1 - a) * 36
            kw = code[2:-3] if k else ""
            f = font("monob", 54); adv = f.getlength("M"); x = 104
            for s, col in [("f(", WHITE), (kw, RED), (" x)" if k else "x)", WHITE)]:
                d.text((x, y + 50 + o), s, font=f, fill=mix(CARD, col, a)); x += adv * len(s)
            d.text((976, y + 82 + o), lab, font=font("med", 40), fill=mix(CARD, GREY, a), anchor="rm")
    text(d, 60, 1450, "The call site says how a value is passed. The compiler checks ownership at compile time.",
         font("med", 42), GREY, A(t, 4.0), width=960, lh=1.3)

def s3(d, t):
    head(d, t, "EFFECTS", "Side effects live in the signature.")
    card(d, 50, 760, 980, 420, A(t, 1.0))
    f = font("mono", 38); n = int(max(0, t - 1.4) * 55)
    lines = [[("fn ", RED), ("page_size", WHITE), ("() -> ", GREY), ("u64", AMBER)],
             [("    needs", RED), (" { ", GREY), ("std.sys.Fs", GREEN), (" } {", GREY)],
             [("  std.sys.Fs.", GREY), ("read_text", WHITE), ("(", GREY), ("\"page_size.txt\"", AMBER), (")", GREY)],
             [("      ?? ", RED), ("\"\"", AMBER)],
             [("  \u2026", DIM)],
             [("}", GREY)]]
    if t > 1.4:
        for k, segs in enumerate(lines):
            tot = sum(len(s) for s, _ in segs)
            typed(d, 88, 796 + k * 58, segs, f, n, cursor=(0 <= n <= tot), t=t)
            n -= tot
            if n < 0: break
    text(d, 60, 1196, "abridged from the README", font("med", 30), DIM, A(t, 1.2))
    for k, (kw, lab, st) in enumerate([("needs", "declares what a function touches", 3.6),
                                       ("provide", "tests swap in std.sys.MemFs", 4.1),
                                       ("??", "supplies a default value", 4.6)]):
        a = A(t, st); y = 1300 + k * 100
        text(d, 60, y, kw, font("monob", 42), RED, a)
        text(d, 290, y + 2, lab, font("med", 40), GREY, a)

def s4(d, t):
    head(d, t, "NUMBERS", "What the repo reports.")
    a = A(t, 1.0); card(d, 60, 620, 960, 470, a)
    if a > 0:
        p = ease(clamp((t - 1.1) / 1.0)); v = 3.0 - 2.8 * p
        d.text((104, 650 + (1 - a) * 36), f"{v:.1f} s", font=font("bold", 190), fill=mix(CARD, RED, a))
    text(d, 104, 880, "to re-check a one-line change to a compiler function, in Blood\u2019s own 3.6 million lines",
         font("med", 40), WHITE, A(t, 1.8), bg=CARD, width=870, lh=1.28)
    a = A(t, 2.8); card(d, 60, 1130, 960, 440, a)
    if a > 0:
        o = (1 - a) * 36; g = ease(clamp((t - 3.1) / 0.9))
        d.text((104, 1156 + o), "25\u201327%", font=font("bold", 130), fill=mix(CARD, RED, a))
        d.text((976, 1240 + o), "smaller .wasm (gzip)", font=font("med", 38), fill=mix(CARD, WHITE, a), anchor="rm")
        for k, (lab, frac, col) in enumerate([("Rust", 1.0, DIM), ("Blood", 0.74, RED)]):
            y = 1360 + k * 86 + o
            d.text((104, y + 24), lab, font=font("mono", 34), fill=mix(CARD, GREY, a), anchor="lm")
            d.rounded_rectangle([250, y, 250 + max(20, 726 * frac * g), y + 48], 10, fill=mix(CARD, col, a))
    text(d, 60, 1610, "The project\u2019s own figures, not independently verified. No runtime-speed benchmarks published.",
         font("med", 32), DIM, A(t, 4.0), width=960, lh=1.3)

def s5(d, t):
    head(d, t, "STATUS", "Early days.")
    for k, (s, st) in enumerate([("Early pre-alpha: syntax and APIs will change", 1.0),
                                  ("Ownership checker has known gaps", 1.5),
                                  ("Crypto and TLS are unaudited", 2.0),
                                  ("MIT licensed", 2.5)]):
        a = A(t, st); y = 560 + k * 92
        if a > 0: drop(d, 78, y + 34 + (1 - a) * 36, 11, mix(BG, RED, a))
        text(d, 116, y, s, font("med", 42), WHITE, a)
    card(d, 60, 990, 960, 250, A(t, 3.0))
    f = font("mono", 42); n = int(max(0, t - 3.3) * 30)
    if t > 3.3:
        l1 = [("$ ", RED), ("blood new hello && cd hello", WHITE)]; l2 = [("$ ", RED), ("blood run", WHITE)]
        tot = typed(d, 100, 1040, l1, f, n, cursor=(n <= 29), t=t)
        if n > tot: typed(d, 100, 1120, l2, f, n - tot, cursor=True, t=t)
    a = A(t, 4.6)
    if a > 0: drop(d, W // 2, 1420 + (1 - a) * 36, 34, mix(BG, RED, a))
    text(d, W // 2, 1490, "blood-lang.org", font("bold", 96), WHITE, a, anchor="ma")
    text(d, W // 2, 1620, "github.com/anomalyco/blood", font("mono", 36), GREY, A(t, 4.9), anchor="ma")

SCENES = [s1, s2, s3, s4, s5]

def frame(i, t):
    global BGIMG
    if BGIMG is None: BGIMG = make_bg()
    img = BGIMG.copy(); d = ImageDraw.Draw(img)
    SCENES[i](d, t); chrome(d, i, i * SCENE + t)
    fa = min(clamp(t / 0.35) if i else 1.0, clamp((SCENE - t) / 0.35) if i < 4 else clamp((SCENE - t) / 0.6))
    if fa < 1: img = Image.blend(BGIMG if i < 4 else Image.new("RGB", (W, H), (0, 0, 0)), img, fa)
    return img

def render(i):
    tmp = os.path.join(HERE, f"scene_{i}.tmp.mp4"); out = os.path.join(HERE, f"scene_{i}.mp4")
    t0 = time.time(); draw = 0.0
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "18",
                          "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for fnum in range(NF):
        a = time.time(); img = frame(i, fnum / FPS); draw += time.time() - a
        p.stdin.write(img.tobytes())
    p.stdin.close(); rc = p.wait()
    if rc: raise SystemExit(f"ffmpeg failed scene {i}")
    os.replace(tmp, out)
    return {"scene": i + 1, "frames": NF, "wall_s": round(time.time() - t0, 2), "pillow_draw_s": round(draw, 2),
            "pipe_and_encode_s": round(time.time() - t0 - draw, 2), "bytes": os.path.getsize(out)}

if __name__ == "__main__":
    if sys.argv[1] == "still":
        ts = [float(x) for x in sys.argv[2:]]
        sheet = Image.new("RGB", (len(ts) * W // 2, H // 2))
        for k, gt in enumerate(ts):
            i = min(4, int(gt // SCENE))
            sheet.paste(frame(i, gt - i * SCENE).resize((W // 2, H // 2), Image.LANCZOS), (k * W // 2, 0))
        sheet.save(os.path.join(HERE, "stills.jpg"), quality=90)
    else:
        t0 = time.time()
        with Pool(2) as pool: res = pool.map(render, range(5), chunksize=1)
        json.dump({"total_wall_s": round(time.time() - t0, 2), "scenes": res},
                  open(os.path.join(HERE, "timings.json"), "w"), indent=1)
        print(json.dumps(res))
