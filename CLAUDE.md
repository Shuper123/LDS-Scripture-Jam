# Working in this repository

Read `README.md` for the layout and commands, and the README in the video's folder for its scene list.

## How the film works

- The film is a pure function of song time. `@shot(t0,t1)` registers a scene function; it gets `t` in song seconds and returns a `Shot` (camera, light, things drawn). Never keep state between frames: motion blur calls each scene 8 times per frame, pieces render in any order, and two processes run at once.
- Build expensive meshes inside `memo(key, fn)`.
- Helpers to know: `sm` `lin` `eout` `eio` (easing), `pulse` `beat_t` `bar` `ev` (the song), `T RX RY RZ S` and `xfp` (transforms), `cast(name)` and `Person.draw(shot, M, pose)`, `hug`, `Walk`, `walkp`, `orb`, `dust`, `LY.line` (lyrics).
- A pose is a dict: `lean twist hip head face wL wR` (hand targets in world space) `fL fR` (feet) `avoid` (solids to keep arms out of).
- After a person is drawn, `P.bodyM`, `P.headM` and `P.hands` hold where they ended up. Attach lights and props to those, never to a fixed height, or they float when the person bends.

## Workflow

- Preview stills first (`film.py sheet`, `checks/zoom.py` for a full-size crop). A 1080p frame takes 1 to 2 s; a full render takes hours.
- A render process keeps the code it started with. After an edit, start a new one.
- Redraw only the pieces a change touches, then join. Check that the frames on both sides of each join match.
- `out/` is not in git. Commit code as soon as it works, because a cloud workspace is temporary.

## Mistakes already made, so they need not be repeated

- **Held objects facing the camera instead of the person.** A book's pages face the reader; we see its cover.
- **Hands:** rounded shapes pushed through each other look broken. Put a hand on an object's edge or fully on one side of it, never halfway through a surface.
- **Characters overlapping:** use `hug` and `apart` from `stage.py`, then measure with `runclip.py` and `summ.py`. Under about 25 px in an embrace is normal contact.
- **Flicker:** strobing lightning, beat flashes that jump in one frame, and lights that swell at the lens. Use `swell` and `pulse`, which rise over three frames, and fade anything near the lens with `nearfade`.
- **Snaps:** blend poses with `mixp` when someone goes from standing to walking. `popscan.py` finds one-frame jumps of bodies, heads, hands and props; `jit.py` with `jitsum.py` also finds elbows and knees.
- **Faces:** keep lights, petals, waving hands and lyrics off them.
- **Lyrics:** each word lights up exactly when sung. `wordtime.py` checks reading time; run `lyrfix.py` after moving lyrics so two lines never share a spot.

## Known and left alone in "Small and Simple Things"

- One man's forearm blurs for a single frame at 139.8 s, in the hug on the dock.
- Some elbows and knees twitch by a few pixels while people walk or run.

## Do not commit

Song files, finished videos, or anything from `out/`. They are in `.gitignore` on purpose.
