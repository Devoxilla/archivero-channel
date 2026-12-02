"""Remotion motion graphics for an episode (motion/ project): animated maps, chapter cards, the end screen.

Run after make_voiceover.py (shot lengths come from the narration) and before assemble.py:

    python tools/motion.py episodes/EP003-kargil/script.md      # -> episodes/EP003-kargil/motion/*.mp4

- A shot with `motion: {beats, cam, bg}` in animation.yaml becomes an animated MapScene clip of exactly that shot's
  length (beat/cam `t` = fraction of the shot; a line's `dur` is in seconds). assemble.py plays motion/<img stem>.mp4.
- Every chapter scene gets a 1.8 s ChapterCard (motion/chapter_<scene>.mp4) over its first picture.
- Long episodes end on a 15 s EndScreen montage (motion/endscreen.mp4).
Needs Node 18+ and `npm ci` in motion/. Set REMOTION_BROWSER to use an installed Chrome.
"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import assemble  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
CARD_S = 1.8
END_S = 15.0


def chapter_scenes(scenes):
    """Scenes that open a YouTube chapter (not the cold open, intro or mid-video question), numbered from 1."""
    out = []
    for i, sc in enumerate(scenes):
        if i == 0 or sc["title"].upper() in assemble.NO_CHAPTER:
            continue
        title = assemble.chapter_case(sc["title"].split("—")[-1].strip() if "—" in sc["title"] else sc["title"])
        if title.lower() in ("outro",):
            continue
        out.append((sc, len(out) + 1, title))
    return out


def plan(script: Path):
    import doodle
    script = script.resolve()
    if script.parent.name == "shorts":  # Shorts use the episode's pictures; their end card is drawn in assemble
        return {"public": {}, "jobs": []}
    ep = assemble.spec_dir(script)
    scenes = assemble.parse_script(script)
    vo = script.parent / f"vo_{script.stem}"
    spans = [assemble.wav_seconds(vo / f"{sc['id']}.wav") + assemble.PAUSE for sc in scenes]
    spec = assemble.load_spec(script)
    art, mdir = ep / "art", ep / "motion"
    public = {"fonts/Anton-Regular.ttf": ROOT / "brand/fonts/Anton-Regular.ttf",
              "fonts/Montserrat-ExtraBold.ttf": ROOT / "brand/fonts/Montserrat-ExtraBold.ttf"}
    jobs = []

    def pic(name):
        if name and (art / name).exists():
            public[f"art/{name}"] = art / name
            return f"art/{name}"
        return ""

    for sc, span in zip(scenes, spans):
        shots = assemble.scene_spec(sc, spec, art)
        if not shots:
            continue
        for shot, start, dur in doodle.scene_shots(shots, span):
            m = shot.get("motion")
            if not m:
                continue
            beats = [dict(b, t=round(b.get("t", 0) * dur, 3), **({"out": round(b["out"] * dur, 3)} if "out" in b else {}))
                     for b in m.get("beats", [])]
            cam = [dict(c, t=round(c.get("t", 0) * dur, 3)) for c in m.get("cam", [])]
            jobs.append({"comp": "MapScene", "out": str(mdir / f"{Path(shot['img']).stem}.mp4"),
                         "props": {"seconds": round(dur + 0.1, 2), "beats": beats, "cam": cam, "bg": pic(m.get("bg")),
                                   **({"map": m["map"]} if m.get("map") else {})}})
    if True:
        for sc, num, title in chapter_scenes(scenes):
            shots = assemble.scene_spec(sc, spec, art) or [{}]
            jobs.append({"comp": "ChapterCard", "out": str(mdir / f"chapter_{sc['id']}.mp4"),
                         "props": {"seconds": CARD_S, "num": num, "title": title, "bg": pic(shots[0].get("img"))}})
        bgs = []
        for sc in scenes[2:]:
            for s in (spec.get(sc["id"]) or [])[:1]:
                if pic(s.get("img")):
                    bgs.append(f"art/{s['img']}")
        jobs.append({"comp": "EndScreen", "out": str(mdir / "endscreen.mp4"),
                     "props": {"seconds": END_S, "bgs": bgs[::2][:8], "line": "Every war starts at the brink."}})
    return {"public": {k: str(v) for k, v in public.items()}, "jobs": jobs}


def main(script: Path):
    spec = plan(script)
    if not spec["jobs"]:
        print("no motion graphics")
        return
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump(spec, f)
    subprocess.run(["node", str(ROOT / "motion/render.mjs"), f.name], check=True, env=dict(os.environ))
    print(f"{len(spec['jobs'])} motion clips")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
