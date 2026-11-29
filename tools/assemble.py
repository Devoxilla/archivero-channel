"""Automatic first edit: art + voiceover -> captioned video, subtitles and YouTube chapters.

Usage:
    python tools/assemble.py episodes/EP001-korean-war/script.md            # 16:9 episode
    python tools/assemble.py episodes/EP001-korean-war/shorts/short1.md --vertical

Needs: ffmpeg on PATH, Pillow, and the voiceover from make_voiceover.py (folder vo_<script name>
next to the script, one S01.wav ... per scene).

Art: put images in an "art" folder next to the episode script, named after the scene they belong to:
art/S04.png, art/S04_b.jpg, art/S04_c.png ... Several images per scene share its time, each with a slow
push-in or pan. A scene with no image gets a paper title card, so the video always renders.
A Shorts script can borrow episode art with {art: S12, S05} in a scene header.

Output (folder "out" next to the script): <name>.mp4, <name>.srt (captions to upload to YouTube),
<name>_chapters.txt (paste into the description). Shorts get captions burned in.
"""
import argparse
import math
import json
import re
import subprocess
import tempfile
import wave
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

PAUSE = 0.6  # must match make_voiceover.PAUSE_BETWEEN_SCENES
FPS = 25
PAPER = (243, 236, 220)
INK = (24, 22, 20)
RED = (190, 30, 30)
IMG_EXT = {".png", ".jpg", ".jpeg", ".webp"}
NO_CHAPTER = {"PATTERN INTERRUPT", "INTRO", "MID QUESTION"}
FONT_DIRS = ["/usr/share/fonts/truetype/dejavu", "C:/Windows/Fonts", "/Library/Fonts", "/System/Library/Fonts/Supplemental"]


def parse_script(path: Path):
    """Scenes as dicts: id, title, art (borrowed scene ids), text (what is read aloud)."""
    text = path.read_text(encoding="utf-8").split("## Sources")[0]
    scenes = []
    for m in re.finditer(r"\[(S\d+)\]([^\n]*)\n(.*?)(?=\n\s*\[S\d+\]|\n---|\Z)", text, re.S):
        header = m.group(2)
        art = re.search(r"\{art:\s*([^}]*)\}", header)
        title = re.sub(r"\{[^}]*\}", "", header).strip()
        body = re.sub(r"\s*\[VERIFY[^\]]*\]", "", m.group(3)).strip()
        if body:
            scenes.append({"id": m.group(1), "title": title,
                           "art": [a.strip() for a in art.group(1).split(",")] if art else [],
                           "text": body})
    return scenes


def wav_seconds(path: Path) -> float:
    with wave.open(str(path)) as w:
        return w.getnframes() / w.getframerate()


NAME_CASE = {"macarthur": "MacArthur", "ussr": "USSR", "un": "UN", "us": "US", "dmz": "DMZ", "uss": "USS"}
SMALL_WORDS = {"a", "an", "and", "as", "at", "but", "by", "for", "in", "of", "on", "or", "the", "to", "vs"}


def chapter_case(text: str) -> str:
    """Title Case for chapter names without str.title()'s bugs ("Yamamoto'S", "O'Clock" stays "O'clock")."""
    out = []
    for i, w in enumerate(text.lower().split()):
        core = w.strip("\"'?!,.:;")
        if core in NAME_CASE:
            out.append(w.replace(core, NAME_CASE[core]))
        elif any(ch.isdigit() for ch in w) or "." in w.rstrip("."):
            out.append(w.upper())  # times and abbreviations: 7:55 A.M.
        elif i and w in SMALL_WORDS:
            out.append(w)
        else:
            k = next((j for j, ch in enumerate(w) if ch.isalnum()), 0)
            out.append(w[:k] + w[k:k + 1].upper() + w[k + 1:])
    return " ".join(out)


