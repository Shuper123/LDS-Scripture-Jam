# LDS Scripture Jam

Animated lyric videos for scripture songs, drawn entirely in code. Every frame comes from a small 3D renderer in this repository: no video editor, no 3D program, no graphics card.

| Video | Scripture | Length |
|---|---|---|
| [Small and Simple Things](videos/small-and-simple-things) | Alma 37:6-8 | 4:11 |

## What is where

| Folder | Holds |
|---|---|
| `engine/` | shared by every video: the renderer (`lumen`), shapes (`geo`, `sculpt`), houses, trees and props (`village`, `treewood`, `landmarks`, `world`), the characters (`figure`, `people`, `stage`, `hands`), and song timing, lyrics and rendering (`film`) |
| `videos/<name>/` | one video: `scenes/`, `song.json` (timing), `video.json` (title, audio file, gold words, the closing scripture card), `audio/`, `assets/` |
| `videos/_starter/` | the smallest possible scene, to copy for a new video |
| `render/` | draw the film in pieces, redo changed pieces, join them with the song |
| `checks/` | tools that measure clipping, arms, jumps, flicker, feet on the ground, lyric timing and audio sync |

Songs and finished videos are not in git. GitHub refuses files over 100 MB, and a finished video is about 200 MB. Put the song at `videos/<name>/audio/song.m4a` before joining.

## Run it

Needs Linux on a 64-bit Intel or AMD processor, with Python 3, ffmpeg and g++. On Windows, use WSL.

```bash
./setup.sh                                                   # once, about 2 minutes
python3 engine/film.py sheet test.jpg 640 3 30 78 140        # look at the moments 30 s, 78 s and 140 s
python3 render/farm.py & python3 render/farm.py rev & wait   # the whole film at 1080p, several hours; one worker per core is fastest
python3 render/join.py                                       # the finished video, in out/<name>/
```

## Change something

1. Find the scene in the video's own README and edit `videos/<name>/scenes/sc_*.py`.
2. Look at it: `python3 engine/film.py sheet test.jpg 960 2 77.5 78.0`
3. Redraw only that stretch: `python3 render/redo.py 75-87`
4. `python3 render/join.py`

How people move, hold things and hug: [engine/PEOPLE.md](engine/PEOPLE.md). Which check finds what: [CLAUDE.md](CLAUDE.md).

`redo.py` and `join.py` need the other finished pieces in `out/<name>/pieces/`. On a fresh machine that means one full render first.

## The closing scripture card

Every video ends by fading to a near-blank gold page (channel gold `#E8A33A`) with the verses in indigo (`#1C1833`). It is drawn by `engine/endcard.py` from the `endcard` entry in `video.json`: the reference, the verses (`*words*` are set in italic), `start` (song second the fade begins), `fade` and `hold` (seconds). The video runs `hold` seconds past the fade, with silence under the card once the song is over. While the card fades in, the last scene should not also fade to black: check `CARD` in the scene, as `s22` does.

After changing the card, redraw from its start to the end: `python3 render/redo.py 224-end`, then `python3 render/join.py`.

## Start a new video

1. Copy `videos/_starter` to `videos/<new-name>` and fill in `video.json`, including `endcard`: the verses' text, and the song second where the film fades to it.
2. Make `song.json` from the song: see `videos/small-and-simple-things/timing/README.md`.
3. Write scenes. Work on it with `VIDEO=<new-name>` in front of any command, such as `VIDEO=my-song python3 engine/film.py sheet test.jpg 640 3 5 10 15`.

The fonts are renamed cuts of Fraunces, under the SIL Open Font License (`fonts/licenses`).
