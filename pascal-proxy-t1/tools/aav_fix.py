# aav_fix.py: remove dx.op.attributeAtVertex from a pixel shader by rewriting it as dx.op.loadInput,
# then assemble and sign the result with Microsoft's validator.
#
#   python -I aav_fix.py <in.dxil> <out.dxil>
#
# Why: the title's pixel shaders that read an attribute per vertex use opcode 137. LARP strips the
# Barycentrics flag so Pascal accepts the pipeline (dxil.dll itself reports "Flags declared=1075314704,
# actual=1079509008" on the original container), but GP102 has no per-vertex attribute fetch, so the first
# draw reads address 0 and the device is removed. The shader already recomputes the interpolation from
# SV_Barycentrics, so reading the (constant) input instead is the same arithmetic with every per-vertex
# term multiplied by zero.
#
# Exit codes: 0 ok (or nothing to do), 1 failure (caller should use the original shader).
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DXC = os.path.join(HERE, "dxc.exe")
DXASM = os.path.join(HERE, "dxasm_noatl.exe")

# call <ty> @dx.op.attributeAtVertex.<sfx>(i32 137, i32 sig, i32 row, i8 col, i8 vertex)
CALL = re.compile(
    r"call (\S+) @dx\.op\.attributeAtVertex\.(\w+)\(i32 137, i32 (\d+), i32 (\d+), i8 (\d+), i8 (\d+)\)")
DECL = re.compile(r"^declare .*@dx\.op\.attributeAtVertex\.\w+\(.*$", re.M)


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def main(argv):
    if len(argv) != 3:
        sys.stderr.write("usage: aav_fix.py <in.dxil> <out.dxil>\n")
        return 2
    src, dst = argv[1], argv[2]
    # No cheap pre-check: the container's bitcode carries no plain ASCII (measured: zero occurrences of
    # "dx.op." or "attributeAtVertex" in a dumped PS), so the caller decides by shader id instead.

    ll = dst + ".aav.ll"
    r = run([DXC, "-dumpbin", src, "-Fc", ll])
    if r.returncode != 0 or not os.path.exists(ll):
        sys.stderr.write("dumpbin failed: " + (r.stdout + r.stderr)[-400:] + "\n")
        return 1
    text = open(ll, encoding="utf-8", errors="replace").read()

    def to_load(m):
        ty, sfx, sig, row, col, vertex = m.groups()
        return f"call {ty} @dx.op.loadInput.{sfx}(i32 4, i32 {sig}, i32 {row}, i8 {col}, i32 undef)"

    text, n = CALL.subn(to_load, text)
    if not n:
        os.remove(ll)
        sys.stderr.write("attributeAtVertex present but no call matched\n")
        return 1

    # The declaration of the removed intrinsic must go (the validator refuses unused dx.op declares), and the
    # matching loadInput declaration must exist for its result type.
    decls = {}
    for line in DECL.findall(text):
        m = re.match(r"declare (\S+) @dx\.op\.attributeAtVertex\.(\w+)\((.*?)\)(.*)$", line.strip())
        if m:
            decls[m.group(2)] = (m.group(1), m.group(3), m.group(4))
    text = DECL.sub("", text)
    for sfx, (ret, args, attrs) in decls.items():
        if not re.search(rf"^declare .*@dx\.op\.loadInput\.{sfx}\(", text, re.M):
            new_args = args.replace("i8, i8", "i8, i32")
            text += f"declare {ret} @dx.op.loadInput.{sfx}({new_args}){attrs}\n"

    open(ll, "w", encoding="utf-8", newline="").write(text)
    r = run([DXASM, ll, dst + ".tmp"])
    if r.returncode != 0 or not os.path.exists(dst + ".tmp"):
        os.remove(ll)
        sys.stderr.write("assemble failed: " + (r.stdout + r.stderr).strip()[-400:] + "\n")
        return 1
    os.replace(dst + ".tmp", dst)
    os.remove(ll)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
