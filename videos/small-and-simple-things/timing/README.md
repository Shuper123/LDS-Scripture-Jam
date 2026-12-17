# How `song.json` was made

`song.json` holds when every word is sung, where the beats fall, how hard each drum hit is, and how loud the song is over time. The film reads all its timing from it.

These scripts are tuned to this one song. For another song, copy this folder and change the parts listed below.

Extra libraries: `pip install librosa soundfile onnxruntime`. Run everything inside this folder.

| Step | Command | Makes |
|---|---|---|
| 1 | `ffmpeg -i ../audio/song.m4a -ar 44100 -ac 2 song44.wav` | plain audio |
| 2 | write `subs.srt` | the lyrics with rough times; `[Verse 1]` lines mark sections, `(line)` marks an echo |
| 3 | `python3 sep.py` | `vocal44.wav`, `inst44.wav` (voice and band apart) |
| 4 | `python3 align2.py` | `cand.pkl` (each word's time, measured by two speech models) |
| 5 | `python3 beats.py` then `python3 report.py` | `beatwork.npz`, `env.npz` (beats, bars, loudness) |
| 6 | `python3 make_song.py` | `../song.json` |

Models go in `models/` (about 1.9 GB, not in git):

- https://github.com/TRvlvr/model_repo/releases/download/all_public_uvr_models/UVR-MDX-NET-Voc_FT.onnx, saved as `models/voc_ft.onnx`
- https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-nemo-ctc-en-conformer-large.tar.bz2, unpacked
- https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-omnilingual-asr-1600-languages-300M-ctc-2025-11-12.tar.bz2, unpacked

## What to change for another song

- The song length: `225.9` and `225.95` in `align_core.py` and `align2.py`, `226.0` and `225.9735` in `make_song.py`.
- The tempo: `p0`, `lo` and `hi` in `beats.py` are the beat length in 1/100 s (45.8 is 131 bpm). `cue` there is only a printout for checking.
- The bar phase: `beats[2::4]` in `report.py` picks which beat starts a bar.
- `fix` in `make_song.py`: words whose time was corrected by hand.
- The English speech model reads English only. For Spanish lyrics use the omnilingual model's times alone.
