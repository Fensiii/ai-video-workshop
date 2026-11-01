"""Contact sheet of test frames: python3 sheet.py <dir> <out.jpg> [cols]"""
import glob, os, subprocess, sys
d, out = sys.argv[1], sys.argv[2]
cols = int(sys.argv[3]) if len(sys.argv) > 3 else 4
fs = sorted(glob.glob(os.path.join(d, 't_*.png')))
args = []
for f in fs:
    args += ['-i', f]
n = len(fs); rows = (n + cols - 1) // cols
flt = ''.join(f'[{i}:v]scale=640:360,drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf:text={os.path.basename(f)[2:-4]}:x=8:y=8:fontsize=22:fontcolor=yellow[v{i}];' for i, f in enumerate(fs))
for i in range(n, rows * cols):
    flt += f'color=black:s=640x360[v{i}];'
flt += ''.join(f'[v{i}]' for i in range(rows * cols)) + f'xstack=inputs={rows * cols}:layout=' + '|'.join(f'{(i % cols) * 640}_{(i // cols) * 360}' for i in range(rows * cols)) + '[out]'
subprocess.run(['ffmpeg', '-v', 'error', '-y', *args, '-filter_complex', flt, '-map', '[out]', '-frames:v', '1', out], check=True)
