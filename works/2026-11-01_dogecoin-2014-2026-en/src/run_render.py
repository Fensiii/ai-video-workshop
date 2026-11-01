"""Render the standalone videos in parallel chunks (fresh interpreter per chunk), then concat.

python3 run_render.py              -> both videos: out/video_xrp_noaudio.mp4, out/video_doge_noaudio.mp4
python3 run_render.py doge         -> one video
python3 run_render.py xrp 34 44    -> test clip of one video between two times
"""
import concurrent.futures as cf
import os
import subprocess
import sys
import time

import assets as S

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'out')
SRC = os.path.dirname(os.path.abspath(__file__))
os.makedirs(OUT, exist_ok=True)
CHUNKS = 8


def run(job):
    seg, ci, f0, f1, path = job
    r = subprocess.run([sys.executable, os.path.join(SRC, 'render_chunk.py'), seg, str(f0), str(f1), path],
                       capture_output=True, text=True, env=os.environ.copy())
    if r.returncode != 0:
        raise RuntimeError(f'{seg} chunk {ci} failed:\n{r.stderr[-3000:]}')
    return r.stdout.strip()


def main():
    t_start = time.time()
    if len(sys.argv) == 4:
        seg, a, b = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
        path = os.path.join(OUT, f'test_{seg}_{a:g}-{b:g}.mp4')
        print(run((seg, 0, int(round(a * S.FPS)), int(round(b * S.FPS)), path)))
        return
    assets = sys.argv[1:] or ['xrp', 'doge']
    nf = int(round(S.DURATION * S.FPS))
    jobs = []
    for name in assets:
        edges = [round(nf * i / CHUNKS) for i in range(CHUNKS + 1)]
        for ci in range(CHUNKS):
            jobs.append((name, ci, edges[ci], edges[ci + 1], os.path.join(OUT, f'seg_{name}_{ci:02d}.mp4')))
    with cf.ThreadPoolExecutor(max_workers=4) as ex:
        futs = [ex.submit(run, j) for j in jobs]
        for fu in cf.as_completed(futs):
            print(fu.result(), f'(elapsed {time.time() - t_start:.0f}s)', flush=True)
    for name in assets:
        lst = os.path.join(OUT, f'segs_{name}.txt')
        with open(lst, 'w') as f:
            for ci in range(CHUNKS):
                f.write(f"file 'seg_{name}_{ci:02d}.mp4'\n")
        subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0',
                        '-i', lst, '-c', 'copy', os.path.join(OUT, f'video_{name}_noaudio.mp4')], check=True)
    print('total', round(time.time() - t_start), 's')


if __name__ == '__main__':
    main()
