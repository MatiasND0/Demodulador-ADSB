#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
project_dir=$PWD
export LD_LIBRARY_PATH="$project_dir/.tools/openems/lib:$project_dir/.tools/sysroot/usr/lib/x86_64-linux-gnu${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
export MPLBACKEND=Agg
exec "$project_dir/.venv/bin/python" "$project_dir/simulate.py" "$@"
