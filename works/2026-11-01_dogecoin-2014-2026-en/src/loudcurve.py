"""Print max momentary loudness per 2 s bar: python3 loudcurve.py file.wav"""
import re, subprocess, sys, collections
r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', sys.argv[1], '-af', 'ebur128=framelog=info', '-f', 'null', '-'],
                   capture_output=True, text=True)
bars = collections.defaultdict(list)
for l in r.stderr.splitlines():
    m = re.search(r't:\s*([\d.]+)\s.*?M:\s*([-\d.]+)', l)
    if m:
        bars[int(float(m.group(1)) // 2)].append(float(m.group(2)))
line = ''
for b in sorted(bars):
    line += f'{b * 2:3d}s:{max(bars[b]):6.1f} '
    if b % 8 == 7:
        print(line); line = ''
print(line)
