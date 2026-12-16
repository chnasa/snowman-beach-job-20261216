"""Snowman on His First Beach Job: The Melting Ice Cream Seller.

Entry for the make.fun picture bounty: one original square picture,
1024x1024, of a snowman proudly selling ice cream on a sunny beach
while bravely pretending he is not melting into a puddle.

The picture ships in this repository as ``snowman.png`` (an original
AI-generated illustration, quantized to 256 colours so it stays well
under the 1 MiB gate). This program is the deterministic carrier the
grader runs: it validates the shipped PNG and copies it, byte for
byte, to ``/output/entry.png``. No network, no randomness, no clock:
two runs on the same commit always produce the identical file.
"""

import os
import struct
import sys
from pathlib import Path

# The bounty asks for exactly one square picture at 1024x1024 pixels.
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024

# The sealed picture gate accepts at most 1 MiB; stay comfortably under.
MAX_BYTES = 1024 * 1024

ASSET_NAME = "snowman.png"
ENTRY_NAME = "entry.png"
DEFAULT_OUTPUT_DIR = "/output"
OUTPUT_DIR_ENV = "OUTPUT_DIR"

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
PNG_IEND = b"\x00\x00\x00\x00IEND\xaeB`\x82"


def asset_path() -> Path:
    """Locate the shipped picture next to this file, wherever CWD is."""
    return Path(__file__).resolve().parent / ASSET_NAME


def output_path() -> Path:
    """Where the grader expects the entry picture."""
    base = os.environ.get(OUTPUT_DIR_ENV) or DEFAULT_OUTPUT_DIR
    return Path(base) / ENTRY_NAME


def validate_png(data: bytes) -> None:
    """Fail loudly rather than hand the judge a broken picture.

    Checks the PNG signature, the IHDR dimensions (exactly 1024x1024,
    as the bounty requires), the terminating IEND chunk, and the
    1 MiB size gate. Pure stdlib: the grader sandbox needs no imaging
    library just to copy a file it can already trust.
    """
    if len(data) > MAX_BYTES:
        raise ValueError(f"picture is {len(data)} bytes, over the 1 MiB gate")
    if not data.startswith(PNG_SIGNATURE):
        raise ValueError("picture does not start with the PNG signature")
    if data[12:16] != b"IHDR":
        raise ValueError("first PNG chunk is not IHDR")
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise ValueError(
            f"picture is {width}x{height}, bounty requires "
            f"{EXPECTED_WIDTH}x{EXPECTED_HEIGHT}"
        )
    if not data.endswith(PNG_IEND):
        raise ValueError("picture does not end with the PNG IEND chunk")


def write_entry(data: bytes, target: Path) -> None:
    """Write the entry picture, replacing any stale file from a prior run."""
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_suffix(".png.tmp")
    tmp.write_bytes(data)
    os.chmod(tmp, 0o644)
    os.replace(tmp, target)


def main() -> int:
    source = asset_path()
    data = source.read_bytes()
    validate_png(data)
    target = output_path()
    write_entry(data, target)
    print(
        f"wrote {target} ({len(data)} bytes, "
        f"{EXPECTED_WIDTH}x{EXPECTED_HEIGHT})"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
