#!/usr/bin/env python3
"""Fail if the APK has no launcher icon, or if the icon XML (adaptive-icon) points at
framework resources/attributes (package 0x01), e.g. Samsung-only @android:drawable/sem_*.
usage: icon_check.py APK BADGING.txt"""
import sys, re, struct, zipfile
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from axml_patch import parse_strings

def framework_refs(b):
    strings, p = parse_strings(b, 8)
    if struct.unpack_from('<H', b, p)[0] == 0x0180: p += struct.unpack_from('<I', b, p + 4)[0]
    out = []
    while p < len(b):
        t, h, sz = struct.unpack_from('<HHI', b, p)
        if t == 0x0102:
            name = strings[struct.unpack_from('<I', b, p + 20)[0]]
            ao, asz, ac = struct.unpack_from('<HHH', b, p + 24)
            for i in range(ac):
                a = p + 16 + ao + i * asz
                vt, vd = b[a + 15], struct.unpack_from('<I', b, a + 16)[0]
                if vt in (0x01, 0x02, 0x07, 0x08) and (vd >> 24) == 0x01:
                    out.append('%s attr=%s -> 0x%08x' % (name, strings[struct.unpack_from('<I', b, a + 4)[0]], vd))
        p += sz
    return out

apk, badging = sys.argv[1:3]
icons = sorted(set(re.findall(r"^application-icon-\d+:'([^']+)'", open(badging).read(), re.M)))
if not icons:
    sys.exit('ERROR: no application-icon in badging (launcher would show a blank icon)')
z = zipfile.ZipFile(apk); bad = []
for f in icons:
    d = z.read(f)
    if f.endswith('.xml') and d[:2] == b'\x03\x00':
        refs = framework_refs(d); bad += ['%s: %s' % (f, r) for r in refs]
    print('icon %s (%d bytes)' % (f, len(d)))
if bad:
    print('\n'.join(bad)); sys.exit('ERROR: icon references framework resources')
print('icon OK: no framework references')
