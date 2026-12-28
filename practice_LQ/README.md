# EchoPrime on ACCRE

**Installation succeeded** in `.venv310` with Python 3.10.13. The installation
log ends with `Successfully installed`. The EchoPrime import, notebook and GPU
inference still need verification.

## Start a session

Use a **compute node**. NumPy crashed during import on gateway `gw01`, while
NumPy and OpenCV both imported successfully on compute node `cn1275`.
The cause of the gateway crash is unknown.

Run these Bash commands from the root of `EchoPrime_LQ` in each new compute
session or batch job. If Conda is active, run `conda deactivate` first.

```bash
hostname
module load StdEnv/2023 gcc/12.3
module load python/3.10.13
module load scipy-stack/2024a
module load opencv/4.10.0

# Create once. On later visits, reuse the existing environment.
if [ ! -d .venv310 ]; then
    python -m venv .venv310
fi
source .venv310/bin/activate
python -c 'import sys; print(sys.version, sys.executable)'
python -c 'import numpy, cv2; print(numpy.__version__, cv2.__version__)'
```

Check for Python 3.10.13 under `.venv310/bin/python`, NumPy 1.26.4 and
OpenCV 4.10.0. If an import fails, check `hostname` and `module list` before
installing packages. Activation alone does not load the cluster modules.

**Returning users** can skip the installation and go to [Verify the environment](#verify-the-environment).

## Install dependencies once

Keep [the upstream requirements](../requirements.txt) unchanged. The
[cluster requirements](requirements-cluster.txt) select the available Polars
wheel. Generate a local copy that omits OpenCV because the module supplies
`cv2`. Repeat this step if the cluster requirements change.

```bash
sed '/^opencv-python-headless==/d' practice_LQ/requirements-cluster.txt > .venv310/requirements-hpc.txt
python -m pip install -r .venv310/requirements-hpc.txt
```

Keep the environment out of Git. From the repository root, run this once
to add a local Git exclusion if needed.

```bash
git check-ignore -q .venv310/ || printf '\n/.venv310/\n' >> .git/info/exclude
```

### Versions from the successful session

| Package | Version | Evidence |
| --- | --- | --- |
| NumPy | 1.26.4 | Compute-node import with SciPy stack |
| OpenCV | 4.10.0 | Compute-node import with OpenCV module |
| Polars | 0.15.9+computecanada | pip installation log |
| PyTorch | 2.6.0+computecanada | pip installation log |
| PyTorch Lightning | 2.2.0.post0 | pip installation log |
| Transformers | 4.57.0 | pip installation log |
| pydicom | 2.3.1 | pip installation log |
| SymPy | 1.13.1+computecanada | pip installation log |

These are observed versions. Future installs can resolve different indirect
dependencies. pip warned that Transformers 4.57.0 was yanked for a setup
issue, then installed the pinned release. It left the shared SymPy 1.12.1
installation in place and installed 1.13.1 in the environment.

## Verify the environment

Run each check from the repository root. `pip check` checks installed
dependency metadata. The import test also exercises the module-provided
libraries and the local EchoPrime code without loading model weights.

```bash
python -m pip check
python practice_LQ/check_setup.py .
python - <<'PY'
import sys
import numpy, cv2, polars, pydicom, sympy, torch, transformers
print(sys.executable)
for package in (numpy, cv2, polars, pydicom, sympy, torch, transformers):
    print(package.__name__, package.__version__)
print("CUDA available:", torch.cuda.is_available())
import torchvision
print("torchvision", torchvision.__version__)
from echo_prime import EchoPrime
print("EchoPrime import succeeded")
PY
```

A CPU allocation can report `CUDA available: False`. EchoPrime imports
`torchvision`, which was absent from the pip installation summary. If its
import fails, check for a cluster build compatible with the installed PyTorch
before starting the demo.

## Use EchoPrimeDemo.ipynb

Start Jupyter on a compute node with the same modules loaded. To register
the active environment once, run:

```bash
python -m ipykernel install --user --name echoprime310 --display-name "EchoPrime (Python 3.10)"
```

Open [EchoPrimeDemo.ipynb](../EchoPrimeDemo.ipynb) and select **EchoPrime
(Python 3.10)**. Kernel registration records the interpreter. The Jupyter
job must also load the modules above. Check the first cell before inference:

```python
import sys
from pathlib import Path
import numpy, cv2
print(sys.executable, numpy.__version__, cv2.__version__)
print(Path.cwd(), Path("model_data/example_study").is_dir())
```

Confirm the interpreter belongs to `.venv310` and the example study is
visible from the notebook directory. Follow the [project README](../README.md)
for the model weights and both candidate embedding files.

## Practice log

- **Python 3.12.4.** The OpenCV 4.5.5.64 source build requested
  [NumPy 1.21.2](https://pypi.org/project/numpy/1.21.2/), which requires
  Python below 3.11. We switched to Python 3.10.13.
- **Polars 0.15.14.** The cluster offered no matching wheel. Loading
  `rust/1.70.0` resolved the Cargo permission error, but the source build
  could not resolve `jsonpath_lib` on the `improve_compiled` branch of
  `ritchie46/jsonpath`. The cluster wheel for 0.15.9 installed successfully.
- **OpenCV 4.5.5.64.** The compiler rejected a call to `dgeev_` against the
  OpenBLAS 0.3.24 LAPACK headers. Loading OpenCV 4.10.0 and omitting the
  pip package avoided compiling it.
- **Compute node.** NumPy failed in `_sanity_check` on the gateway even
  without OpenCV. Moving the test to a compute node allowed both imports.
  The remaining packages installed in `EchoPrime_LQ/.venv310`.

Record future checks with the Git revision, modules, command and result.
Keep personal paths, clinical data and credentials out of the log.
