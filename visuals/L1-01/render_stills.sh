#!/bin/bash
# Render every episode 1.1 still. Usage: ./render_stills.sh [width] [samples]   (default 2560 x 64; finished stills are skipped)
cd "$(dirname "$0")"
W=${1:-2560}; S=${2:-64}
DIR=stills; [ "$W" -lt 1920 ] && DIR=previews
for s in $(grep -oP '^@shot\("\K[^"]+' stills_L1-01.py); do
  [ -f "$DIR/S$s.png" ] && continue
  ../blender/blender.sh -b -P stills_L1-01.py -- "$s" "$W" "$S" > "$DIR.log" 2>&1 || echo "FAIL $s"
  grep -q Traceback "$DIR.log" && { echo "ERROR $s"; tail -5 "$DIR.log"; }
done
echo done
