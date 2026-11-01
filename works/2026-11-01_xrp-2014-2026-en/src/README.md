# XRP / Dogecoin 2014–2026, English YouTube versions: generator scripts

Two standalone 16:9 videos (2:02 each, 1920×1080 30 fps), same engine as the Chinese two-act version
(`works/2026-10-31_xrp-doge-2014-2026/src/`) with English text and Western colours (green up, red down).

| Time | Content |
|---|---|
| 0–8 s | Title card (Cinzel), preview of the whole history, "It all started at $x" |
| 8–108 s | The chart: one event every ~4 s, era titles, milestones, shake / push-in / markers |
| 108–122 s | Pull back to the full history, summary (≈ N×), tagline, data source, fade to black |

## Files

- `assets.py`: **all on-screen English text and every event** (time, date, category, title, value, two description lines,
  tag, beam label), eras, milestones, overview labels, summary. Event times are integer seconds, big moments on even
  seconds, so the score's hits land on bar downbeats (120 BPM).
- `common.py`: loads one asset (`ASSET=xrp|doge`), time mapping, camera precompute, `dump_timeline()`; English category labels (`CAT_EN`).
- `render.py`: frame renderer (skia). `render_chunk.py` / `run_render.py`: parallel chunked render + concat.
- `music.py`: epic orchestral score per video from FluidR3_GM samples (CC BY 3.0); XRP in D minor, Dogecoin in E minor,
  both end on the tonic major. Energy/mode keyframes follow the market and are remapped onto the event times.
- `sfx.py`: light UI sound effects (no pitched elements). `mix.py`: master to −14 LUFS / ≤ −1.2 dBTP for YouTube.
- `thumbnail.py`: 1280×720 YouTube thumbnail. `sheet.py`, `loudcurve.py`: self-checks. `egl_stub.c`: see below.

## Reproduce

```bash
bash setup.sh
export LD_LIBRARY_PATH=$(pwd)/../lib
ASSET=xrp python3 render.py 50.3 116.5            # stills -> ../work/test_xrp/
python3 run_render.py                             # both videos, silent -> ../out/video_<asset>_noaudio.mp4
for a in xrp doge; do
  ASSET=$a python3 -c "import common; common.dump_timeline('../work/timeline_$a.json')"
  ASSET=$a python3 music.py && ASSET=$a python3 sfx.py && ASSET=$a python3 mix.py && ASSET=$a python3 thumbnail.py
done
cd ../out && for a in xrp doge; do
  ffmpeg -y -i video_${a}_noaudio.mp4 -c:v libx264 -preset slow -b:v 5500k -pass 1 -passlogfile p_$a -an -f null /dev/null
  ffmpeg -y -i video_${a}_noaudio.mp4 -i mix_$a.wav -map 0:v -map 1:a -c:v libx264 -preset slow -b:v 5500k -pass 2 \
    -passlogfile p_$a -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart ${a}_final.mp4
done
```

## Notes

- Data: Coin Metrics community CSV (daily close), cut at 2026-05-23 by `assets.DATA_END`. License: CC BY-NC 4.0.
- Music samples: FluidR3_GM (CC BY 3.0) instead of MusyngKite (CC BY-SA 3.0) so the upload only needs a credit line.
- skia-python 144 links three EGL symbols that Chromium's libEGL.so no longer exports; `egl_stub.c` builds a stub
  `libEGL.so.1` (CPU raster never calls them).
