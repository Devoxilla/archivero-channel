"""Fast-cut extras: episodes/<EP>/extras.yaml adds cut-away pictures to animation.yaml shots (as `also:`) when the
build loads the spec. Run it to list the new pictures to make (16:9 for art/, 9:16 for art_916/ when a Short uses
the shot):

    python tools/extras.py episodes/EP003-kargil     # writes extras_prompts.json
"""
import json
import re
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).parent))
from shotlist import expand  # noqa: E402

V916 = ("Vertical 9:16 portrait composition for a phone screen, main subject in the middle third, calm sky or plain "
        "area at the top: ")


def short_images(ep: Path, spec):
    """Pictures used by the Shorts ({art: S01.2, ...} = scene S01, shot 2)."""
    used = set()
    for md in sorted((ep / "shorts").glob("*.md")):
        for ref in re.findall(r"\{art:\s*([^}]*)\}", md.read_text(encoding="utf-8")):
            for r in ref.split(","):
                sc, _, n = r.strip().partition(".")
                shots = spec.get(sc) or []
                if n.isdigit() and 0 < int(n) <= len(shots):
                    used.add(shots[int(n) - 1]["img"])
    return used


def merge(spec, extras, ep: Path = None, todo=None):
    """Add extras.yaml pictures to the shots' `also:` lists (in place). todo (list) collects the new pictures to make."""
    chars = spec.get("characters", {})
    in_shorts = short_images(ep, spec) if ep and todo is not None else set()
    seen = set()
    for key, shots in spec.items():
        if not re.match(r"S\d+$", str(key)) or not isinstance(shots, list):
            continue
        for sh in shots:
            img = sh.get("img")
            adds = (extras or {}).get(img) or []
            have = [a["img"] if isinstance(a, dict) else a for a in sh.get("also", [])]
            stem, n, new = Path(str(img)).stem, 2, []
            for i, a in enumerate(adds):
                if a.startswith("="):
                    name, prompt = a[1:], ""
                else:
                    while f"{stem}{n}.jpg" in have:
                        n += 1
                    name, prompt = f"{stem}{n}.jpg", a
                    n += 1
                if name in have or name == img:
                    continue
                have.append(name)
                new.append({"img": name, "prompt": prompt} if prompt else {"img": name})
                if todo is not None and prompt and name not in seen:
                    seen.add(name)
                    todo.append({"name": name, "aspect": "16:9", "prompt": expand(prompt, chars)})
                    if img in in_shorts and i == 0:
                        todo.append({"name": name, "aspect": "9:16",
                                     "prompt": V916 + expand(prompt, chars, "tall vertical framing, 9:16")})
            if new:
                sh["also"] = list(sh.get("also") or []) + new
    return spec


def load(ep: Path):
    f = ep / "extras.yaml"
    return yaml.safe_load(f.read_text(encoding="utf-8")) if f.exists() else {}


def main(ep: Path):
    spec = yaml.safe_load((ep / "animation.yaml").read_text(encoding="utf-8"))
    todo = []
    merge(spec, load(ep), ep, todo)
    (ep / "extras_prompts.json").write_text(json.dumps(todo, indent=1), encoding="utf-8")
    print(f"{sum(t['aspect'] == '16:9' for t in todo)} new 16:9, {sum(t['aspect'] == '9:16' for t in todo)} new 9:16")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