def chunk_captions(text: str, max_words: int) -> list[str]:
    """Sentences, long ones split at commas or every max_words words."""
    out = []
    for sent in re.split(r"(?<=[.!?])\s+", text):
        words, cur = sent.split(), []
        for w in words:
            cur.append(w)
            if len(cur) >= max_words or (w.endswith(",") and len(cur) >= max_words // 2):
                out.append(" ".join(cur))
                cur = []
        if cur:
            if len(cur) < 4 and out and len(words) > len(cur):  # no orphan tails like "inches wide."
                out[-1] += " " + " ".join(cur)
            else:
                out.append(" ".join(cur))
    return out


def fmt_srt(t: float) -> str:
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def fmt_chapter(t: float) -> str:
    s = int(t)
    return f"{s // 3600}:{s // 60 % 60:02d}:{s % 60:02d}" if s >= 3600 else f"{s // 60}:{s % 60:02d}"


def timeline(scenes, durations, max_words=12):
    """Start time of each scene, captions (start, end, text) and chapter lines."""
    t, starts, caps, chapters = 0.0, [], [], []
    for sc, d in zip(scenes, durations):
        starts.append(t)
        chunks = chunk_captions(sc["text"], max_words)
        total = sum(len(c) for c in chunks) or 1
        c0 = t
        for c in chunks:
            c1 = c0 + d * len(c) / total
            caps.append((c0, c1, c))
            c0 = c1
        title = chapter_case(sc["title"].split("—")[-1].strip() if "—" in sc["title"] else sc["title"])
        if not chapters:
            chapters.append(f"0:00 Intro")
        elif sc["title"].upper() not in NO_CHAPTER:
            chapters.append(f"{fmt_chapter(t)} {title}")
        t += d + PAUSE
    return starts, caps, chapters


def font(size: int, bold=True):
    names = ["DejaVuSerif-Bold.ttf", "georgiab.ttf", "Georgia Bold.ttf"] if bold else ["DejaVuSerif.ttf", "georgia.ttf"]
    for d in FONT_DIRS:
        for n in names:
            p = Path(d) / n
            if p.exists():
                return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()


def title_card(title: str, size: tuple[int, int], path: Path):
    """Paper card with the scene title in ink and a red underline (stand-in until art exists)."""
    w, h = size
    img = Image.new("RGB", size, PAPER)
    noise = Image.effect_noise(size, 18).convert("L").filter(ImageFilter.GaussianBlur(1))
    img = Image.composite(img, Image.new("RGB", size, (228, 219, 198)), noise.point(lambda v: 255 if v > 110 else 200))
    d = ImageDraw.Draw(img)
    label = title.split("—")[-1].strip() if "—" in title else title
    kicker = title.split("—")[0].strip() if "—" in title else ""
    f = font(int(w * 0.055))
    lines, line = [], ""
    for word in label.split():
        test = (line + " " + word).strip()
        if d.textlength(test, font=f) > w * 0.8 and line:
            lines.append(line)
            line = word
        else:
            line = test
    lines.append(line)
    y = h * 0.42 - len(lines) * f.size * 0.6
    if kicker:
        fk = font(int(w * 0.03))
        d.text((w / 2, y - fk.size * 1.6), kicker, font=fk, fill=RED, anchor="mm")
    for ln in lines:
        d.text((w / 2, y), ln, font=f, fill=INK, anchor="mm")
        y += f.size * 1.2
    d.line([(w * 0.35, y), (w * 0.65, y)], fill=RED, width=max(4, w // 240))
    img.save(path)


def scene_images(sc, art_dirs):
    ids = sc["art"] or [sc["id"]]
    found = []
    for sid in (i.rstrip("!") for i in ids):
        for d in art_dirs:
            if d.is_dir():
                found += sorted(p for p in d.iterdir() if p.suffix.lower() in IMG_EXT
                                and re.match(rf"{sid}(?![0-9])", p.stem, re.I))
    return found


def ken_burns(img: Path, seconds: float, size: tuple[int, int], move: int, out: Path):
    """One still -> clip with a slow push-in or pan (cover-fit to the frame)."""
    w, h = size
    frames = max(1, round(seconds * FPS))
    big_w, big_h = int(w * 1.25), int(h * 1.25)
    cover = f"scale={big_w}:{big_h}:force_original_aspect_ratio=increase,crop={big_w}:{big_h}"
    p = f"on/{frames}"
    z, x, y = [
        (f"1+0.12*{p}", "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"),            # push in
        (f"1.12-0.12*{p}", "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"),         # pull out
        ("1.1", f"(iw-iw/zoom)*{p}", "ih/2-(ih/zoom/2)"),                   # pan right
        ("1.1", f"(iw-iw/zoom)*(1-{p})", "ih/2-(ih/zoom/2)"),               # pan left
    ][move % 4]
    vf = f"{cover},zoompan=z='{z}':x='{x}':y='{y}':d={frames}:s={w}x{h}:fps={FPS},format=yuv420p"
    run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", str(img), "-vf", vf,
         "-frames:v", str(frames), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", str(out)])


def run(cmd):
    subprocess.run(cmd, check=True)


def write_srt(caps, path: Path):
    path.write_text("".join(f"{i}\n{fmt_srt(a)} --> {fmt_srt(b)}\n{t}\n\n" for i, (a, b, t) in enumerate(caps, 1)),
                    encoding="utf-8")


def spec_dir(script: Path) -> Path:
    """Episode folder (Shorts live in <episode>/shorts/)."""
    return script.parent.parent if script.parent.name == "shorts" else script.parent


def load_spec(script: Path):
    """animation.yaml next to the episode script (Shorts use their episode's)."""
    for d in (script.parent, script.parent.parent):
        f = d / "animation.yaml"
        if f.exists():
            import yaml
            import extras
            return extras.merge(yaml.safe_load(f.read_text(encoding="utf-8")) or {}, extras.load(d))
    return {}


def scene_spec(sc, spec, art_dir=None, vertical=False):
    ids = sc["art"] or [sc["id"]]
    shots = []
    for sid in ids:
        bare = sid.endswith("!")  # "S10.1!" = that picture without its overlays (labels from another context)
        sid = sid.rstrip("!")
        base, _, idx = sid.partition(".")  # "S10.4" = 4th shot of scene S10 only
        v = spec.get(base)
        if v:
            v = v if isinstance(v, list) else [v]
            if idx.isdigit() and 0 < int(idx) <= len(v):
                v = [v[int(idx) - 1]]
                v = [{k: x for k, x in v[0].items() if k != "at"}]
            shots += [dict(s, items=[]) if bare else dict(s) for s in v]
    for s in shots:  # pictures live in the episode's art/ folder; 9:16 versions for Shorts in art_916/
        m = art_dir.parent / "motion" / (Path(s.get("img", "x")).stem + ".mp4") if art_dir and s.get("motion") else None
        if m and m.exists() and not vertical:  # Remotion animated map (tools/motion.py) replaces the picture
            s.update(_img_path=str(m.with_suffix(".png")), move="push", amount=0.0, jolts=[], nocut=True,
                     items=[it for it in s.get("items", []) if "stamp" in it])
            continue
        if "img" in s:
            s["_img_path"] = str(art_dir / s["img"]) if art_dir else s["img"]
            v = art_dir.parent / "art_916" / s["img"] if art_dir else None
            if v and (v.exists() or v.with_suffix(".mp4").exists()):
                s["_img916"] = str(v)
    if len(ids) > 1:  # borrowed from several scenes: equal split
        for s in shots:
            s.pop("at", None)
    return shots or None


CUT_S = 1.2  # Shorts: longest time on one picture or framing before a cut
LONG_CUT_S = 1.6  # long episodes: a new picture or framing every 1 to 2 s (Fahd, 2026-11-29)
CUT_MOVES = [("push", [0.5, 0.42]), ("pan_left", [0.5, 0.5]), ("pull", [0.45, 0.4]), ("pan_right", [0.5, 0.55]),
             ("push", [0.6, 0.6]), ("pan_up", [0.5, 0.5])]
CUT_RHYTHM = [1.0, 0.8, 1.15, 0.9, 1.1, 0.75, 1.2, 0.95]  # uneven piece lengths read as edited, not metronomic
DETAIL_ZOOM = [1.32, 1.5, 1.38]  # close-up crops of a picture (saliency-picked spot), cycled


def is_spot(it):
    """Overlay tied to a spot in its own picture (pins, arrows, labels placed low in the frame): only shown on the
    picture it was placed on, in its wide framing. Top tags and titles work on any picture."""
    return "pin" in it or "arrow" in it or ("label" in it and not doodle_card(it) and it.get("y", 160) > 300)


def doodle_card(it):
    import doodle
    return doodle.is_card(it)


def _pieces(dur, max_s, seed):
    n = max(1, math.ceil(dur / max_s - 0.15))
    w = [CUT_RHYTHM[(seed + k) % len(CUT_RHYTHM)] for k in range(n)]
    tot = sum(w)
    edges, acc = [0.0], 0.0
    for x in w:
        acc += x
        edges.append(dur * acc / tot)
    return list(zip(edges[:-1], edges[1:]))


def fast_cuts(shots, seconds, max_s=CUT_S, extras=False, vertical=False):
    """Split every shot into 1-2 s pieces so the picture changes constantly, like a premium edit:
    piece 0 = the shot's picture, wide (its overlays pop in here); then cut-aways to the shot's `also:` pictures
    (animation.yaml + extras.yaml) alternate with close-up crops of the pictures (saliency-picked spots) and
    reframes. Overlays keep their timing; pins, arrows and low labels show only on the wide main picture.
    extras: use `also:` pictures. vertical: an `also:` picture is used only when it has an art_916/ version."""
    import doodle
    plan = doodle.scene_shots(shots, seconds)
    out, n_cut = [], 0
    for shot, start, dur in plan:
        alts = []
        if extras and shot.get("_img_path"):
            art = Path(shot["_img_path"]).parent
            for x in shot.get("also", []):
                x = x.get("img") if isinstance(x, dict) else x
                if not x or not ((art / x).exists() or (art / x).with_suffix(".mp4").exists()):
                    continue
                v916 = art.parent / "art_916" / x
                if vertical and not (v916.exists() or v916.with_suffix(".mp4").exists()):
                    continue
                alts.append((x, str(v916) if vertical else None))
        if shot.get("nocut"):  # motion graphics play whole
            out.append(dict(shot, at=start / seconds, _span=dur))
            n_cut += 1
            continue
        pieces = _pieces(dur, max_s, n_cut)
        shot = dict(shot, items=[dict(it, out=min(it.get("out", 1.01), it.get("in", 0) + CARD_MAX_S / max(dur, 0.1)))
                                 if doodle.is_card(it) else it for it in shot.get("items", [])])
        cards = [(it.get("in", 0) * dur, it.get("out", 1.01) * dur) for it in shot.get("items", []) if doodle.is_card(it)]
        merged = []
        for a0, b0 in pieces:  # no cut while a picture card is on screen: the card is the visual change
            if merged and any(c0 < a0 + 0.05 and c1 > a0 for c0, c1 in cards):
                merged[-1] = (merged[-1][0], b0)
            else:
                merged.append((a0, b0))
        pieces = merged
        n_alt = n_det = 0
        for k, (a0, b0) in enumerate(pieces):
            a, b = start + a0, start + b0
            piece = dict(shot, at=a / seconds)
            items = []
            for it in shot.get("items", []):
                t_in, t_out = it.get("in", 0) * dur, it.get("out", 1.01) * dur
                if t_out <= a0 or t_in >= b0:
                    continue
                if t_in >= a0:  # starts in this piece: normal pop-in
                    items.append(dict(it, **{"in": (t_in - a0) / (b0 - a0)}, out=(t_out - a0) / (b0 - a0)))
                else:  # already on screen: stays, no new pop
                    items.append(dict(it, **{"in": -1.0}, out=(t_out - a0) / (b0 - a0)))
            spots = [it for it in items if is_spot(it)]
            if k == 0:
                piece["_span"] = dur
                piece["jolts"] = [j * dur / (b0 - a0) for j in shot.get("jolts", []) if j * dur < b0 - a0]
                piece["items"] = items
                out.append(piece)
                continue
            piece.update(jolts=[], _cont=True, _t0=a0, _punch=True)
            # what this piece shows: spot overlays on screen -> main picture wide; else alternate alt / detail
            use_alt = alts and not spots and (k % 2 == 1 or not extras)
            if use_alt:
                img, v916 = alts[n_alt % len(alts)]
                use = n_alt // len(alts)  # a video alt shown again resumes further into its clip
                n_alt += 1
                piece.update(img=img, _img_path=str(Path(shot["_img_path"]).parent / img), _t0=2.5 * use, flow=None,
                             prompt="", _cont=False, _quiet=False, move=CUT_MOVES[(n_cut + k) % len(CUT_MOVES)][0],
                             focus=[0.5, 0.45], amount=1.2)
                piece.pop("_img916", None)
                if v916:
                    piece["_img916"] = v916
                if (n_alt // max(1, len(alts))) % 2 == 1:  # second pass over the alts: their close-ups
                    piece.update(crop=DETAIL_ZOOM[n_det % 3], focus=doodle.salient_point(piece["_img916"] if
                                 vertical and v916 else piece["_img_path"], n_det), move="push", amount=0.6)
                    n_det += 1
                items = [it for it in items if not is_spot(it)]
            elif spots:  # keep the wide main picture so the pin/arrow stays on its spot
                mv, focus = CUT_MOVES[(n_cut + k) % len(CUT_MOVES)]
                piece.update(move=mv, amount=0.8, _quiet=True)
            else:  # close-up crop of the main picture
                src = shot.get("_img916") if vertical and shot.get("_img916") else shot.get("_img_path")
                piece.update(crop=DETAIL_ZOOM[n_det % 3], focus=doodle.salient_point(src, n_det),
                             move=("push", "pan_left", "pull", "pan_right")[n_det % 4], amount=0.6, _quiet=True)
                n_det += 1
            piece["items"] = items
            out.append(piece)
        n_cut += len(pieces)
    return out


CHAPTER_CARD_S = 1.8
CARD_MAX_S = 2.0  # a picture card leaves the screen after 2 s so the cuts go on


def with_chapter_card(shots, seconds, clip: Path):
    """Open a chapter scene on its Remotion chapter card (motion/chapter_<scene>.mp4): the card plays first, the
    scene's cuts follow, squeezed into the remaining time (overlays keep their place relative to their picture)."""
    if not clip.exists() or seconds < CHAPTER_CARD_S + 2 or not shots:
        return shots
    k = CHAPTER_CARD_S / seconds
    out = [{"img": clip.with_suffix(".png").name, "_img_path": str(clip.with_suffix(".png")), "at": 0.0, "move": "push",
            "amount": 0.0, "items": [], "jolts": [], "nocut": True, "_quiet": True, "_span": CHAPTER_CARD_S}]
    for s in shots:
        out.append(dict(s, at=k + (s.get("at") or 0.0) * (1 - k)))
    return out


def short_title(script: Path):
    m = re.search(r"^Title:\s*(.+)$", script.read_text(encoding="utf-8"), re.M)
    return re.sub(r"\s*#\w+", "", m.group(1)).strip() if m else ""


def title_lines(title, size=84, width=980):
    import doodle
    lines, cur = [], ""
    for wd in title.split():
        if doodle.font(size).getlength((cur + " " + wd).strip()) > width and cur:
            lines.append(cur)
            cur = wd
        else:
            cur = (cur + " " + wd).strip()
    return lines + [cur] if cur else lines


def vertical_title(img, title, frame):
    """Short title over a full-screen picture: white with a heavy outline on a soft dark band at the top."""
    import doodle
    from PIL import ImageDraw
    size = 76
    lines = title_lines(title, size)
    while len(lines) > 3 and size > 52:
        size -= 6
        lines = title_lines(title, size)
    band = Image.new("L", (1, 520))
    band.putdata([int(150 * max(0, 1 - y / 520) ** 1.6) for y in range(520)])
    shade = Image.new("RGB", (1080, 520), (0, 0, 0))
    img.paste(shade, (0, 0), band.resize((1080, 520)))
    d = ImageDraw.Draw(img)
    for i, ln in enumerate(lines[:3]):
        d.text((540, 200 + i * size * 1.18 - (len(lines[:3]) - 1) * size * 0.3), ln, font=doodle.font(size),
               fill=(255, 255, 255), anchor="mm", stroke_width=max(4, size // 12), stroke_fill=(20, 20, 20))


CTA_S = 3.2  # seconds of end card at the end of a Short
BRAND = Path(__file__).resolve().parent.parent / "brand"
LOGO = BRAND / "logo_round.png"  # round channel logo (Shorts end card)
END_S = 12.0  # long episodes: silent end screen (channel banner) for YouTube's end-screen elements


def end_screen(final, tmp, motion_dir=None):
    """Append the end screen to a long episode, so YouTube's end-screen elements (subscribe + next video) sit on the
    brand instead of covering the last narration. Remotion EndScreen montage (motion/endscreen.mp4, with a music
    tail) when tools/motion.py made it, else END_S seconds of the channel banner (slow push-in)."""
    clip = Path(motion_dir) / "endscreen.mp4" if motion_dir else None
    slate = tmp / "endscreen.mp4"
    if clip and clip.exists():
        import numpy as np
        import polish
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                    str(clip)], capture_output=True, text=True).stdout.strip() or END_S)
        mus = polish.music_bed([0.0], dur, seed=11)[: int(dur * polish.SR)]
        n = len(mus)
        env = np.minimum(1.0, np.arange(n) / (0.6 * polish.SR)) * np.minimum(1.0, (n - np.arange(n)) / (3.0 * polish.SR))
        rng = np.random.default_rng(5)
        mus = mus * env[:, None] * 0.55
        hit = polish.sfx("boom", rng)[: n]
        mus[: len(hit)] += hit[:, None] * 0.25
        polish.write_wav(tmp / "end.wav", mus)
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(clip), "-i", str(tmp / "end.wav"), "-map", "0:v", "-map", "1:a",
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(FPS),
             "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-shortest", str(slate)])
    else:
        banner = BRAND / "banner_1920.jpg"
        if not banner.exists():
            return final
        n = round(END_S * FPS)
        vf = (f"scale=2112:1188,zoompan=z='min(1.0+on/{n}*0.05,1.05)':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':"
              f"d={n}:s=1920x1080:fps={FPS},fade=t=in:st=0:d=0.8,format=yuv420p")
        run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", str(banner), "-f", "lavfi", "-i",
             "anullsrc=r=44100:cl=stereo", "-vf", vf, "-t", f"{END_S}", "-map", "0:v", "-map", "1:a",
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "aac", "-b:a", "192k", "-ar", "44100",
             str(slate)])
    body = tmp / "body.mp4"
    final.replace(body)
    (tmp / "end_list.txt").write_text(f"file '{body}'\nfile '{slate}'\n")
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(tmp / "end_list.txt"),
         "-c", "copy", "-movflags", "+faststart", str(final)])
    return final


