#!/usr/bin/env python3
"""Entry point for news-image-20261127 (stdlib only, no network, no PIL).

Copies the pre-rendered entry.png from this repository to the output
directory the grader provides via MAKEFUN_OUTPUT_DIR. Before copying it
verifies the PNG signature, the competition size limits, the image
dimensions, and the exact sha256 of the bundled image, so a corrupt or
swapped file can never be submitted silently.
"""
import hashlib
import os
import sys

MAX_BYTES = 1048576
MAX_DIMENSION = 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
EXPECTED_SHA256 = "9d096c6e2b3419595ff99227117ad86434f7942370efa31819b67437eae97c4d"
EXPECTED_BYTES = 194351


def fail(message):
    print("main.py: " + message, file=sys.stderr)
    return 1


def main():
    repo_dir = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(repo_dir, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        return fail("MAKEFUN_OUTPUT_DIR is not set")
    if not os.path.isfile(source):
        return fail("entry.png not found next to main.py")

    with open(source, "rb") as handle:
        data = handle.read()

    if data[:8] != PNG_SIGNATURE:
        return fail("entry.png is not a valid PNG (bad signature)")
    if len(data) == 0 or len(data) > MAX_BYTES:
        return fail("entry.png is %d bytes, limit is %d" % (len(data), MAX_BYTES))
    if len(data) != EXPECTED_BYTES:
        return fail("entry.png is %d bytes, expected %d"
                    % (len(data), EXPECTED_BYTES))

    width = int.from_bytes(data[16:20], "big")
    height = int.from_bytes(data[20:24], "big")
    if width <= 0 or height <= 0 or width > MAX_DIMENSION or height > MAX_DIMENSION:
        return fail("entry.png is %dx%d, limit is %dx%d"
                    % (width, height, MAX_DIMENSION, MAX_DIMENSION))

    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECTED_SHA256:
        return fail("entry.png sha256 mismatch: got %s, expected %s"
                    % (digest, EXPECTED_SHA256))
    print("main.py: entry.png %dx%d, %d bytes, sha256 %s (verified)"
          % (width, height, len(data), digest))

    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    with open(target, "wb") as handle:
        handle.write(data)
    print("main.py: wrote " + target)
    return 0


if __name__ == "__main__":
    sys.exit(main())
