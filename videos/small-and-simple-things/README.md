# Small and Simple Things

Scripture: Alma 37:6-8. Length 4:11, 1920x1080, 30 frames a second, 131 beats a minute. The song file is not in git: put it at `audio/song.m4a`.

## The one map

Every outdoor shot plays somewhere on one map, `scenes/town.py`, so the hill, the great tree, the streets and the lake are always where they were. To see it:

```bash
python3 videos/small-and-simple-things/townmap.py names map.png   # the town with the names of its places
python3 videos/small-and-simple-things/townmap.py shots map.png   # a pin for every shot: where the camera stands and which way it looks
```

- The great tree stands on **Tree Hill**, in the middle. The town lies round the foot of the hill. **Main Street** runs south, through the **square**, to the **dock** and the **lake**.
- The sun rises over the **eastern pass** and sets in the west.
- The tree's story, so it never changes size or place by accident: an old tower on a bare hill; a young tree bursts out of it (0:21); it grows with each chorus; green with golden lights at night, in blossom in the glory shots, gold at the end.
- A shot keeps its own coordinates and says where on the map it stands: `P = TN.place('dock')`, then `TN.draw(s, P, t, track)` puts the whole town round it. New places go into `PLACES`, or use `TN.Place(x, z, yaw)` directly.

## Scene list

To change the moment at 1:18, find the row that covers 1:18, then the function of that name in that file under `scenes/`.

| Time | Scene | File | Where on the map | What happens |
|---|---|---|---|---|
| 0:00 | `s1a` | `sc_a` | Tree Hill | The glowing tree up close, title, a light falls |
| 0:08 | `s1b` | `sc_a` | Tree Hill | Down through the clouds |
| 0:12 | `s2a` | `sc_a` | Tree Hill | The girl finds a glowing seed and picks it up, busy men pass |
| 0:15 | `s2b` | `sc_a` | Tree Hill | She plants it with her own hands while they walk on |
| 0:19 | `s3a` | `sc_a` | under Tree Hill | Roots spread underground |
| 0:21 | `s3b` | `sc_a` | Tree Hill | The bare hill blooms, the young tree bursts out of the old tower |
| 0:25 | `s4` | `sc_a` | Tree Hill | The tree grows out of the stone tower |
| 0:28 | `s5a` | `sc_b` | the girl's bedroom | Reading scripture on the window seat, the tree outside |
| 0:32 | `s5b` | `sc_b` | the girl's bedroom | Prayer beside the bed |
| 0:36 | `s5c` | `sc_b` | over the roofs | The prayer rises over the town |
| 0:43 | `s6a` | `sc_c` | Tree Hill | The tree bursts into light |
| 0:45 | `s6b` | `sc_c` | Tree Hill | GREAT THINGS; the camera takes off through the leaves into the stars |
| 0:50 | `s6c` | `sc_c` | eight places in the town | Eight quick acts of kindness |
| 0:57 | `s6d` | `sc_c` | Main Street | The light flies from the hill down to the lake |
| 1:01 | `s6e` | `sc_c` | the farm fields | The clouds break |
| 1:05 | `s7a` | `sc_c` | Pine Wood | A traveler in the snow, lights show the way |
| 1:09 | `s7b` | `sc_c` | the girl's door | Out of the door and into each other's arms |
| 1:12 | `s8` | `sc_d` | Main Street, then the square | A man turns back to help, and it passes on |
| 1:27 | `s9a` | `sc_d` | long ago | A record keeper engraves the plates |
| 1:30 | `s9b` | `sc_d` | long ago | A cabinet of three stages: the record is written, buried in the hill, read by a pioneer family |
| 1:34 | `s10` | `sc_d` | the girl's bedroom | The giant pop-up book: her own town in paper |
| 1:41 | `s11a` | `sc_e` | the lake | A traveler in a boat, from storm to calm |
| 1:51 | `s11b` | `sc_e` | the girl's garden | The garden fills with people |
| 1:54 | `s12a` | `sc_e` | the lake | One light touches the lake |
| 1:56 | `s12b` | `sc_e` | the lake | GREAT THINGS over the water |
| 2:01 | `s12c` | `sc_e` | the dock | The girl lets her lantern go |
| 2:09 | `s13` | `sc_e` | the eastern pass | Among the lanterns, up the river valley and over the crest |
| 2:16 | `s14` | `sc_e` | the landing | The boats come home, the embrace on the dock |
| 2:23 | `s15` | `sc_f` | the lake before the town | The girl hops from light to light over the water |
| 2:36 | `s16a` | `sc_f` | Tree Hill | The crowd around the tree |
| 2:38 | `s16b` | `sc_f` | Tree Hill | The tree inside a dewdrop |
| 2:45 | `s17` | `sc_f` | Main Street | Color returns to the street and runs up the hill |
| 2:52 | `s18` | `sc_f` | Tree Hill | Seven paths of people lead to the tree |
| 2:59 | `s19` | `sc_f` | by the square | The long table |
| 3:07 | `s21` | `sc_g` | the girl's garden | The girl, then the whole town curls up into a little planet, then the tree of light |
| 3:40 | `s22` | `sc_g` | | Two hands and the light between them, then the scripture card |

## Files

| File | Holds |
|---|---|
| `scenes/town.py` | the map: ground, roads, houses, trees, lake, places, skies and daylight, and `Bend`, which curls the town into a ball |
| `scenes/highpass.py` | the eastern pass |
| `scenes/rooms.py` | the rooms: the girl's bedroom with the pop-up book, the record keeper's hall, the cabinet of three stages |
| `scenes/sc_*.py` | the scenes in the list above |
| `townmap.py` | draws the two maps |

`scenes/sc_g.py` uses `engine/hands.py` for the hands. `assets/glory.png` is the picture inside the dewdrop; `assets/make_glory.py` draws it again after a change to the tree or the hill. `timing/` shows how `song.json` was made. `outmax.json` is written by `checks/lyrfix.py`.
