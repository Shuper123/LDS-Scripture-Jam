# Small and Simple Things

Scripture: Alma 37:6-8. Length 3:46, 1920x1080, 30 frames a second, 131 beats a minute. The song file is not in git: put it at `audio/song.m4a`.

## Scene list

To change the moment at 1:18, find the row that covers 1:18, then the function of that name in that file under `scenes/`.

| Time | Scene | File | What happens |
|---|---|---|---|
| 0:00 | `s1a` | `sc_a` | The glowing tree, title, a light falls |
| 0:08 | `s1b` | `sc_a` | Down through the clouds |
| 0:12 | `s2a` | `sc_a` | The girl finds the light, busy men pass |
| 0:15 | `s2b` | `sc_a` | She plants it while they look on |
| 0:19 | `s3a` | `sc_a` | Roots spread underground |
| 0:21 | `s3b` | `sc_a` | The grey field blooms |
| 0:25 | `s4` | `sc_a` | A tree grows out of the stone tower |
| 0:28 | `s5a` | `sc_b` | Reading scripture on the window seat |
| 0:32 | `s5b` | `sc_b` | Prayer beside the bed |
| 0:36 | `s5c` | `sc_b` | The prayer rises over the village |
| 0:43 | `s6a` | `sc_c` | The tree bursts into light |
| 0:45 | `s6b` | `sc_c` | GREAT THINGS |
| 0:51 | `s6c` | `sc_c` | Eight quick acts of kindness |
| 0:58 | `s6d` | `sc_c` | The light rolls through the village |
| 1:01 | `s6e` | `sc_c` | The clouds break |
| 1:05 | `s7a` | `sc_c` | A traveler in the snow, lights show the way |
| 1:09 | `s7b` | `sc_c` | Welcomed home at the door |
| 1:12 | `s8` | `sc_d` | The street: a man turns back to help, and it passes on |
| 1:27 | `s9a` | `sc_d` | A scribe engraves the plates |
| 1:30 | `s9b` | `sc_d` | The record is handed down to a family |
| 1:34 | `s10` | `sc_d` | The giant pop-up book |
| 1:41 | `s11a` | `sc_e` | Alone in a boat, from storm to calm |
| 1:51 | `s11b` | `sc_e` | The garden fills with people |
| 1:54 | `s12a` | `sc_e` | One light touches the lake |
| 1:56 | `s12b` | `sc_e` | GREAT THINGS over the water |
| 2:02 | `s12c` | `sc_e` | The girl on the dock lets her lantern go |
| 2:09 | `s13` | `sc_e` | Among the lanterns |
| 2:16 | `s14` | `sc_e` | The boats come home, the embrace on the dock |
| 2:23 | `s15` | `sc_f` | Small steps, rings of light |
| 2:36 | `s16a` | `sc_f` | The crowd around the tree |
| 2:38 | `s16b` | `sc_f` | The tree inside a dewdrop |
| 2:45 | `s17` | `sc_f` | Color returns to the street |
| 2:52 | `s18` | `sc_f` | Paths of people lead to the tree |
| 2:59 | `s19` | `sc_f` | The long table |
| 3:06 | `s21` | `sc_g` | The girl, the living earth, the tree of light |
| 3:38 | `s22` | `sc_g` | The hands |

`scenes/sc_g.py` uses `engine/hands.py` for the hands. `timing/` shows how `song.json` was made. `outmax.json` is written by `checks/lyrfix.py`.
