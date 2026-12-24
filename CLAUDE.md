# Working in this repository

Read `README.md` for the layout and commands, and the README in the video's folder for its scene list.

## How the film works

- The film is a pure function of song time. `@shot(t0,t1)` registers a scene function; it gets `t` in song seconds and returns a `Shot` (camera, light, things drawn). Never keep state between frames: motion blur calls each scene 8 times per frame, pieces render in any order, and two processes run at once.
- Build expensive meshes inside `memo(key, fn)`.
- Helpers to know: `sm` `lin` `eout` `eio` (easing), `pulse` `beat_t` `bar` `ev` (the song), `T RX RY RZ S` and `xfp` (transforms), `cast(name)` and `Person.draw(shot, M, pose)`, `hug`, `Walk`, `walkp`, `orb`, `dust`, `LY.line` (lyrics).
- A pose is a dict: `lean twist hip head face wL wR` (hand targets in world space) `fL fR` (feet) `avoid` (solids to keep arms out of).
- A person or a tree is several meshes, and how many can change with the face. Use `pieces()` and `bones()` from `checks/_start.py` to find a head, a hand or a foot; never count on mesh numbers.
- A hand that writes: `gR='write'` closes the fingers on a pen, `FG.PEN` is the point they pinch and the direction of the pen. `scribe_()` in `sc_d.py` shows how to keep its tip on the line.
- `hug(..., soft=moments)` averages nearby moments, so a hand that slides past an arm never flicks.
- After a person is drawn, `P.bodyM`, `P.headM` and `P.hands` hold where they ended up. Attach lights and props to those, never to a fixed height, or they float when the person bends.

## One map for every outdoor shot ("Small and Simple Things")

- The whole town is one model: `scenes/town.py`. The great tree stands at 0,0 on Tree Hill; +x is east, +z is south; streets lie at height -8, the lake at -10.2. The town, the hill, the woods, the river and the mountains never move.
- A shot stands somewhere in it: `P=TN.place('tree')` or `TN.Place(x,z,angle)`. Inside the shot, 0,0,0 is that spot. `P.h(x,z)` is the ground, `P.floor(x,z)` is what a foot stands on (road, paving or grass), `P.dir(v)` turns a direction of the world, so sun, moon and shadows agree from shot to shot.
- `TN.draw(shot,P,t,...)` draws everything that is in view; `TN.put_tree`, `TN.put_ruin`, `TN.grass`, `TN.treelight` add the tree, the ruined tower, tall grass and the light in the crown. `python3 videos/small-and-simple-things/townmap.py` draws the map with every camera on it.
- Tree story, so it never jumps: old tower on a bare hill, young tree out of the tower (0:21), green with lights at night, blossom in the glory shots, gold at the end.
- Houses have windows and doors on the street side only. Where a camera sees them from behind, call `TN.backs(s,P,center,...)` with a fixed center, or windows pop in as the camera moves.
- The little planet is the same town: `env.bend` curls it into a ball in the renderer, `TN.Bend` does the same to points in Python, and materials with `STRAIGHT` are left alone.
- Rooms are in `scenes/rooms.py`; the eastern pass is `scenes/highpass.py`. The tree of light (`lighttree()` in `sc_a.py`) is the same great tree in gold, with roots that hang free.
- The wood of the great tree (`engine/treewood.py`) is one carved mesh, kept in `out/cache/`. The first run after a change to it takes about 30 s longer.

## Workflow

- Preview stills first (`film.py sheet`, `checks/zoom.py` for a full-size crop). A 1080p frame takes 1 to 2 s; a full render takes hours.
- A render process keeps the code it started with. After an edit, start a new one.
- Redraw only the pieces a change touches, then join. Check that the frames on both sides of each join match.
- After moving anyone, run `checks/feet.py` (feet on the ground), `popscan.py` and `runclip.py` for that shot. `handsheet.py` shows every hand in close-up, `facecover.py` finds hands that hide a face, `lyricface.py` finds sung words that cross one.
- `out/` is not in git. Commit code as soon as it works, because a cloud workspace is temporary.

## Mistakes already made, so they need not be repeated

- **Held objects facing the camera instead of the person.** A book's pages face the reader; we see its cover.
- **Hands:** rounded shapes pushed through each other look broken. Put a hand on an object's edge or fully on one side of it, never halfway through a surface.
- **Characters overlapping:** use `hug` and `apart` from `stage.py`, then measure with `runclip.py` and `summ.py`. Under about 25 px in an embrace is normal contact.
- **Flicker:** strobing lightning, beat flashes that jump in one frame, and lights that swell at the lens. Use `swell` and `pulse`, which rise over three frames, and fade anything near the lens with `nearfade`.
- **Snaps:** blend poses with `mixp` when someone goes from standing to walking. `popscan.py` finds one-frame jumps of bodies, heads, hands and props; `jit.py` with `jitsum.py` also finds elbows and knees.
- **Rings of light seen from the side** turn into a bar across the picture. Start them when the camera looks down on them.
- **Light from below** leaves dark smudges round a nose. Add a soft `fillcol` from the camera.
- **Surface patterns** (`BARK`, `PLASTER` and the rest) fade by size in the world. On something drawn thousands of times larger, divide `nscale` by that scale or it looks like plastic.
- **Faces:** keep lights, petals, waving hands and lyrics off them.
- **Lyrics:** each word lights up exactly when sung. `wordtime.py` checks reading time; run `lyrfix.py` after moving lyrics so two lines never share a spot.

## Known and left alone in "Small and Simple Things"

- Some elbows and knees twitch by a few pixels while people walk or run.

## Do not commit

Song files, finished videos, or anything from `out/`. They are in `.gitignore` on purpose.
