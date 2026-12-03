#!/usr/bin/env python3
"""Entrypoint for the news-image bounty (news-image-20261203).

Writes the finished picture, entry.png, to the output folder the grader
provides. The picture is drawn at build time by draw.py and shipped in this
repository, so this entrypoint only copies bytes: no network, no randomness,
and the same bytes on every run.
"""

import os
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
IMAGE_NAME = "entry.png"


def output_folder():
    """Where the grader wants the picture; /output unless overridden."""
    return Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))


def copy_entry():
    source = ROOT / IMAGE_NAME
    if not source.is_file():
        print(f"{IMAGE_NAME} is missing next to main.py", file=sys.stderr)
        return 1
    dest = output_folder() / IMAGE_NAME
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, dest)
    print(f"wrote {dest} ({dest.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(copy_entry())
