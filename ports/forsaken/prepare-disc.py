#!/usr/bin/env python3
"""Prepare the US Windows CD for Pinedra on a computer with unshield or Docker."""
import hashlib
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

if len(sys.argv) != 3:
    sys.exit("Usage: prepare-disc.py TRACK01.bin OUTPUT_DIRECTORY")
dest = Path(sys.argv[2]).resolve()
if dest.exists():
    sys.exit("Choose a new output directory")
source = Path(sys.argv[1])
digest = "b333365388e993325a5c885259c0307c53382491925dbd3ad378458ad8b8e509"
if source.stat().st_size != 216715632:
    sys.exit("Expected the US PC CD data track (216715632 bytes)")
track = source.read_bytes()
if hashlib.sha256(track).hexdigest() != digest:
    sys.exit("Unrecognised CD data track")

# This exact image uses raw 2352-byte sectors and a Joliet directory.
def read(sector, length):
    return b''.join(track[i*2352+16:i*2352+2064]
                    for i in range(sector, sector+(length+2047)//2048))[:length]

def extent(record):
    return (int.from_bytes(record[2:6], 'little'), int.from_bytes(record[10:14], 'little'))

def walk(directory, prefix=''):
    i = 0
    while i < len(directory):
        if not directory[i]:
            i += 2048 - i % 2048
            continue
        entry = directory[i:i+directory[i]]
        i += len(entry)
        if entry[32] < 2:
            continue
        name = entry[33:33+entry[32]].decode('utf-16be').split(';')[0].lower()
        if name in ('', '.', '..') or '/' in name or '\\' in name:
            raise ValueError(name)
        path = prefix + name
        if entry[25] & 2:
            yield from walk(read(*extent(entry)), path + '/')
        else:
            yield path, extent(entry)

with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
    root = Path(tmp)
    data = root / 'core/data'
    for name, location in walk(read(*extent(read(18, 2048)[156:]))):
        if name == 'data1.cab':
            (root/name).write_bytes(read(*location))
        elif name.startswith('data/levels/'):
            output = root/'core'/name
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_bytes(read(*location))
    if shutil.which("unshield"):
        subprocess.run(["unshield", "-d", str(root), "-L", "x", str(root/"data1.cab")],
                       stdout=subprocess.DEVNULL, check=True)
    else:
        subprocess.run(['docker','build' ,'-t','forsaken-import','-'],check=True,
                   input=b'FROM debian:bookworm-slim\nRUN apt-get update && apt-get install -y --no-install-recommends unshield\n')
        subprocess.run(['docker','run','--rm','--network','none','-v',f'{root}:/out',
                    'forsaken-import','unshield','-d','/out','-L','x','/out/data1.cab'],
                   stdout=subprocess.DEVNULL,check=True)
    levels = data/'levels'
    maps = sorted(p.stem for p in levels.glob('*/*.mxv'))
    # Provisional lists for testing until the original progression is confirmed.
    missions = [m for m in maps if (levels/m/(m+'.nme')).exists()]
    special = ['accworld','probeworld','endscene']
    battle = [m for m in maps if m not in missions+special]
    if len(maps)!=31 or not (data/'textures').is_dir():
        sys.exit("Unexpected disc contents")
    for name,items in [('mission',missions),('battle',battle),('levels',missions+battle),('splash',special)]:
        (levels/(name+'.dat')).write_text('\n'.join(items)+'\n')
    output = root / "forsaken-us"
    output.mkdir()
    shutil.move(data, output / "data")
    (output / "forsaken-us.id").write_text(digest + "\n")
    output.rename(dest)
    print(f"Copy {dest} as a complete folder to /media/fat/pinedra/install/")
