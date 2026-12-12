#!/usr/bin/env python3
"""Write link-only stand-ins for the head unit's libAppFramework.A.so and libCoreFramework.A.so.

A plugin links against the two framework libraries only so the linker records their DT_NEEDED names; at run
time iDrive (HmiMain) already has the real ones loaded and resolves every symbol from them. The stand-ins
export each symbol in framework-stub-symbols.txt with its type (and object size), so a plugin built against
them is byte-identical to one built against the real pair (checked on all CalgonDD v1.3.0 plugins). They
contain no BMW code. NEVER install them on a car.

usage: make_framework_stubs.py OUT_DIR       (writes OUT_DIR/libAppFramework.A.c and libCoreFramework.A.c)
"""
import os
import sys

here = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1]
os.makedirs(out, exist_ok=True)
libs = {}
for line in open(os.path.join(here, "framework-stub-symbols.txt"), encoding="utf-8"):
    if line.startswith("#") or not line.strip():
        continue
    lib, typ, size, name = line.split()
    libs.setdefault(lib, []).append((typ, int(size), name))
for lib, syms in libs.items():
    src = ["/* Link-only stand-in for %s (%d symbols). No BMW code. Never install on a car. */" % (lib, len(syms))]
    for i, (typ, size, name) in enumerate(syms):
        if typ == "OBJECT":
            src.append('char o%d[%d] __asm__("%s") = {0};' % (i, max(size, 4), name))
        else:
            src.append('void f%d(void) __asm__("%s");\nvoid f%d(void) {}' % (i, name, i))
    with open(os.path.join(out, lib[:-3] + ".c"), "w", newline="\n") as f:
        f.write("\n".join(src) + "\n")
    print("%s: %d symbols" % (lib, len(syms)))
