"""Coding baseline: the pre-commit notebook check.

Every notebook being committed was run top to bottom without errors: its code cells'
execution counts run 1, 2, 3 ... in order (so it was run from a fresh kernel) and no output
is an error. It reads the files and runs nothing, so it takes a fraction of a second.
Usage (pre-commit passes the changed files): python check_notebooks_ran.py a.ipynb b.ipynb
"""

import sys

import nbformat


def problems(path):
    nb = nbformat.read(path, as_version=4)
    code = [c for c in nb.cells if c.cell_type == "code" and c.source.strip()]
    counts = [c.get("execution_count") for c in code]
    found = []
    if code and counts != list(range(1, len(code) + 1)):
        found.append(f"not run top to bottom in a fresh kernel (execution counts {counts})")
    errors = [o.get("ename") for c in code for o in c.get("outputs", []) if o.get("output_type") == "error"]
    if errors:
        found.append(f"error outputs: {errors}")
    return found


def main(paths):
    failed = False
    for path in paths:
        for p in problems(path):
            print(f"{path}: {p}")
            failed = True
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
