"""Grant demo entry point — runs the canonical 60-second demo.

Thin wrapper around ``demo/run_demo.py`` so the grant package is
self-contained. Run from the repository root::

    python grants/unitary_foundation/demo/run_demo.py
"""

import runpy
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "demo"))

if __name__ == "__main__":
    runpy.run_path(str(REPO / "demo" / "run_demo.py"), run_name="__main__")
