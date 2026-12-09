#!/usr/bin/env python3
"""Export one sublevel's collision, entrances and targets as text for reach.cpp.

Usage: export.py <decomp root> <extracted files/data dir> <sublevel> [--objects]
--objects also places the collision meshes of platforms/lifts at their spawn position.
"""
import json, re, struct, subprocess, sys
from pathlib import Path

root, data, sub = Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3])
objects = "--objects" in sys.argv
BAD = {1, 4, 5, 8, 9, 19}                      # lava, death planes, deadly quicksand
NOT_SOLID_YET = {"STAR_SWITCH", "PILE"}
TARGETS = {"STAR", "STARBASE", "STAR_SWITCH", "SILVER_STAR", "RED_COIN", "RED_BOMBHEI", "CANNON", "HATENA_BLOCK", "ITEM_BLOCK",
           "SECRET_COIN", "BLK_SKINOKO_TAG", "BLK_OKINOKO_TAG", "ONEUPKINOKO", "BLK_SLVSTAR_TAG", "OBJ_MARIO_CAP", "BAR", "TREE",
           "RACE_FLAG", "BOMBKING", "STAR_CREATE", "EXIT", "DOORENTRY", "PATH_LIFT", "TORNADO", "BC_SWITCH", "HANSWITCH"}


def lz(b):
    if b[:4] == b"LZ77":
        b = b[4:]
    if b[0] != 0x10:
        return b
    n, out, i = b[1] | b[2] << 8 | b[3] << 16, bytearray(), 4
    while len(out) < n:
        f = b[i]; i += 1
        for k in range(8):
            if len(out) >= n:
                break
            if f >> 7 - k & 1:
                c, d = (b[i] >> 4) + 3, ((b[i] & 15) << 8 | b[i + 1]) + 1; i += 2
                for _ in range(c):
                    out.append(out[-d])
            else:
                out.append(b[i]); i += 1
    return bytes(out)


def tris(path):
    b = lz(path.read_bytes())
    po, no, to, oo = struct.unpack_from("<4I", b)
    to += 0x10                                  # the prism table is 1-based
    v = lambda o, i: [x / 64 for x in struct.unpack_from("<3i", b, o + 12 * i)]
    n = lambda i: [x / 1024 for x in struct.unpack_from("<3h", b, no + 6 * i)]
    cr = lambda a, c: [a[1]*c[2]-a[2]*c[1], a[2]*c[0]-a[0]*c[2], a[0]*c[1]-a[1]*c[0]]
    dt = lambda a, c: sum(x * y for x, y in zip(a, c))
    for o in range(to, oo - 15, 16):
        l, p, f, e1, e2, e3, at = struct.unpack_from("<i6H", b, o)
        l /= 65536
        P, F, A, B, C = v(po, p), n(f), n(e1), n(e2), n(e3)
        ca, cb = cr(A, F), cr(B, F)
        if abs(dt(ca, C)) < 1e-4 or abs(dt(cb, C)) < 1e-4:
            continue
        q = [P[k] + cb[k] * l / dt(cb, C) for k in range(3)]
        r = [P[k] + ca[k] * l / dt(ca, C) for k in range(3)]
        yield P, q, r, F, at


src = (root / f"src/game/stages/d_s_map_ov{sub + 8:03d}.c").read_text()
m = re.search(r"LevelRec \w+ = \{[^;]*?&(\w+),[^;]*?&\w+(?:\[0\])?,\s*(0x\w+),\s*(0x\w+),", src)
clps = [int(x, 16) for x in re.findall(r"\{(0x\w{8}), 0x\w{8}\}", re.search(rf"^CLPS_Block\w* {m[1]} = (.*?);", src, re.M | re.S)[1])]
files = re.findall(r'^\s+"(.*?)",', (root / "src/runtime/filesystem/InitializeAssetHandleTable.c").read_text(), re.M)
kcl = files[int(m[3], 16)]
print("#", sub, kcl, file=sys.stderr)


def emit(t, w):
    P, q, r, F, _ = t
    print("T", *(f"{x:.1f}" for x in (*P, *q, *r)), *(f"{x:.4f}" for x in F), w >> 12 & 7, int((w >> 19 & 31) in BAD), w >> 5 & 1)


for t in tris(data.parent / kcl):
    w = clps[t[4]] if t[4] < len(clps) else 0xfc0
    if not w >> 26 & 1:                         # camera-only
        emit(t, w)
pl = [json.loads(l) for l in subprocess.run([sys.executable, str(Path(__file__).parents[1] / "extract_placements.py"), str(root)],
                                            capture_output=True, text=True, check=True).stdout.splitlines()]
meshes = {re.sub("[_]|obj", "", p.stem.lower()): p for d in ("normal_obj", "special_obj") for p in (data / d).rglob("*.kcl")}
for s, star, name, par, x, y, z, *ang in pl:
    if s != sub:
        continue
    if name in TARGETS:
        print("G", x, y, z, f"{name}/{par:x}/s{star}")
    mesh = meshes.get(re.sub("[_]|obj", "", name.lower()))
    if objects and mesh and name not in NOT_SOLID_YET:
        import math
        a = (ang[0] if ang else 0) * math.pi / 32768
        c, sn = math.cos(a), math.sin(a)
        rot = lambda v, k=1.0, o=(0, 0, 0): [(v[0]*c + v[2]*sn)*k + o[0], v[1]*k + o[1], (-v[0]*sn + v[2]*c)*k + o[2]]
        for P, q, r, F, _ in tris(mesh):
            emit((*(rot(u, .1, (x, y, z)) for u in (P, q, r)), rot(F), 0), 0)
defs = {n: b for n, b in re.findall(r"^StandardEntry (data_ov\w+)\[\d*\] = (\{.*?\});", src, re.M | re.S)}
for cs, cnt, ref in re.findall(r"\{\s*(0x\w+),\s*(0x\w+),\s*\{[^}]*\},\s*(?:\([^)]*\)\s*)?&?(\w+)", src):
    if int(cs, 16) & 31 == 1 and ref in defs:
        v = [int(i, 0) for i in re.findall(r"-?0x[0-9a-fA-F]+", re.sub(r"\(s16\)|data_ov\w+", "", defs[ref]))]
        for i in range(0, len(v) - 7, 8):
            print("E", *((k + 32768) % 65536 - 32768 for k in v[i+1:i+4]))
