#!/usr/bin/env python3
"""Dump actor placements for every sublevel from the decomp's level sources.

Usage: extract_placements.py <decomp root> [ACTOR_NAME ...]
Prints: sublevel, star filter, actor, param, x, y, z, y rotation (as JSON lines)
"""
import json, re, sys
from pathlib import Path

root = Path(sys.argv[1]); want = set(sys.argv[2:])
lo = (root/'src/game/stages/LevelObjects.cpp').read_text()
tab = [int(x, 16) for x in re.findall(r'0x[0-9a-f]+', re.search(r'sObjToActorIdTable\[\] = \{(.*?)\}', lo, re.S)[1])]
names = {}
for l in (root/'symbols/actor_debug_names.tsv').read_text().splitlines():
    p = l.split('\t')
    if p[0].isdigit(): names[int(p[0])] = p[1]
def ints(s): return [int(x, 0) for x in re.findall(r'-?0x[0-9a-fA-F]+|-?\b\d+\b', re.sub(r'\(s16\)|\(s8\)|data_ov\w+', '', s))]
def s16(v): return v - 65536 if v > 32767 else v
for sub in range(52):
    t = (root/f'src/game/stages/d_s_map_ov{sub+8:03d}.c').read_text()
    defs = {m[2]: (m[1], m[3]) for m in re.finditer(r'^(?:\w+ )*?(\w+) (data_ov\w+)(?:\[\d*\])? = (\{.*?\});', t, re.M | re.S)}
    for nm, (ty, body) in defs.items():
        if ty != 'ObjSubTable': continue
        for m in re.finditer(r'\{\s*(0x\w+|\d+),\s*(0x\w+|\d+),\s*\{[^}]*\},\s*(?:\([^)]*\)\s*)?&?(\w+)', body):
            cs, cnt, ref = int(m[1], 0), int(m[2], 0), m[3]
            cat, star = cs & 31, cs >> 5
            if ref not in defs or cat not in (0, 5, 9, 10): continue
            ety, eb = defs[ref]; v = ints(eb)
            n = {0: 8, 5: 4, 9: 6, 10: 9}[cat]
            for i in range(0, len(v) - n + 1, n):
                e = v[i:i+n]
                if cat == 0: a, par, pos = tab[e[0]], e[7], e[1:4]
                elif cat == 5:
                    if e[0] & 511 == 511: continue
                    a, par, pos = tab[e[0] & 511], e[0] >> 9, e[1:4]
                elif cat == 9: a, par, pos = -9, (e[5] & 31) << 16 | e[4], e[0:3]
                else: a, par, pos = -10, int.from_bytes(bytes(e[5:9]), 'big'), e[0:3]
                name = {-9: 'DOORENTRY', -10: 'EXIT'}.get(a) or names.get(a, hex(a))
                if want and name not in want: continue
                print(json.dumps([sub, star, name, par, *map(s16, pos), s16(e[5]) if cat == 0 else 0]))
