# Working in this repository

Read `README.md` for the layout and commands, and the README in the video's folder for its scene list.

## How the film works

- The film is a pure function of song time. `@shot(t0,t1)` registers a scene function; it gets `t` in song seconds and returns a `Shot` (camera, light, things drawn). Never keep state between frames: motion blur calls each scene 8 times per frame (a third number in `@shot`, or a function of `t`, changes that: thin bright things that fly past need up to 40, or they show as rows of lines), pieces render in any order, and two processes run at once.
- Build expensive meshes inside `memo(key, fn)`.
- Helpers to know: `sm` `lin` `eout` `eio` (easing), `pulse` `beat_t` `bar` `ev` (the song), `T RX RY RZ S` and `xfp` (transforms), `cast(name)` and `Person.draw(shot, M, pose)`, `hug`, `Walk`, `walkp`, `orb`, `dust`, `LY.line` (lyrics).
- A pose is a dict: `lean twist hip head face wL wR` (hand targets in world space) `fL fR` (feet) `avoid` (solids to keep arms out of). **Read `engine/PEOPLE.md` before you move anyone**: all pose keys, arms, steps, hands on things, hugs and clothes.
- What `memo` keeps must not depend on which frame came first. A function made in a loop binds the loop's variables: `def run(yf=yf):`.
- A person or a tree is several meshes, and how many can change with the face. Use `pieces()` and `bones()` from `checks/_start.py` to find a head, a hand or a foot; never count on mesh numbers.
- A hand that writes: `gR='write'` closes the fingers on a pen, `FG.PEN` is the point they pinch and the direction of the pen. `scribe_()` in `sc_d.py` shows how to keep its tip on the line.
- `hug(..., soft=moments)` averages nearby moments, so a hand that slides past an arm never flicks. `Steps` plans the footprints of someone who runs or walks somewhere and stops there.
- After a person is drawn, `P.bodyM`, `P.headM` and `P.hands` hold where they ended up. Attach lights and props to those, never to a fixed height, or they float when the person bends.

## One map for every outdoor shot ("Small and Simple Things")

- The whole town is one model: `scenes/town.py`. The great tree stands at 0,0 on Tree Hill; +x is east, +z is south; streets lie at height -8, the lake at -10.2. The town, the hill, the woods, the river and the mountains never move.
- A shot stands somewhere in it: `P=TN.place('tree')` or `TN.Place(x,z,angle)`. Inside the shot, 0,0,0 is that spot. `P.h(x,z)` is the ground, `P.floor(x,z)` is what a foot stands on (road, paving or grass), `P.dir(v)` turns a direction of the world, so sun, moon and shadows agree from shot to shot.
- `TN.draw(shot,P,t,...)` draws everything that is in view; `TN.put_tree`, `TN.put_ruin`, `TN.grass`, `TN.treelight` add the tree, the ruined tower, tall grass and the light in the crown. Beside a footpath seen from close by, add a second `TN.grass(verge=True)`, or a bare strip shows there; the grass in front of the girl's house is `TN.yardgrass`. `python3 videos/small-and-simple-things/townmap.py` draws the map with every camera on it.
- Tree story, so it never jumps: old tower on a bare hill, young tree out of the tower (0:21), green with lights at night, blossom in the glory shots, gold at the end.
- Houses have windows and doors on the street side only. Where a camera sees them from behind, call `TN.backs(s,P,center,...)` with a fixed center, or windows pop in as the camera moves.
- The little planet is the same town: `env.bend` curls it into a ball in the renderer, `TN.Bend` does the same to points in Python, and materials with `STRAIGHT` are left alone.
- Rooms are in `scenes/rooms.py`; the eastern pass is `scenes/highpass.py`. The tree of light (`lighttree()` in `sc_a.py`) is the same great tree in gold, with roots that hang free.
- The wood of the great tree (`engine/treewood.py`) is one carved mesh, kept in `out/cache/`. The first run after a change to it takes about 30 s longer.

## Workflow

- Preview stills first (`film.py sheet`, `checks/zoom.py` for a full-size crop). A 1080p frame takes 1 to 2 s; a full render takes hours.
- A render process keeps the code it started with. After an edit, start a new one.
- Redraw only the pieces a change touches, then join. Check that the frames on both sides of each join match.
- After moving anyone, run the checks below for that shot, then look at the worst spots they name.
- `out/` is not in git. Commit code as soon as it works, because a cloud workspace is temporary.
- After an edit to `engine/lumen.cpp`, `lumen.ispc` or `checks/geomq.cpp` run `./setup.sh` again: both are compiled there. A check that says `libgeomq.so` is missing needs the same.

## Checks

Times are seconds of the film. They take a minute or two each; four can run at once.

