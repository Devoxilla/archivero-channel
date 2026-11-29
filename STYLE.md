# Brinkman — style guide and prompt templates

Niche: history, wars, military units, spies, empires and geopolitics, told as dark, funny, fact-dense
explainers and first-person stories. Long episodes of 25–45 minutes, plus 3 Shorts per episode.

Look: bold black-outline cartoon illustration, bright flat colours, simple cel shading, slightly grotesque,
deadpan characters, busy battlefields behind a big foreground figure. The channel is original: its own host,
its own recurring soldier, its own colours. No copied characters, logos, frames or thumbnails from other channels.

---

## 1. House style (paste at the end of EVERY image prompt)

> bold thick black outlines, flat bright colours with simple cel shading, cartoon illustration in the style of a
> modern adult animated history explainer, expressive slightly exaggerated faces, clean background with clear
> depth, high detail, no text, no watermark, 16:9

For Shorts or a vertical scene, replace `16:9` with `9:16`.

Free tools that do this style well:
- **Microsoft Designer / Bing Image Creator** (free daily boosts, choose 16:9 / "landscape")
- **Gemini app** (free; best for keeping the same character: upload the reference picture and write "same
  character, same outfit, new pose: ...")
- **Leonardo.ai free tier** or **Ideogram free tier** as backups

Make each picture once, keep the best, name it after its shot (`S03_a.png`) and drop it in the episode's `art/`.

---

## 2. Recurring characters (make each once, then always give the tool the reference picture)

**Brinkman (host and channel mascot, see branding/FINAL; appears in the intro, the mid-roll question and the outro)**
> a short round-bodied archivist with a pale round face, tiny round wire glasses, a few grey hairs combed over, an
> oversized brown wool cardigan with yellow buttons, holding an old brass oil lamp with a red flame, standing in a
> cramped archive full of shelves of files and maps, warm lamp light, smug half-smile

**The Grunt (our recurring soldier, the "you" of every POV episode)**
> a skinny young soldier with a very pale, round, deadpan face, dark tired circles under small dot eyes, a thin
> flat mouth, slightly oversized helmet, uniform of [ERA / ARMY], holding [WEAPON], in [PLACE]

Swap the uniform for each era: Roman legionary, medieval levy, Napoleonic line infantry, WW1 poilu, WW2 GI,
Soviet conscript, Vietnam grunt. Same face every time: that face is the channel's mascot.

**Crowd soldiers**
> rows of identical small cartoon soldiers with pale round deadpan faces in [UNIFORM], marching in formation

**Historical leaders (dead figures only for caricature)**
> caricature portrait of [NAME, ERA], recognisable but cartoonish, stern exaggerated expression, in [UNIFORM /
> CLOTHING], [PROP: pistol, map, sword, throne], dramatic background of [SCENE]

Living politicians: many free generators refuse them, and caricatures of living people carry more risk.
Use a silhouette, a back view, an empty podium with a flag, or a generic "president" character with the
country's flag instead.

---

## 3. Shot types (one picture per shot; most scenes use 3–6 shots)

| Shot | Prompt pattern | Typical move |
| --- | --- | --- |
| Establishing | wide view of [PLACE, YEAR], [WEATHER], small figures for scale | slow push-in or pan |
| Character close-up | the Grunt / leader close-up, [EMOTION], [ACTION] | push-in, shake on impacts |
| Battle | chaotic battle between [ARMY A] and [ARMY B], explosions, smoke, foreground soldier running | shake + pan |
| Daily life | [SOLDIERS] doing [TASK: eating, digging, gambling, marching] | slow pan |
| Object / weapon | close-up of [OBJECT] on [SURFACE], dramatic light | push-in |
| Map | stylised cartoon map of [REGION] in [YEAR], bright flat colours, no labels | the build adds pins, arrows, labels |
| Comparison | split image, left [A], right [B] | static + labels |
| Host | Brinkman at his desk / pointing at a map / holding a file | push-in |

Maps and labels are drawn by the build (pins, arrows, names, dates), so map pictures should have NO text.

---

## 4. Thumbnails (1280x720, made in Canva Free or with `tools/thumbnail.py`)

- One big foreground character (leader caricature or the Grunt) on one side, a busy colourful scene on the other.
- 1–3 words in huge block capitals, white or black with a heavy outline, one word in red if it helps.
- Formats that work in this niche: `TOPIC + YEARS` ("ROME 753 BC – 476 AD"), a shocking claim
  ("THEY NEVER SURRENDERED"), or colour-coded labels ("BLUE / GREEN / RED").
- Prompt: the house style + "YouTube thumbnail composition, big character on the [left/right] third, empty space
  on the other side for a title".

---

## 5. Episode formats (templates in `templates/formats/`)

| Format | Title pattern | Length |
| --- | --- | --- |
| Entire history | The Entire History of [X] Summarized | 30–45 min |
| POV | POV: You're a [soldier] in [war] | 25–40 min |
| Inside an organisation | How [KGB / Foreign Legion / Ottoman Janissaries] Worked From the Inside | 25–35 min |
| Every X explained | Every [Military Rank / Beret / Elite Unit] Explained | 20–35 min |
| One-man story | The [Soldier] Who [did the impossible] | 20–30 min |
| Conflict summarized | The Entire [Conflict] Summarized | 25–40 min |

Rules for every script: a cold-open hook in the first 20 seconds, a chapter every 3–5 minutes, one dark-funny line
per minute, a question for the comments around 40%, real sources at the end, no invented quotes.

## Shorts rules (default since 2026-11-20)
- First line = an aggressive hook in under 2 seconds: short punchy fragments, the shocking number or betrayal first ("Two men. Thirty minutes. One pencil line."). No dates or set-up before the hook.
- Since 2026-11-29 (premium edit): a 2-line hook title (`Hook:`) sits at the top for the first 2.8 s, then yellow topic tags (the shots' labels) at the top; captions mid-screen. The build opens on a punch-in with a shake and an impact sound.
- Last line sends viewers to the full episode: "... is in the episode linked below. Watch it now." The build adds an end card (darkened last picture, `End:` question, FULL VIDEO tag, triangle, TAP THE LINK BELOW) in its own 3 s silent tail AFTER the last spoken line (it never covers captions).
- Each Short file has `Related video:` (set in YouTube Studio when uploading) and a pinned comment with the episode link.
- Full-screen 9:16 pictures in `art_916/` (prompts in `shorts_916.md`).
- Fast cuts: list 3-6 pictures per Short scene (`{art: S12.5, S12.4, S19.3}`), about one per 2-3 s of narration. The build cuts to a new picture or a new framing every 1-1.5 s (CUT_S 1.2). `S10.1!` borrows a picture without its overlays.

## Branding (Brinkman)
- Channel name Brinkman, handle @brinkman, tagline "Every war starts at the brink." Files: branding/FINAL/ in the project folder; build copies in brand/ (logo_round.png, banner_1920.jpg).
- Narration never names an old host; the intro is "Good evening, this is Brinkman..." and the outro "Next time on Brinkman...".
- Long episodes end on a 15 s Remotion end screen (motion/src/EndScreen.tsx): a montage of the episode's pictures, BRINKMAN + tagline, two video slots and a subscribe circle laid out for YouTube's end-screen elements, with a music tail. Place the YouTube elements on the yellow frames.
- Shorts end card shows the round Brinkman logo above FULL EPISODE / TAP THE LINK BELOW.
- The 150 px watermark is set in YouTube Studio (Branding > Video watermark), not burned in.

---

## Edit style: "premium" (default since 2026-11-29, matched to Fahd's two reference videos)

Built by `tools/assemble.py` + `tools/polish.py` + `tools/doodle.py`; fonts ship in `brand/fonts/` (Anton, Montserrat ExtraBold, both OFL).

**Long episodes (16:9)**
- Captions: Anton caps, white, heavy black outline and drop shadow, the spoken word in yellow (#FFD21F), 3-4 words at a time, bottom centre. The first ~7 s (cold open) use big centred captions.
- Chapter tag top-left: "07  THE SHEPHERD" (number in yellow) on a dark box, from the script's scene titles.
- Progress bar: thin yellow bar along the bottom edge with a white tick at every chapter.
- Titles (`title:`): big yellow Anton with a thin outline and shadow, white Montserrat sub-line. Numbers count up as they pop in.
- Labels (`label:`): black Anton on a yellow tag with a hard shadow. Numbers count up.
- Picture cards: a `label` with `c: red` (or `card: true`) blurs and darkens the frame and pops up a white paper card with the headline in red and the shot's picture inset ("17 DAYS LATER"). Use them for the big beats, roughly one every 30-60 s.
- Stamps: white Anton on a rounded black tag, typewriter.
- Transitions cycle whip, glitch (RGB split + sliced rows), zoom, whip, glitch, flash; each with its own sound.
- Light film grain and vignette over everything; mix at -14 LUFS with the music bed under the voice.

**Shorts (9:16)**
- Hook title for the first 2.8 s at the top: white line + yellow line, from `Hook: LINE ONE | LINE TWO` in the Short's .md.
- Labels become yellow tags at the top of the frame; titles sit at the top too.
- Captions mid-screen (y 1250), Anton, 2-3 words, spoken word in yellow.
- Thin yellow progress bar along the top edge.
- End: the last picture darkens, a two-line question (`End: LINE ONE | LINE TWO`), a yellow FULL VIDEO tag, a bouncing yellow triangle and TAP THE LINK BELOW.

Not reproduced: the reference's hand-made explainer diagrams inside cards (we inset the shot's own picture instead) and its "source" citation tags (add a stamp if a number needs a source on screen).

## Pacing and motion (default since 2026-11-29, Fahd: "each clip 1-2 s max, more footage, Remotion")

- **No picture stays on screen longer than ~2 s.** `fast_cuts()` in tools/assemble.py splits every shot into pieces of
  1.0-1.9 s (long videos LONG_CUT_S 1.6, Shorts CUT_S 1.2, uneven rhythm). Piece 1 is the shot's own picture, wide, with
  its overlays; then it alternates between the shot's extra pictures and saliency-picked close-ups of the pictures.
  No cut while a picture card is on screen; pins/arrows keep the wide picture.
- **Extra pictures per episode:** `episodes/<EP>/extras.yaml` lists 2-4 extra prompts per shot (named S07_d2.jpg,
  S07_d3.jpg...; `=Other.png` reuses a picture). Aim for about one new picture per 2 s of narration (EP003: 139 extras,
  112 wide + 27 vertical for the shots the Shorts use). Make them free in Flow (Nano Banana 2.1).
- **Animated footage:** ~15-20 Veo clips per episode (Flow, Veo 3.1 Lite, Frames mode from an existing picture, 10 credits
  each, 8 s 720p). Save as art/<picture>.mp4 next to the picture; the build plays the clip instead of the still. Pick
  action beats (jets, artillery, trains, ships, explosions, weather).
- **Remotion motion graphics** (motion/, run by tools/motion.py before assemble in the build):
  - Animated maps: a shot with `motion: {cam, beats}` in animation.yaml becomes a MapScene (war-room terrain, drawn LoC
    and roads, pins, arrows, rings, dots, jets, big numbers; marked SIMPLIFIED MAP). Use one per chapter that has
    geography.
  - Chapter cards: every chapter opens on a 1.8 s "CHAPTER 0N" card with the title over its first picture.
  - End screen: see Branding.
- Shorts never fade to black at the end: the last cut runs straight into the end card.
