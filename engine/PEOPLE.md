# How the people move

Everything a person does is one dict, the pose. `P.draw(shot, M, pose)` draws them: `M` is where they stand (feet on the ground, +z in front of them, +x on their left). The code is in `people.py` (one person), `stage.py` (people together, steps, things in hands), `drape.py` (clothes) and `figure.py` (faces, hair, hands).

All lengths in a pose are in the person's own measure: a person of size `k=1` is about 1.6 high, the shoulders are at 1.045, an arm reaches .517 from the shoulder.

## The pose

| Key | What it does |
|---|---|
| `lean` `twist` `sway` | the body bends forward, turns, tips sideways |
| `hip` `dx` `dz` | the hips go up or down, sideways, forward |
| `head` | (nod, turn, tip) |
| `face` | `open` `smile` `happy` (laughing eyes) `wow` `sad` `closed` |
| `shine` | how strongly a light mirrors in the eyes; less when it is right in front of them |
| `glint=0` | no lights in the eyes, for someone far out of focus: blurred, they swell to white discs that cover the eyes. Use it with `shine=.12` |
| `hairshade=0` | the hair throws no shadow. That of a braid, right on the sleeve under it, looks like a stain on the cloth |
| `hL` `hR` | where a hand is, measured on the body, so it rides along when the body leans |
| `wL` `wR` | where a hand is in the world; takes the place of `hL` `hR` |
| `dL` `dR` | where the fingers point (world) |
| `nL` `nR` | where the palm faces (world) |
| `vL` `vR` | how much of `d` and `n` counts, 0 to 1. Blend it in, or the wrist flips when a hand takes hold |
| `gL` `gR` | the grip: `relax` `open` `grip` `cup` `point` `write` `lay` (flat on something) `book` `pray` |
| `cL` `cR` | how far the palm stays off a surface: .06 for a loose hand, .02 to .034 for a flat one |
| `mL` `mR` | how far the wrist bends at most (.95; 1.3 for a hand that leans on a table) |
| `pL` `pR`, `qL` `qR` | where the elbow should point, and how much that counts |
| `avoid` | what the arms keep out of besides their own body: other people's `solid()`, `Cap` (an arm, a rod), `Box(M, half sizes)` |
| `free` | True: this arm may touch its own body |
| `fL` `fR` | the feet; `tL` `tR` tip the shoes, `uL` `uR` is the slope of the ground under them, `eL` `eR` its height |
| `kL` `kR` | where the knee points |
| `legs` | True: draw the legs of someone in a robe as well |
| `leg` `hipy` `bent` | another length or height of the thigh, for sitting and kneeling |
| `floor` `seat` | what the coat or the dress lies on: height of the ground in the world; (height, depth) of the seat |

`mixp(a, b, w)` blends two poses. `IDLE` is how somebody stands.

## Arms

- An arm never locks straight. When a target is out of reach, the shoulder gives first and then the hand stops short of it. That looks natural in the arm, but the hand misses the thing. So **move the person or the thing until the hand gets there**; `checks/arms.py` prints every hand that falls short.
- The elbow finds its own place: behind the body when the arm hangs, below when it reaches forward, out to the side when it is raised. Set `pL` or `pR` only when something is in the way.
- An elbow that stands above the line from shoulder to hand looks as if the arm bends backwards. `checks/arms.py` lists it as `wrong`. In a hug, `low` keeps it down.
- Everything a hand does goes over several frames. `stops(K, M, p, sd, t, [...])` takes a hand from stop to stop.
- A solid that appears from one frame to the next throws the arm aside in one frame. Let its size grow instead.

## Legs and steps

- `walkp(phase)` is a walk that goes on; the shoes land on the heel and leave with the toes, and the feet stay planted when the root moves `4*st` in a cycle.
- `Steps(at, yaw, L, K, ...)` plans every footprint of someone who runs or walks along a way and stops there. `body(r)` gives the pose, `feet(r, M, p)` sets the feet, `ground(r)` is the height of the body over steps and thresholds. `Way(points)` makes the way; `cruise(u)` and `runto(u)` turn time into distance.
- The longest natural step is about .30 of the size when walking and .36 when running. If someone has to be faster than that, give them more time or a shorter way.
- `plant(p, M, K, h)` puts both feet on uneven ground and tips the shoes with it.
- `kneel(P, low)`, `sit(P, top, front)`, `perch(P)` give the legs of people who kneel or sit; `onknees(P, M, p)` lays their hands on their thighs.

## Hands on things

- `inhand(P, sd, r)`: where a ball lies in a hand that has just been drawn. `palmto(K, c, d, n, r)`: where the palm goes to take a ball. Whoever gives and whoever takes must both touch the thing at one moment.
- `rod(P, sd)`: where a stick or a handle runs through a fist (`grip`) that has just been drawn. It must lie along the thumb side of the hand, so a stick that stands upright needs `d` and `n` level.
- `together(P, M, p, h, z, gap, top, tilt, roll, side, turn)`: the two hands of one person, palm on palm. The arms are short and the body is broad, so the forearms come in from the sides: hands that point up like in a prayer need a wrist that bends by 80 degrees, and their fingers end up in each other. Here each hand lies flat on its own side of one plane instead. Use `tilt=.9, roll=.5, turn=.5` for hands that are folded, `tilt=.2, roll=.9, turn=.5` with a `gap` that opens and closes for a clap. Call it last, when the body has its pose.
- `claps(P, M, p, t, t0, t1, ...)` brings the hands there from wherever they are.
- Choose `top` and `roll` so that the camera looks along the palms, not into the lower one: there the shadow of the upper hand looks like a stain.
- `clasp(...)`: two people take each other's hand. `cling(...)`: a child holds on to a grown-up.
- After `draw`, `P.handM[sd]` is the whole hand (its columns: thumb side, fingers, palm). Attach things to that, never to a fixed spot.

## Hugs

- `hug(s, A, B, x, z, th, k, ...)` with `k` from 0 (apart) to 1 (in each other's arms). A's arms go on top; `part` says who comes closer (0: A stands still, 1: B does). Both step `o` to the side, so the heads pass each other.
- `low='AR'` (or `AL`, `BR`, `BL`): this elbow must hang down. `bent=.9`: while they are still on their way to each other, the arms reach out by at most that share of their length.
- `arms_open` leads into it, `soft` is the mean of a few moments and keeps a hand from slipping past an arm in one frame, `floor` and `feet` are for uneven ground and running feet.
- Others who join: `upto` finds where they stop, `cling` gives them something to hold.

## Clothes

Coats, dresses and robes hang from the waist over the legs, and lie on the seat or the ground (`drape.py`). It follows from the pose alone, so every frame can be drawn by itself. A knee that comes too high still lifts the hem: check people who sit or kneel with `checks/clash.py`.

## Never keep anything between frames

A frame may be the first one a process draws. So nothing may depend on what was drawn before it.

- What `memo` keeps must be the same whoever asks first. **A function made inside a loop must not use the loop's variables**: they change afterwards. Bind them, as in `def run(yf=yf):`.
- `checks/pure.py` plays every shot forwards and backwards and prints what differs.
