"""Coding baseline: the pre-push test check.

Runs the project's tests with pytest and stops the push if any fail. "No tests collected"
(pytest's exit code 5) counts as a pass, so a project that has no tests yet can still push;
adding tests is then its first task (Coding-Baseline.md, item 9).
Usage: python run_tests.py
"""

import subprocess
import sys

NO_TESTS_COLLECTED = 5


def main():
    code = subprocess.call([sys.executable, "-m", "pytest", "-q"])
    if code == NO_TESTS_COLLECTED:
        print("run_tests: no tests found; push allowed (adding tests is this project's first task)")
        return 0
    return code


if __name__ == "__main__":
    sys.exit(main())
