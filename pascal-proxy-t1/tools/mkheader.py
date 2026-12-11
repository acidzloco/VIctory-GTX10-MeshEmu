# mkheader.py: turn a shader into the C header the proxy includes.
#
#   python tools/mkheader.py clampargs.hlsl clampargs.h kClampArgsCs --profile cs_6_0
#   python tools/mkheader.py something.dxil  something.h somethingBytes
#
# The generated headers are not tracked: they carry compiled bytecode, which the repository's asset
# policy refuses (and rightly so). Regenerate them locally before building the proxy.
#
# dxc is looked up on PATH first, then next to the shader (the game ships one in
# Larp\bin\meshemu\tools). Nothing here writes into the repository's tracked files.
import argparse
import os
import shutil
import subprocess
import sys

PER_LINE = 16


def find_dxc(src):
    """PATH, next to the shader, then the copies the game itself ships (the usual place on this rig)."""
    for candidate in (
        shutil.which("dxc"),
        os.path.join(os.path.dirname(os.path.abspath(src)), "dxc.exe"),
        os.environ.get("DXC"),
        r"C:\Users\acidz\Downloads\larp-v1.2.3-windows-FULL\Larp\bin\meshemu\tools\dxc.exe",
        os.path.join(os.path.dirname(os.path.abspath(src)), "..", "..", "Larp", "bin", "meshemu", "tools", "dxc.exe"),
    ):
        if candidate and os.path.exists(candidate):
            return candidate
    return None


def compile_hlsl(src, profile, entry, dst_dxil):
    dxc = find_dxc(src)
    if not dxc:
        sys.exit("dxc not found: pass --dxc, set DXC, or put dxc.exe on PATH")
    cmd = [dxc, "-T", profile, "-E", entry, "-O3", "-Fo", dst_dxil, src]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0 or not os.path.exists(dst_dxil):
        sys.exit("dxc failed: " + (r.stdout + r.stderr).strip()[-400:])
    return dst_dxil


def write_header(data, name, dst, note):
    lines = []
    for i in range(0, len(data), PER_LINE):
        chunk = ", ".join(f"0x{b:02x}" for b in data[i:i + PER_LINE])
        lines.append("    " + chunk + ",")
    text = (
        f"// {note}\n"
        "#pragma once\n"
        f"static const unsigned char {name}[{len(data)}] = {{\n"
        + "\n".join(lines) + "\n};\n"
    )
    with open(dst, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    return len(data)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("source", help=".hlsl to compile, or .dxil to embed as is")
    ap.add_argument("dest", help="header to write")
    ap.add_argument("array", help="name of the unsigned char array")
    ap.add_argument("--profile", default="cs_6_0")
    ap.add_argument("--entry", default="main")
    ap.add_argument("--dxc", help="path to dxc.exe (overrides the search)")
    args = ap.parse_args()

    if args.dxc:
        os.environ["DXC"] = args.dxc
    if args.source.lower().endswith(".hlsl"):
        stem = os.path.splitext(args.source)[0]
        dxil = compile_hlsl(args.source, args.profile, args.entry, stem + ".dxil")
        note = f"{os.path.basename(args.source)} compiled with dxc -T {args.profile} -E {args.entry} -O3"
    else:
        dxil = args.source
        note = f"{os.path.basename(args.source)} embedded as is"
    data = open(dxil, "rb").read()
    size = write_header(data, args.array, args.dest, note)
    print(f"{args.dest}: {args.array}[{size}] from {os.path.basename(dxil)}")


if __name__ == "__main__":
    main()
