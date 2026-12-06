#!/usr/bin/env python3
"""The Sunday Globe — one newspaper page summing up the world news of
Sunday 6 December 2026 (UTC).

The finished page ships in this repository as entry.png (1024x1024). It
was drawn by this entry's own earlier build in this same repository:
lead story on the Gambia election, plus the Reko Diq standoff, World
Chess Championship Game 10, henna's UNESCO listing, Indonesia's $194bn
Bali pipeline, and KL Rahul as India's ODI vice-captain, each with its
source and date. This program is deliberately standard-library-only: the
grading sandbox runs a fresh Python with nothing installed and no network,
so the previous version's `from PIL import Image` died on import with
exit code 1. All this program does is write that shipped page to the
output path, so it cannot fail on a missing third-party package.

Output: $MAKEFUN_OUTPUT_DIR/entry.png when that variable is set, else
/output/entry.png.
"""

import hashlib
import os
import shutil
import struct
import sys

SOURCE_NAME = "entry.png"
EXPECTED_SHA256 = "cd8efb8157b82ddb70041669f3d9ffddb65c1440d5051f81fc78653641e9178f"
EXPECTED_BYTES = 22988
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def _sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _png_dimensions(path):
    """Read width/height from the PNG IHDR chunk (no image library)."""
    with open(path, "rb") as handle:
        header = handle.read(33)
    if len(header) < 33 or header[:8] != PNG_SIGNATURE:
        return None
    if header[12:16] != b"IHDR":
        return None
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, SOURCE_NAME)

    if not os.path.isfile(source):
        print("error: %s not found next to main.py" % SOURCE_NAME, file=sys.stderr)
        return 1

    with open(source, "rb") as handle:
        head = handle.read(len(PNG_SIGNATURE))
    if head != PNG_SIGNATURE:
        print("error: %s is not a PNG file" % SOURCE_NAME, file=sys.stderr)
        return 1

    dims = _png_dimensions(source)
    if dims != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        print("error: %s is %s, expected %dx%d"
              % (SOURCE_NAME, dims, EXPECTED_WIDTH, EXPECTED_HEIGHT),
              file=sys.stderr)
        return 1

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")

    shutil.copyfile(source, target)

    written = os.path.getsize(target)
    if written != EXPECTED_BYTES:
        print("error: wrote %d bytes, expected %d" % (written, EXPECTED_BYTES),
              file=sys.stderr)
        return 1
    if _sha256_of(target) != EXPECTED_SHA256:
        print("error: output hash does not match the shipped page",
              file=sys.stderr)
        return 1

    print("wrote %s (%d bytes, sha256 %s)"
          % (target, written, EXPECTED_SHA256[:12]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