FONTS = BRAND / "fonts"


def chapter_marks(chapters):
    """['1:14 A Line on a Map', ...] -> [(74.0, 'A Line on a Map'), ...]"""
    out = []
    for c in chapters:
        stamp, name = c.split(" ", 1)
        secs = 0
        for part in stamp.split(":"):
            secs = secs * 60 + int(part)
        out.append((float(secs), name))
    return out


def finish_filter(ass, total, vertical, marks=()):
    """Final look (premium edit): karaoke captions, light film grain and vignette, and a thin yellow progress bar
    (static paper grain keeps the file small; bottom of a long episode, with a white tick at each chapter; top of a Short)."""
    W, H = (1080, 1920) if vertical else (1920, 1080)
    bh = 10 if vertical else 8
    by = 0 if vertical else H - bh
    chain = [f"[0:v]ass={ass}:fontsdir={FONTS},noise=alls=2,vignette=angle=PI/7",
             f"drawbox=x=0:y={by}:w={W}:h={bh}:color=black@0.55:t=fill"]
    for t in marks:
        if 0 < t < total:
            chain.append(f"drawbox=x={int(W * t / total)}:y={by}:w=3:h={bh}:color=white@0.8:t=fill")
    vf = ",".join(chain) + "[base];"
    vf += f"color=c=0xFFD21F:s={W}x{bh}:r={FPS}[bar];"
    vf += f"[base][bar]overlay=x='-W+W*t/{total:.3f}':y={by}:shortest=1:eval=frame[vout]"
    return vf


