#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
export WINEPREFIX="${WINEPREFIX:-$HOME/.local/share/ltspice/fresh64}" WINEDEBUG="${WINEDEBUG:--all}"
exe='C:\Program Files\ADI\LTspice\LTspice.exe'
for f in 01_CW_1090.asc 02_PPM_1090.asc; do
  wine "$exe" -b -run "$f"
  grep -aq 'Total elapsed time:' "${f%.asc}.log"
done
python3 analizar.py
