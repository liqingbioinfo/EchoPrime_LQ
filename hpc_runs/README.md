# EchoPrime on Vanderbilt ACCRE

Run [EchoPrimeDemo.ipynb](../EchoPrimeDemo.ipynb) from the repository root.
The saved notebook shows CUDA available on an NVIDIA A100-SXM4-40GB,
50 videos processed and a feature prediction cell with output.

**Returning users** can go straight to [GPU JupyterLab](#gpu-jupyterlab).
If your kernel still points to `practice_LQ/start_kernel.sh`, first
[register the kernel again](#register-the-kernel) after syncing the renamed
`hpc_runs` folder to ACCRE. Keep your existing `.venv310`.

## Prepare Python once

Run the following in Bash on an ACCRE compute node. A CPU node is enough for
installation. From the gateway, request a short allocation if needed:

```bash
salloc -N 1 -n 1 -c 2 --mem=8G --time=00:30:00
hostname
```

If still on a gateway after allocation, run `srun --pty bash` and check
`hostname` again. NumPy crashed on `gw01` but imported on `cn1275`.
Deactivate Conda if active. Adjust the project path for your own checkout.

```bash
cd /data/l2_bioinfo1/liq17/Future/EchoPrime_LQ
module load StdEnv/2023 gcc/12.3
module load python/3.10.13 scipy-stack/2024a opencv/4.10.0
python --version
```

Expect Python 3.10.13. Create the environment once and activate it.
For later terminal sessions repeat the module loads and activation.

```bash
if [ ! -d .venv310 ]; then
    python -m venv .venv310
fi
source .venv310/bin/activate
python -c 'import sys, numpy, cv2, ipykernel; print(sys.executable, numpy.__version__, cv2.__version__)'
```

Confirm the path ends in `.venv310/bin/python` and the module versions are
NumPy 1.26.4 and OpenCV 4.10.0. Stop if those checks fail.

### Install packages

For a fresh environment, use [requirements-cluster.txt](requirements-cluster.txt).
It already omits OpenCV and includes the three packages below. Install
their ACCRE builds first to keep PyTorch and Torchvision paired.

```bash
python -m pip install --no-index torch==2.6.0 torchvision==0.21.0 scikit-learn==1.5.2 &&
python -m pip install -r hpc_runs/requirements-cluster.txt &&
python -m pip check
```

This consolidates the original installation and later notebook fixes.
If your environment already works, skip installation. Check the imports
instead. A new cluster wheel build may differ from the saved session.

```bash
python -c 'import torch, torchvision, sklearn, polars, transformers, pydicom; print(torch.__version__, torchvision.__version__, sklearn.__version__)'
git rev-parse HEAD
```

Expected versions are 2.6.0, 0.21.0 and 1.5.2, possibly with local build
suffixes. The saved notebook also used Polars 0.15.9 and Transformers 4.57.0.

## Register the kernel

Run once from the checkout root with the modules and environment above
active. Repeat if the checkout moves. The notebook uses kernel ID
`echoprime310`. This updates that user's kernel entry so it launches
[start_kernel.sh](start_kernel.sh) from the new folder. The launcher loads
the modules and uses this checkout's Python. It does not require an
executable bit because Bash reads the file directly.

```bash
python - <<'PY'
import json
from pathlib import Path
from jupyter_core.paths import jupyter_data_dir

root = Path.cwd()
script = root / "hpc_runs" / "start_kernel.sh"
assert script.is_file() and (root / ".venv310/bin/python").is_file(), root
folder = Path(jupyter_data_dir()) / "kernels" / "echoprime310"
folder.mkdir(parents=True, exist_ok=True)
spec = {
    "argv": ["/bin/bash", "-l", str(script), "-f", "{connection_file}"],
    "display_name": "EchoPrime (Python 3.10)",
    "language": "python",
}
target = folder / "kernel.json"
target.write_text(json.dumps(spec, indent=2) + "\n", encoding="utf-8")
print(target)
PY
```

The environment and registration persist across jobs. Release a temporary
setup allocation with `exit` when finished. If you started a nested shell,
exit it first.

## GPU JupyterLab

Use **ACCRE JupyterLab** in the Visualization Portal. This requests a job
for the browser session. Skip the separate terminal allocation below.
Check your current permissions and shared quota on the gateway:

```bash
slurm_resources
qosstate dgx_iacc
sinfo -p interactive_gpu -o "%N %G %T"
```

The following resource combination worked with `salloc`. Use the matching
options in the portal where available. The exact portal fields that launched
the saved notebook were not recorded.

| Portal field | Selection |
| --- | --- |
| Number of hours | 1 |
| ACCRE Slurm Account | `accre_dgx_iacc` |
| Partition | `interactive_gpu` |
| QOS | `dgx_iacc` |
| GPU | 1 × DGX A100 40GB, Slurm type `nvidia_a100-sxm4-40gb` |
| CPU cores / system RAM | 4 / 64 GB |
| CPU architecture | Any |
| Working Directory | `/data/l2_bioinfo1/liq17/Future/EchoPrime_LQ` |
| JupyterLab Module Bundle | Start with the portal default, previously `ACCREJupyterLab/2025a` |
| Other Python Packages / Python Requirements Text File | Leave both blank |
| Advanced Options / Virtual Environment | Leave unchecked. The custom kernel loads the modules and environment. |

Click **Launch**, wait for **Running**, then **Connect to JupyterLab**.
Open `EchoPrimeDemo.ipynb`. Choose **Kernel → Change Kernel → EchoPrime
(Python 3.10)**. Refresh the page if the kernel was just registered.

### Verify before inference

Run this in a notebook code cell. If CUDA is unavailable, check the allocation
and kernel before loading the model. The output should identify the project
interpreter and the GPU assigned to this job.

```python
import sys
from pathlib import Path
import torch, torchvision, sklearn, numpy, cv2, polars, transformers, pydicom
print(sys.executable, Path.cwd())
print(torch.__version__, torchvision.__version__, sklearn.__version__)
print(numpy.__version__, cv2.__version__, polars.__version__, transformers.__version__)
assert Path(sys.prefix).resolve() == Path(".venv310").resolve()
assert torch.cuda.is_available(), "Check GPU allocation and kernel"
print(torch.cuda.get_device_name(0))
from echo_prime import EchoPrime
```

Follow the [upstream download steps](../README.md) if the model files
are missing. Check `model_data/example_study/`, `model_data/weights/` and
both `candidate_embeddings_p1.pt` and `candidate_embeddings_p2.pt` under
`model_data/candidates_data/`. These files are outside Git.

Run the corresponding demo cells in order. Skip the notebook's package
installation cell if the imports already pass. If you install a missing
package with `%pip`, restart the kernel and rerun the checks.

```python
INPUT = "model_data/example_study"
ep = EchoPrime()
print(ep.device)
stack_of_videos = ep.process_dicoms(INPUT)
encoded_study = ep.encode_study(stack_of_videos, visualize=True)
ep.predict_metrics(encoded_study)
```

Save the notebook and end the portal session when finished to release the GPU.

## Terminal GPU allocation

For command-line work or testing Slurm settings separately, run on the gateway:

```bash
salloc --account=accre_dgx_iacc --partition=interactive_gpu --qos=dgx_iacc \
  --gres=gpu:nvidia_a100-sxm4-40gb:1 -N 1 -n 1 -c 4 --mem=64G -t 01:00:00
hostname
nvidia-smi
```

Run `srun --pty bash` if the allocation leaves you on the gateway. On the GPU
node, repeat the module loads and activation above, then test:

```bash
python -c 'import torch; print(torch.cuda.is_available(), torch.cuda.get_device_name(0))'
```

Exit the allocation when done. A terminal allocation cannot add a GPU to
an existing portal session.

## Troubleshooting notes

| Symptom | What helped |
| --- | --- |
| Invalid QOS or QOSGrpGRES | Check account, partition, QOS, exact GPU type and shared use. The legacy form failed. The debug A4000 QOS allowed only 30 minutes, below the legacy form's one-hour minimum. |
| Kernel fails after the folder rename | Sync the new files to ACCRE and repeat kernel registration. Check that the script uses Unix line endings. |
| Missing torch or cv2 | Check the interpreter and launcher. The portal's standalone virtual environment mode skips required modules. |
| NumPy crashes on import | Check the hostname. The failure on the gateway did not recur on the compute node. |
| OpenCV build fails | Python 3.12 hit an old NumPy build pin. Python 3.10 hit a LAPACK signature mismatch. Use the OpenCV module. |
| Polars requests Cargo or jsonpath_lib | The 0.15.14 source build failed even after loading Rust. The cluster wheel for 0.15.9 worked. |
| Transformers yanked-version warning | The upstream 4.57.0 pin installed and imported in the recorded run. Check availability before rebuilding. |

See [ACCRE Python guidance](https://help.accre.vanderbilt.edu/index.php?title=Python_on_the_ACCRE_cluster)
and [Slurm resource monitoring](https://help.accre.vanderbilt.edu/index.php?title=CommandsforJobMonitoring).
