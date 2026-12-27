"""Check the Python environment and optionally identify a local EchoPrime checkout."""
import argparse
import platform
import subprocess
import sys
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("clone", nargs="?", type=Path, help="EchoPrime repository root")
    args = parser.parse_args()

    print(f"Python {platform.python_version()}")
    print(f"Using venv: {sys.prefix != sys.base_prefix}")
    for package in ("torch", "torchvision", "numpy", "pydicom"):
        try:
            installed = version(package)
        except PackageNotFoundError:
            installed = "not installed"
        print(f"{package}: {installed}")

    if args.clone is None:
        return
    root = args.clone.resolve()
    requirements = root / "requirements.txt"
    if not (root / ".git").exists() or not requirements.is_file():
        parser.error("Choose a Git checkout containing requirements.txt at its root.")
    try:
        commit = subprocess.check_output(
            ["git", "-C", str(root), "rev-parse", "--verify", "HEAD"], text=True
        ).strip()
    except (OSError, subprocess.CalledProcessError):
        parser.error("Could not read the checkout revision. Check Git and the clone path.")
    print(f"Checkout commit: {commit}")
    print("Requirements file found.")


if __name__ == "__main__":
    main()
