#!/usr/bin/env bash
# Recreate everything the scripts need next to src/: data/ fonts/ samples/npz_fl/ lib/ work/ out/
# usage: bash setup.sh   (network: raw.githubusercontent.com, registry.npmjs.org, pypi.org)
set -euo pipefail
SRC=$(cd "$(dirname "$0")" && pwd)
ROOT=$(dirname "$SRC")
mkdir -p "$ROOT"/{data,fonts,work,out,lib,samples/fl,samples/npz_fl}
pip install -q skia-python scipy numpy

# skia-python links eglGetCurrentDisplay / eglGetProcAddress / eglQueryString; CPU raster never calls them
gcc -shared -fPIC -o "$ROOT/lib/libEGL.so.1" "$SRC/egl_stub.c"

# Coin Metrics community data (daily close; assets.DATA_END pins the cut-off used in the video)
for a in xrp doge; do
  curl -sS -o "$ROOT/data/${a}_full.csv" "https://raw.githubusercontent.com/coinmetrics/data/master/csv/$a.csv"
  python3 - "$ROOT/data/${a}_full.csv" "$ROOT/data/${a}_cm.csv" <<'PY'
import csv, sys
rows = [r for r in csv.DictReader(open(sys.argv[1])) if r['PriceUSD']]
with open(sys.argv[2], 'w') as f:
    f.write('time,PriceUSD,CapMrktCurUSD\n')
    for r in rows:
        f.write(f"{r['time']},{r['PriceUSD']},{r['CapMrktCurUSD']}\n")
PY
done

# fonts (TTF inside the expo packages)
cd "$ROOT/fonts"
for p in @expo-google-fonts/inter @expo-google-fonts/cinzel @expo-google-fonts/playfair-display; do npm pack "$p" --silent >/dev/null; done
for f in *.tgz; do tar xzf "$f"; done
find . -name "*.ttf" | grep -E "Inter_(100Thin|200ExtraLight|300Light|400Regular|500Medium|600SemiBold|700Bold)|Cinzel_(700Bold|900Black)|PlayfairDisplay_(400Regular|700Bold|900Black|400Regular_Italic|700Bold_Italic)\.ttf" | while read -r f; do cp "$f" .; done
rm -rf package *.tgz

# orchestral samples: FluidR3_GM soundfont (Frank Wen, CC BY 3.0), one mp3 per note -> samples/npz_fl/<instrument>.npz
cd "$ROOT/samples/fl"
python3 - > list.txt <<'PY'
names = ['C', 'Db', 'D', 'Eb', 'E', 'F', 'Gb', 'G', 'Ab', 'A', 'Bb', 'B']
def midi(s):
    return 12 * (int(s[-1]) + 1) + names.index(s[:-1])
ins = {'string_ensemble_1': ('C2', 'C7'), 'cello': ('C2', 'C5'), 'contrabass': ('C1', 'C4'), 'choir_aahs': ('C3', 'C6'),
       'french_horn': ('C2', 'C6'), 'trombone': ('C2', 'C5'), 'brass_section': ('C2', 'C6'), 'tuba': ('C1', 'C4'),
       'timpani': ('C2', 'C4'), 'taiko_drum': ('C1', 'C5'), 'celesta': ('C4', 'C7'), 'pizzicato_strings': ('C2', 'C6'),
       'tremolo_strings': ('C3', 'C7'), 'orchestra_hit': ('C3', 'C5'), 'reverse_cymbal': ('C3', 'C5'),
       'synth_strings_1': ('C2', 'C6'), 'glockenspiel': ('C5', 'C7')}
for k, (a, b) in ins.items():
    for m in range(midi(a), midi(b) + 1):
        print(k, f'{names[m % 12]}{m // 12 - 1}')
PY
xargs -P 16 -n 2 sh -c 'mkdir -p "$0"; [ -s "$0/$1.mp3" ] || curl -s -f -o "$0/$1.mp3" "https://raw.githubusercontent.com/gleitz/midi-js-soundfonts/gh-pages/FluidR3_GM/$0-mp3/$1.mp3"' < list.txt
python3 - <<'PY'
import glob, os, subprocess
import numpy as np
for d in sorted(glob.glob('*/')):
    out = {}
    for f in sorted(glob.glob(d + '*.mp3')):
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 'f32le', '-ac', '1', '-ar', '48000', '-'],
                             capture_output=True).stdout
        out[os.path.basename(f)[:-4]] = np.frombuffer(raw, np.float32)
    np.savez(os.path.join('..', 'npz_fl', d.rstrip('/') + '.npz'), **out)
PY
echo "setup done. export LD_LIBRARY_PATH=$ROOT/lib before rendering."
