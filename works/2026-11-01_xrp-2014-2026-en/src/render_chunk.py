"""Render frames [f0, f1) of one segment and encode them: python3 render_chunk.py <segment> <f0> <f1> <out.mp4>"""
import os
import subprocess
import sys
import time

seg, f0, f1, path = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
if seg in ('xrp', 'doge'):
    os.environ['ASSET'] = seg
import numpy as np  # noqa: E402

if seg in ('xrp', 'doge'):
    import render as R
    draw = R.render_frame
    W, H, FPS = R.W, R.H, R.FPS
else:
    raise SystemExit(f"unknown segment {seg}")
    draw = BK.render_opening if seg == 'opening' else BK.render_finale
    W, H, FPS = BK.W, BK.H, BK.FPS

cmd = ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y',
       '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
       '-c:v', 'libx264', '-preset', 'medium', '-crf', '15', '-threads', '2',
       '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
       '-movflags', '+faststart', path]
p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
arr = np.zeros((H, W, 4), np.uint8)
t0 = time.time()
for fi in range(f0, f1):
    arr[:] = 0
    draw(fi, arr)
    p.stdin.write(arr.tobytes())
p.stdin.close()
p.wait()
print(f'{seg} [{f0},{f1}) {f1 - f0} frames in {time.time() - t0:.0f}s', flush=True)
