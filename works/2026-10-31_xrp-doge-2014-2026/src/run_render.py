"""Render every segment in parallel chunks (fresh interpreter per chunk), then concat.

python3 run_render.py            -> all segments, out/video_noaudio.mp4
python3 run_render.py xrp 36 44  -> test clip of one segment between two act-local times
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
CHUNKS = {'opening': 1, 'xrp': 7, 'doge': 7, 'finale': 1}


def run(job):
    seg, ci, f0, f1, path = job
    r = subprocess.run([sys.executable, os.path.join(SRC, 'render_chunk.py'), seg, str(f0), str(f1), path],
                       capture_output=True, text=True, env=os.environ.copy())
    if r.returncode != 0:
        raise RuntimeError(f'{seg} chunk {ci} failed:\n{r.stderr[-3000:]}')
    return r.stdout.strip()


def main():
    t_start = time.time()
    if len(sys.argv) == 4:  # test clip
        seg, a, b = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
        path = os.path.join(OUT, f'test_{seg}_{a:g}-{b:g}.mp4')
        print(run((seg, 0, int(round(a * S.FPS)), int(round(b * S.FPS)), path)))
        print('wrote', path)
        return
    segs = sys.argv[1:] or [n for n, _, _ in S.SEGMENTS]
    jobs = []
    for name, g0, length in S.SEGMENTS:
        if name not in segs:
            continue
        nf = int(round(length * S.FPS))
        k = CHUNKS[name]
        edges = [round(nf * i / k) for i in range(k + 1)]
        for ci in range(k):
            jobs.append((name, ci, edges[ci], edges[ci + 1], os.path.join(OUT, f'seg_{name}_{ci:02d}.mp4')))
    # longest first keeps all four workers busy until the end
    jobs.sort(key=lambda j: -(j[3] - j[2]) * (2.2 if j[0] in ('xrp', 'doge') else 1.0))
    with cf.ThreadPoolExecutor(max_workers=4) as ex:
        for msg in ex.map(run, jobs):
            print(msg, f'(elapsed {time.time() - t_start:.0f}s)', flush=True)
    with open(os.path.join(OUT, 'segs.txt'), 'w') as f:
        for name, g0, length in S.SEGMENTS:
            for ci in range(CHUNKS[name]):
                f.write(f"file 'seg_{name}_{ci:02d}.mp4'\n")
    subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0',
                    '-i', os.path.join(OUT, 'segs.txt'), '-c', 'copy', os.path.join(OUT, 'video_noaudio.mp4')], check=True)
    print('total', round(time.time() - t_start), 's')


if __name__ == '__main__':
    main()
