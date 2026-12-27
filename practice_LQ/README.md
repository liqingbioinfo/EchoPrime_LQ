# EchoPrime practice

Run the commands from the repository root. Keep virtual environments, model weights and scans out of Git.

## Current attempt with Python 3.10.13

Reuse the current environment. In a fresh shell at the EchoPrime root,
these commands reproduce the module setup used for the Rust test.

```bash
module load StdEnv/2023 StdEnvACCRE/2023 rust/1.70.0
module load python/3.10.13
source .venv310/bin/activate
python -c 'import sys; print(sys.version, sys.executable)'
```

### Try the cluster wheel for Polars 0.15.9

The cluster listed `0.15.9+computecanada` as the only available wheel in the
0.15 series. This is a trial substitution for the upstream `0.15.14` pin.
It avoids compiling Polars. EchoPrime compatibility is unverified.

[Cluster requirements](requirements-cluster.txt) changes only the Polars pin.

Install from the copy. Reusing the upstream file would request 0.15.14 again.

```bash
python -m pip install --only-binary=polars -r practice_LQ/requirements-cluster.txt &&
  python -m pip check &&
  python -c 'import polars as pl; print(pl.__version__, pl.DataFrame({"x": [1, 2]}).shape)'
```

The small DataFrame should have shape `(2, 1)`. This tests basic Polars use.
Verify the actual EchoPrime workflow before relying on the substitution.

## Earlier attempt with Python 3.12.4

Start in the EchoPrime clone, in the directory containing `requirements.txt`.
Load the Python module before creating the environment. Confirm that
`python --version` prints `Python 3.12.4` before continuing.

```bash
module load python/3.12.4
python --version
```

### First setup

Create the environment once. If the clone already has a working Python 3.12.4
environment, skip creation and use the activation steps below.

```bash
python -m venv .venv
source .venv/bin/activate
```

### Install dependencies

First try the pinned OpenCV version as a prebuilt wheel. The source build
failed on this cluster (see the log below). Use the following commands from
the clone root with the environment active.

```bash
python -m pip install --only-binary=opencv-python-headless "numpy<2" -r requirements.txt &&
  python -m pip check &&
  python -c 'import cv2, numpy; print(cv2.__version__, numpy.__version__)'
```

The NumPy cap is a runtime precaution for this older OpenCV wheel. It cannot
fix a source build. If pip reports no matching OpenCV wheel, try the module
route below. If another package fails, diagnose that package separately.

### Alternative if the pinned OpenCV wheel is unavailable

Check for a cluster module compatible with the loaded Python. This can change
the OpenCV version from the upstream pin. Stop if the module is unavailable,
the Python version changes or the import fails.

```bash
module spider opencv
module load opencv
python -c 'import sys, cv2; print(sys.executable, sys.version, cv2.__version__)'
```

If the import succeeds with the intended environment, skip just the OpenCV
pin in a local copy. Check resolution before installing. This approach assumes
the remaining requirements use package names, as in the upstream file.

```bash
sed '/^opencv-python-headless==4\.5\.5\.64[[:space:]]*$/d' requirements.txt > .venv/requirements-cluster.txt
python -m pip install --dry-run --only-binary=pywavelets,polars -r .venv/requirements-cluster.txt
```

Only after a successful dry run, install and test the imports.

```bash
python -m pip install --only-binary=pywavelets,polars -r .venv/requirements-cluster.txt &&
  python -m pip check &&
  python -c 'import cv2, numpy, pywt, polars; print(cv2.__version__, numpy.__version__)'
```

If you use this route, load the same OpenCV module in every new session or
batch job after loading Python. Record the working module version in the log.

### Later sessions and batch jobs

From the EchoPrime root, load the same module and activate the existing environment.

```bash
module load python/3.12.4
source .venv/bin/activate
python --version
```

## Check the active environment

From the repository root with the intended environment active, run:

```bash
python practice_LQ/check_setup.py .
```

Expect Python 3.10.13 for `.venv310` or 3.12.4 for the earlier `.venv`.
Record the versions and commit in the log. This check does not run inference.

## Optional Windows check

From the repository root in PowerShell, the following command checks the local
Windows interpreter only. The cluster environment is separate.

```powershell
py .\practice_LQ\check_setup.py .
```

## Practice log

Copy this entry for each session. Record only de-identified observations
and omit private file paths and credentials.

### 2026-12-27 | Environment check

- Goal: Identify the Python interpreter and the EchoPrime revision used for practice.
- Upstream URL and commit:
- Python 3.12.4 loaded successfully. The checkout requested `opencv-python-headless==4.5.5.64`.
- Running `python -m pip install -r requirements.txt` selected an OpenCV source archive.
  Its isolated build required [NumPy 1.21.2](https://pypi.org/project/numpy/1.21.2/),
  which requires Python below 3.11. Installation stopped before completing.
- [pip check](https://pip.pypa.io/en/stable/cli/pip_check/) found no conflicts
  among installed packages. It cannot confirm installation of the requirements file.
- Switched to Python 3.10.13 in a separate environment to try the original pins.

### Python 3.10.13 | Polars metadata failure

- The traceback confirmed Python 3.10.13 and the environment `.venv310`.
- pip selected `polars-0.15.14.tar.gz`. During metadata preparation, maturin
  received `PermissionError: [Errno 13]` when trying to execute `cargo --version`.
- The traceback does not confirm that OpenCV installed successfully.
- The wheel-only test found no matching distribution for Polars 0.15.14.
  The cluster listed 0.15.9+computecanada. Testing that build is pending.

### Python 3.10.13 | Cargo runs but cannot resolve a dependency

- Loading the Rust module resolved the Cargo permission error. Both Cargo
  and rustc reported 1.70.0-dev. pip used the Python in `.venv310`.
- Running `python -m pip install polars==0.15.14` stopped during metadata
  preparation. Cargo could not find `jsonpath_lib` on the `improve_compiled`
  branch of `ritchie46/jsonpath`, requested by `polars-ops` 0.26.1.
- Next test: use the cluster wheel in a separate requirements copy above.
  If the original version is essential, request a compatible 0.15.14 wheel
  from cluster support.
