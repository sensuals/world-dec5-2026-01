#!/usr/bin/env python3
"""Entry program for make.fun news-image-20261205.

Copies the repository-held broadsheet image to the output directory and
verifies the competition gate locally: a whole PNG, at most 1 MiB, at most
1024x1024 pixels. Standard library only, no network.
"""
import os
import shutil
import struct
import sys
from pathlib import Path

MAX_BYTES = 1048576
MAX_DIM = 1024


def png_dimensions(data):
    if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    if data[12:16] != b"IHDR":
        return None
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def main():
    here = Path(__file__).resolve().parent
    source = here / "entry.png"
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    data = source.read_bytes()
    if len(data) > MAX_BYTES:
        sys.exit(f"entry.png is {len(data)} bytes, over the 1 MiB gate")
    dims = png_dimensions(data)
    if dims is None:
        sys.exit("entry.png is not a whole PNG")
    width, height = dims
    if width > MAX_DIM or height > MAX_DIM:
        sys.exit(f"entry.png is {width}x{height}, over the 1024 gate")
    target = out_dir / "entry.png"
    shutil.copyfile(source, target)
    print(f"wrote {target} ({len(data)} bytes, {width}x{height})")


if __name__ == "__main__":
    main()