| To find | Run |
|---|---|
| anything that goes through anything | `checks/clash.py 3 T0 T1 a.json`, then `checks/summ.py 8 a.json` for the list and `checks/see.py sheet.jpg 8 a.json - 12 4 400` for pictures of the worst spots |
| crowds that pass through something (lanterns, flowers, floating lights: `clash.py` skips what is drawn more than 60 times) | `checks/swarm.py T0 T1` |
| stick-straight or folded arms, arms that bend the wrong way, hands that fall short | `checks/arms.py T0 T1` |
| anything that jumps in one frame, or pops up | `checks/popscan.py T0 T1` |
| lights, sparks, stars or grass that switch on or off in one frame (`popscan.py` only follows people and single props) | `checks/sparks.py T0 T1` |
| elbows, hands and knees that twitch | `checks/jit.py a.pkl s8:72.5-76`, then `checks/jitsum.py 2 20 a.pkl` |
| feet off the ground | `checks/feet.py T0 T1` |
| shoes hidden by a kerb or sunk into the road | `checks/shoes.py T0 T1` |
| fast camera moves that show combs instead of a blur | `checks/blur.py`, then more moments: the third number of `@shot` |
| hands or lyrics in front of a face | `checks/facecover.py .1 T0 T1`, `checks/lyricface.py .1 T0 T1` |
| props, lanterns, lights or other people in front of a face | `checks/facehid.py T0 T1` |
| lyrics that cross each other or go too fast | `checks/lyrfix.py`, `checks/wordtime.py` |
| things that depend on what was drawn before | `checks/pure.py T0 T1` |

To look closer: `checks/figures.py` cuts out and enlarges every person, `checks/look.py` shows a moment from the side or from above, `checks/handsheet.py` shows every hand.

## Mistakes already made, so they need not be repeated

- **Held objects facing the camera instead of the person.** A book's pages face the reader; we see its cover.
- **Hands:** rounded shapes pushed through each other look broken. Put a hand on an object's edge or fully on one side of it, never halfway through a surface.
- **Characters overlapping:** use `hug`, `clasp`, `cling` and `apart` from `stage.py`, then measure with `clash.py`. In an embrace, a hand or a sleeve up to about 25 px into a coat is normal contact.
- **Arms like sticks:** the hand's target was too far away. Move the person or the thing closer; never let an arm stretch.
- **Arms that bend backwards:** an elbow above the line from shoulder to hand, while the hand is in front. Seen in a hug; `low` in `hug` keeps it down.
- **The two hands of one person** in each other, when they fold them, pray or clap. Use `together` or `claps`. `clash.py` lists them as `self ... handL x handR`: more than about 4 px there is a fault, not a grip.
- **Things that fly into a hand, or cross a gap by themselves:** whoever gives and whoever takes must both touch the thing at one moment.
- **Feet that slide or run through a step:** `Steps` with `h=P.floor`, or `plant` for people who stand.
- **People who float over a seat or sink into it:** `sit` and `kneel`, with `seat` and `floor` in the pose so the clothes lie on it.
- **Drifting petals and sparks:** keep them off faces (`Shot.faces`) and round people (`petals(away=...)`).
- **Flicker:** strobing lightning, beat flashes that jump in one frame, and lights that swell at the lens. Use `swell` and `pulse`, which rise over three frames, and fade anything near the lens with `nearfade`.
- **Things that switch off:** a light, a trail of sparks, mirrored stars or a field of grass behind an `if` on time or distance is gone in one frame, and the eye sees a blink. Let it fade, shrink or melt into the next thing over four to six frames first, and only then leave it out.
- **Things pressed flat** until they pop up (`S(1,1e-5,1)`) still show as a thin line. Shrink them to nothing: `S(1e-6)`.
- **Snaps:** blend poses with `mixp` when someone goes from standing to walking, and let things grow over three frames or more.
- **Small bright lights far out of focus** (`Cam(ap=...)`) swell into white discs. Dim the stars behind a close-up (`stars(a=...)`). On faces in the background the lights in the eyes make the eyes white: give those people `glint=0, shine=.12` in the pose. In a fast slide, bright mesh points draw squiggles through the lens blur, so close the aperture while the camera slides.
- **Rings of light seen from the side** turn into a bar across the picture. Start them when the camera looks down on them.
- **Mirror images in the lake** show solid things only. Lights, stars and sparks need a `mirror()` of their own (`sc_f.py`), or a dark tree stands under a golden one.
- **Things that float beside someone who hops or walks on** end up between that person and the camera. Let them fade before the person sets off.
- **Light from below** leaves dark smudges round a nose. Add a soft `fillcol` from the camera.
- **Hard shadows** of a head on a door, a wall or snow look like holes, stains or stones. Use `soft=.16` to `.2` in the light, a little `fillcol`, and 10 or more moments. Where the shadow falls far from what casts it, add `smooth=True`, or its steps stand apart like a fan.
- **White things in the snow at night** need the color and the lamplight of the ground (`_homeslab`). In any other white, a shadow on them looks like a brown stain.
- **A flat sea under waves** shows through the troughs as dark round shapes. Leave it open in the middle.
- **A river far away** reads as a pale plank. Use `TN.draw(stream=False)` or `streammat=dict(rim=.05)` where it stands behind someone.
- **Surface patterns** (`BARK`, `PLASTER` and the rest) fade by size in the world. On something drawn thousands of times larger, divide `nscale` by that scale or it looks like plastic.
- **People from behind and from the side:** look at the hairline, the ears and the ends of the braids too, not only at the face.
- **Faces:** keep lights, petals, waving hands and lyrics off them. `facefree` puts out sparks and raindrops that would pass in front of one.
- **Lyrics:** each word lights up exactly when sung. `wordtime.py` checks reading time; run `lyrfix.py` after moving lyrics so two lines never share a spot.

## Do not commit

Song files, finished videos, or anything from `out/`. They are in `.gitignore` on purpose.
