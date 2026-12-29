"""Coding baseline: the monthly notebook re-run.

Runs every notebook under notebooks/ from scratch into a temporary folder and reports which
ones fail. The committed notebooks are never changed. Notebooks that can't be re-run (they
need local-only data, train for hours, or need the GPU) are listed in pyproject.toml with a
reason, and are skipped and reported as skipped, not as failures:

    [tool.intellidec.baseline]
    no_rerun = [
        "notebooks/03_train_full_model.ipynb",   # trains for about 4 hours on the GPU
    ]

Usage: python rerun_notebooks.py            (exit code 1 if any notebook failed)
"""

import sys
import tempfile
import tomllib
from pathlib import Path

import nbformat
from nbclient import NotebookClient

TIMEOUT_SECONDS = 1800  # per cell


def skipped():
    path = Path("pyproject.toml")
    if not path.is_file():
        return set()
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    listed = data.get("tool", {}).get("intellidec", {}).get("baseline", {}).get("no_rerun", [])
    return {Path(p).as_posix() for p in listed}


def main():
    skip = skipped()
    failed, ran, passed_over = [], 0, []
    with tempfile.TemporaryDirectory() as tmp:
        for nb_path in sorted(Path("notebooks").glob("**/*.ipynb")):
            if ".ipynb_checkpoints" in nb_path.parts:
                continue
            if nb_path.as_posix() in skip:
                passed_over.append(nb_path.as_posix())
                continue
            nb = nbformat.read(nb_path, as_version=4)
            try:
                NotebookClient(
                    nb, timeout=TIMEOUT_SECONDS, resources={"metadata": {"path": str(nb_path.parent)}}
                ).execute()
                nbformat.write(nb, Path(tmp) / nb_path.name)
                ran += 1
            except Exception as err:  # noqa: BLE001 - report every failing notebook, then carry on
                what = f"{getattr(err, 'ename', type(err).__name__)}: {getattr(err, 'evalue', '') or str(err).splitlines()[0]}"
                failed.append(f"{nb_path.as_posix()}: {what[:200]}")
    print(f"rerun_notebooks: {ran} ran cleanly, {len(failed)} failed, {len(passed_over)} skipped (no_rerun)")
    for line in failed:
        print("  FAILED", line)
    for line in passed_over:
        print("  skipped", line)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
