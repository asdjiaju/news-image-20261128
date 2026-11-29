#!/usr/bin/env python3
"""Entry point for the 28 November 2026 world-news image.

The finished front page is built by build_frontpage.py and stored in this
repository as entry.png. This program simply copies that image to the
output location make.fun expects, so the run is fully deterministic:
no network, no randomness, no clock reads, and two runs write identical
bytes.
"""

import os
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main() -> None:
    source = HERE / "entry.png"
    target = Path("/output") / "entry.png"
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)


if __name__ == "__main__":
    main()
