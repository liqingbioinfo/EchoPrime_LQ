#!/bin/bash -l
set -e

module load StdEnv/2023 gcc/12.3
module load python/3.10.13
module load scipy-stack/2024a
module load opencv/4.10.0

source /data/l2_bioinfo1/liq17/Future/EchoPrime_LQ/.venv310/bin/activate

exec python -m ipykernel_launcher "$@"
