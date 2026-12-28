#!/bin/bash -l
set -e

root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
module load StdEnv/2023 gcc/12.3
module load python/3.10.13 scipy-stack/2024a opencv/4.10.0
source "$root/.venv310/bin/activate"
exec "$root/.venv310/bin/python" -m ipykernel_launcher "$@"
