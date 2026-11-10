#!/bin/sh
set -eu
trial_root=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
export COCOINDEX_CODE_DIR="$trial_root/.trial-runtime/ccc"
export OMP_NUM_THREADS=4
export MKL_NUM_THREADS=4
export TOKENIZERS_PARALLELISM=false
cd "$trial_root/.trial-runtime/corpus"
exec "$trial_root/.trial-venv/bin/ccc" "$@"