def hook_lines(script: Path):
    """Short hook title: 'Hook: LINE ONE | LINE TWO' in the Short's .md, else the start of its title."""
    txt = script.read_text(encoding="utf-8")
    m = re.search(r"^Hook:\s*(.+)$", txt, re.M)
    if m:
        return [x.strip().upper() for x in m.group(1).split("|")][:2]
    words = short_title(script).upper().split()
    return [" ".join(words[:3]), " ".join(words[3:6])] if len(words) > 3 else [" ".join(words)]


def end_question(script: Path):
    m = re.search(r"^End:\s*(.+)$", script.read_text(encoding="utf-8"), re.M)
    return [x.strip().upper() for x in (m.group(1) if m else "WANT THE | WHOLE STORY?").split("|")][:2]


HOOK_TITLE_S = 2.8  # Shorts: the hook title sits at the top for the first seconds


def draw_two_lines(d, lines, y, size, room=960):
    """White first line, yellow second line, Anton with a heavy outline (Shorts hook / end question)."""
    import doodle
    for i, ln in enumerate(lines):
        sz = int(min(size, size * room / max(1.0, doodle.font(size).getlength(ln))))
        d.text((540 + 5, y + i * size * 1.02 + 7), ln, font=doodle.font(sz), fill=(0, 0, 0), anchor="mm",
               stroke_width=max(4, sz // 14), stroke_fill=(0, 0, 0))
        d.text((540, y + i * size * 1.02), ln, font=doodle.font(sz), fill=(255, 255, 255) if i == 0 else doodle.YELLOW,
               anchor="mm", stroke_width=max(4, sz // 14), stroke_fill=(10, 10, 10))


def hook_title(img, lines, life):
    from PIL import ImageDraw
    import doodle
    k = min(1.0, life / 0.25)
    s = 1 + 0.2 * __import__("math").sin(k * 3.14159) if k < 1 else 1
    draw_two_lines(ImageDraw.Draw(img), lines, 250, int(150 * s))


def end_card(img, life, lines=("WANT THE", "WHOLE STORY?")):
    """Short end card (premium style): the last picture darkens, a two-line question, a yellow FULL VIDEO tag,
    a bouncing yellow triangle and TAP THE LINK BELOW."""
    import math
    import doodle
    from PIL import ImageDraw
    k = min(1.0, life / 0.25)
    s = 1 + 0.15 * math.sin(k * math.pi) if k < 1 else 1
    img.paste(Image.blend(img, Image.new("RGB", img.size, (0, 0, 0)), 0.55 * k))
    d = ImageDraw.Draw(img)
    draw_two_lines(d, list(lines), 560, int(130 * s))
    f = doodle.font(int(96 * s))
    tw = f.getlength("FULL VIDEO")
    y = 900
    d.rounded_rectangle([540 - tw / 2 - 40 + 8, y - 70 + 8, 540 + tw / 2 + 40 + 8, y + 70 + 8], 18, fill=(0, 0, 0))
    d.rounded_rectangle([540 - tw / 2 - 40, y - 70, 540 + tw / 2 + 40, y + 70], 18, fill=doodle.YELLOW)
    d.text((540, y + 3), "FULL VIDEO", font=f, fill=(15, 15, 15), anchor="mm")
    bob = 18 * math.sin(life * 8)
    ty = 1035 + bob
    d.polygon([(540 - 62, ty), (540 + 62, ty), (540, ty + 78)], fill=doodle.YELLOW, outline=(0, 0, 0), width=5)
    d.text((540, 1185), "TAP THE LINK BELOW", font=doodle.sub_font(52), fill=(255, 255, 255), anchor="mm",
           stroke_width=4, stroke_fill=(0, 0, 0))


def old_end_card(img, life):
    """Short end card: 'FULL EPISODE' box and an arrow bouncing down at the related-video link (bottom left)."""
    import math
    import doodle
    from PIL import ImageDraw
    k = min(1.0, life / 0.25)
    s = 1 + 0.2 * math.sin(k * math.pi) if k < 1 else 1
    shade = Image.new("RGB", img.size, (0, 0, 0))
    img.paste(Image.blend(img, shade, 0.35 * k))
    d = ImageDraw.Draw(img)
    w, h = int(860 * s), int(330 * s)
    x0, y0 = 540 - w // 2, 870 - h // 2
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], 34, fill=(20, 20, 20), outline=(255, 210, 0), width=10)
    d.text((540, y0 + h * 0.36), "FULL EPISODE", font=doodle.font(int(110 * s)), fill=(255, 210, 0), anchor="mm",
           stroke_width=5, stroke_fill=(20, 20, 20))
    d.text((540, y0 + h * 0.74), "TAP THE LINK BELOW", font=doodle.font(int(62 * s)), fill=(255, 255, 255),
           anchor="mm")
    if LOGO.exists():  # channel logo above the box
        logo = Image.open(LOGO).convert("RGBA")
        r = int(250 * s)
        logo = logo.resize((r, r), Image.LANCZOS)
        img.paste(logo, (540 - r // 2, y0 - r - 30), logo)
    bob = 26 * math.sin(life * 9)
    ax, ay = 150, 1250 + bob
    d.rectangle([ax - 26, ay - 170, ax + 26, ay], fill=(255, 210, 0), outline=(20, 20, 20), width=6)
    d.polygon([(ax - 80, ay - 10), (ax + 80, ay - 10), (ax, ay + 110)], fill=(255, 210, 0), outline=(20, 20, 20),
              width=6)


def render_anim(job):
    """Worker: one scene's animation -> mp4 segment (silent). job = dict, see build()."""
    import doodle
    import numpy as np
    import polish
    shots, seconds, wav, out, vertical, title = (job[k] for k in ("shots", "seconds", "wav", "out", "vertical", "title"))
    t_in, t_out = job.get("trans_in"), job.get("trans_out")
    frames = max(1, round(seconds * FPS))
    with wave.open(wav) as w:
        samples = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
        rate = w.getframerate()
    talk = doodle.loudness(samples, rate, frames)
    plan = doodle.scene_shots(shots, seconds)
    size = (1080, 1920) if vertical else (1920, 1080)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{size[0]}x{size[1]}", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
                           "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    frame0 = job["frame0"]
    for f in range(frames):
        t = f / FPS
        shot, start, dur = next((x for x in reversed(plan) if t >= x[1]), plan[0])
        if job.get("cta") and t >= seconds - CTA_S:
            shot = dict(shot, items=[])  # end card: no leftover overlays peeking out behind the box
        hooking = job.get("hook") and frame0 + f < HOOK_TITLE_S * FPS
        if hooking:  # the hook title owns the top of the frame
            shot = dict(shot, items=[it for it in shot.get("items", []) if "stamp" in it or "flash" in it])
        native = vertical and shot.get("_img916")
        if native:  # full-screen 9:16 picture, title drawn over it
            img = doodle.render_vertical_frame(shot, t - start, dur, frame0 + f)
            img = polish.frame_transition(img, f, frames, t_in, t_out)
            if title:
                vertical_title(img, title, frame0 + f)
            if hooking:
                hook_title(img, job["hook"], (frame0 + f) / FPS)
        else:
            img = doodle.render_shot_frame(shot, t - start, dur, frame0 + f, talk[f])
            img = polish.frame_transition(img, f, frames, t_in, t_out)  # picture only; a Short's title stays still
        if vertical and not native:
            canvas = Image.new("RGB", size, doodle.C["paper"])
            canvas.paste(img.resize((1080, 810), Image.BILINEAR, box=(240, 0, 1680, 1080)), (0, 470))
            if title:
                tp = doodle.Pen(canvas, frame0 + f)
                words, lines, cur = title.split(), [], ""
                for wd in words:
                    if doodle.font(84).getlength((cur + " " + wd).strip()) > 980 and cur:
                        lines.append(cur)
                        cur = wd
                    else:
                        cur = (cur + " " + wd).strip()
                lines.append(cur)
                for i, ln in enumerate(lines[:3]):
                    tp.text(540, 230 + i * 100 - (len(lines) - 1) * 50, ln, 84, "ink")
            img = canvas
            if hooking:
                hook_title(img, job["hook"], (frame0 + f) / FPS)
        if job.get("cta") and t >= seconds - CTA_S:
            end_card(img, t - (seconds - CTA_S), job.get("end") or ("WANT THE", "WHOLE STORY?"))
        ff.stdin.write(img.tobytes())
    ff.stdin.close()
    if ff.wait():
        raise RuntimeError(f"ffmpeg failed for {out}")
    return out


def build(script: Path, vertical: bool = False, plain: bool = False):
    """plain=True: the old edit (hard cuts, voice only, no burned captions on the 16:9 video)."""
    import polish
    script = script.resolve()
    scenes = parse_script(script)
    vo = script.parent / f"vo_{script.stem}"
    durations = [wav_seconds(vo / f"{sc['id']}.wav") for sc in scenes]
    size = (1080, 1920) if vertical else (1920, 1080)
    out = script.parent / "out"
    out.mkdir(exist_ok=True)
    name = script.parent.name if script.stem == "script" else script.stem
    art_dirs = [script.parent / "art", script.parent.parent / "art"]
    starts, caps, chapters = timeline(scenes, durations, 6 if vertical else 12)

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        clips, move, report = [], 0, []
        spec = load_spec(script)
        jobs, frame0 = {}, 0
        kinds = [None] * len(scenes) if plain else polish.transition_plan(len(scenes))
        if vertical and not plain:
            kinds[0] = "zoom"  # Shorts open on a punch-in, not a fade from black
        plans = []
        # Shorts: the end card gets its own silent tail after the last line, so it never covers captions
        tail = CTA_S if vertical and not plain else 0.0
        spans = [d + PAUSE + (tail if i == len(scenes) - 1 else 0.0) for i, d in enumerate(durations)]
        for i, (sc, d) in enumerate(zip(scenes, durations)):
            shots = scene_spec(sc, spec, spec_dir(script) / "art", vertical)
            if vertical and not plain and i == 0 and shots:  # hook: the first picture lands with a shake
                shots[0] = dict(shots[0], jolts=[0.0] + list(shots[0].get("jolts", [])))
            if vertical and not plain and shots:  # fast cuts: a new picture or framing every ~1.3 s
                shots = fast_cuts(shots, spans[i], CUT_S, extras=True, vertical=True)
            elif not plain and shots:  # long episode: a new picture or framing every 1 to 2 s
                shots = fast_cuts(shots, spans[i], LONG_CUT_S, extras=True)
                shots = with_chapter_card(shots, spans[i], spec_dir(script) / "motion" / f"chapter_{sc['id']}.mp4")
            plans.append(__import__("doodle").scene_shots(shots, spans[i]) if shots else [])
            if shots:
                jobs[sc["id"]] = {"shots": shots, "seconds": spans[i], "wav": str(vo / f"{sc['id']}.wav"),
                                  "out": str(tmp / f"{sc['id']}_anim.mp4"), "vertical": vertical,
                                  "title": short_title(script) if vertical and plain else "", "frame0": frame0,
                                  "cta": vertical and not plain and i == len(scenes) - 1,
                                  "hook": hook_lines(script) if vertical and not plain and i == 0 else None,
                                  "end": end_question(script) if vertical and not plain else None,
                                  "trans_in": kinds[i],
                                  "trans_out": None if plain else (kinds[i + 1] if i + 1 < len(scenes) else (None if vertical else "dip"))}
            frame0 += round(spans[i] * FPS)
        if jobs:
            from concurrent.futures import ProcessPoolExecutor
            with ProcessPoolExecutor() as ex:
                list(ex.map(render_anim, sorted(jobs.values(), key=lambda j: -j["seconds"])))
        for i, (sc, d) in enumerate(zip(scenes, durations)):
            if sc["id"] in jobs:
                clips.append(Path(jobs[sc["id"]]["out"]))
                report.append({"scene": sc["id"], "seconds": round(spans[i], 1), "images": ["animated"]})
                continue
            imgs = scene_images(sc, art_dirs)
            if not imgs:
                card = tmp / f"{sc['id']}_card.png"
                title_card(sc["title"], size, card)
                imgs = [card]
            span = spans[i]
            each = span / len(imgs)
            for k, img in enumerate(imgs):
                clip = tmp / f"{sc['id']}_{k}.mp4"
                ken_burns(img, each, size, move, clip)
                move += 1
                clips.append(clip)
            report.append({"scene": sc["id"], "seconds": round(span, 1), "images": [p.name for p in imgs]})
        (tmp / "list.txt").write_text("".join(f"file '{c}'\n" for c in clips))
        video = tmp / "video.mp4"
        run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(tmp / "list.txt"),
             "-c", "copy", str(video)])
        srt = out / f"{name}.srt"
        write_srt(caps, srt)
        total = sum(spans)
        final = out / f"{name}.mp4"
        if plain:
            vf = []
            if vertical:  # burned-in captions for Shorts
                style = ("FontName=Comic Neue,Fontsize=14,Bold=1,PrimaryColour=&H00FFFFFF,OutlineColour=&H00141618,"
                         "BorderStyle=1,Outline=2.5,Shadow=0,Alignment=2,MarginV=45")
                vf = ["-vf", f"subtitles={srt}:force_style='{style}'"]
            run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(video), "-i", str(vo / "vo_full.wav"), *vf,
                 "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                 "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(final)])
        else:
            # sound design + music under the narration, word-by-word captions burned in
            events = polish.sound_events(plans, starts, spans, kinds)
            if vertical:  # hook impact on the first frame, a pop when the end card lands
                events += [{"t": 0.0, "kind": "boom"}, {"t": 0.02, "kind": "hit"},
                           {"t": max(0.0, total - CTA_S), "kind": "pop"}]
            bg = polish.background_track(vo / "vo_full.wav", events, starts, total, tmp / "bg.wav")
            words = []
            for sc, d, t0 in zip(scenes, durations, starts):
                timed = polish.load_word_timings(vo, sc["id"])
                words += [(w, t0 + a, t0 + b) for w, a, b in polish.scene_words(sc["text"], d, timed)]
            busy = [] if vertical else polish.busy_bands(plans, starts, [d + PAUSE for d in durations])
            chap = chapter_marks(chapters)
            ass = polish.write_ass(words, tmp / "captions.ass", vertical, busy, chap, total)
            mix = ("[1:a]aresample=44100,pan=stereo|c0=c0|c1=c0[v];"
                   "[v][2:a]amix=inputs=2:normalize=0:duration=longest,loudnorm=I=-14:TP=-1.5:LRA=11[a]")
            vf = finish_filter(ass, total, vertical, [] if vertical else [t for t, _ in chap])
            run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(video), "-i", str(vo / "vo_full.wav"), "-i", str(bg),
                 "-filter_complex", mix + ";" + vf, "-map", "[vout]", "-map", "[a]",
                 "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "aac", "-b:a", "192k",
                 "-ar", "44100", "-shortest", "-movflags", "+faststart", str(final)])
            if not vertical:
                end_screen(final, tmp, spec_dir(script) / "motion")
    (out / f"{name}_chapters.txt").write_text("\n".join(chapters) + "\n", encoding="utf-8")
    (out / f"{name}_report.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    missing = [r["scene"] for r in report if r["images"][0].endswith("_card.png")]
    print(f"{final}: {sum(spans):.0f} s, {len(scenes)} scenes, "
          f"title cards for {missing or 'none'}")
    return final


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("script")
    ap.add_argument("--vertical", action="store_true", help="9:16 Short with burned-in captions")
    ap.add_argument("--plain", action="store_true", help="old edit: no transitions, sound design, music or karaoke captions")
    a = ap.parse_args()
    build(Path(a.script), a.vertical, a.plain)
