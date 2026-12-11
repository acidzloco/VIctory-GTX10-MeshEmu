# extract-nullvs.py: rebuild nullvs.h from a d3d12.dll you already have.
#
#   python tools/extract-nullvs.py <path to meshemu's d3d12.dll> [out.h]
#
# nullvs.h holds 2,668 bytes of the upstream meshemu proxy's placeholder vertex shader, taken from
# offset 0x34020 of its d3d12.dll. Those bytes are somebody else's compiled code, so they are NOT in
# this repository: the asset policy refuses compiled shader blobs, and shipping them would redistribute
# a binary we did not write. Run this once against your own copy before building the proxy.
#
# The header it writes matches what proxy.cpp includes: static const unsigned char kNullVs[2668].
#
# The offset belongs to one specific build of the upstream proxy: if your d3d12.dll has no DXBC there, cut
# the block out yourself and feed it to tools/mkheader.py, which writes the same shape of header.
import os
import sys

OFFSET = 0x34020
SIZE = 2668
MAGIC = b"DXBC"
PER_LINE = 16


def main(argv):
    if len(argv) not in (2, 3):
        sys.exit("usage: extract-nullvs.py <d3d12.dll> [out.h]")
    dll = argv[1]
    out = argv[2] if len(argv) == 3 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "nullvs.h")
    with open(dll, "rb") as f:
        f.seek(OFFSET)
        data = f.read(SIZE)
    if len(data) != SIZE:
        sys.exit(f"{dll}: short read at 0x{OFFSET:x} (got {len(data)} of {SIZE})")
    if data[:4] != MAGIC:
        # The offset is a property of the build the header was taken from, not of meshemu as a whole:
        # every rebuild moves it. Say so instead of guessing at another address.
        sys.exit(
            f"{dll}: no DXBC at 0x{OFFSET:x} (found {data[:4]!r}). The placeholder VS sits at a fixed "
            "offset only within one build of the upstream proxy; for a different build, find the 2,668-byte "
            "block yourself and pass it as a .dxil to tools/mkheader.py instead."
        )
    lines = ["    " + ", ".join(f"0x{b:02x}" for b in data[i:i + PER_LINE]) + "," for i in range(0, SIZE, PER_LINE)]
    text = (
        f"// Extracted from the upstream meshemu d3d12.dll (offset 0x{OFFSET:x}, {SIZE} bytes): the placeholder VS.\n"
        "#pragma once\n"
        f"static const unsigned char kNullVs[{SIZE}] = {{\n" + "\n".join(lines) + "\n};\n"
    )
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print(f"{out}: kNullVs[{SIZE}] from {dll}")


if __name__ == "__main__":
    main(sys.argv)
