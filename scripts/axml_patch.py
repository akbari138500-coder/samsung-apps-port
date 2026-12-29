#!/usr/bin/env python3
"""In-place patcher for a compiled (binary XML) AndroidManifest.xml.

Usage: axml_patch.py IN OUT --lib-optional NAME [--lib-optional NAME ...]
Sets android:required="false" on <uses-library android:name=NAME>.
Only rewrites the 4-byte value of an existing boolean attribute, so the
file size and every offset stay unchanged; resources are not rebuilt.
"""
import struct, sys, argparse

ATTR_NAME = 0x01010003      # android:name
ATTR_REQUIRED = 0x0101028e  # android:required

def parse_strings(b, off):
    typ, hsz, size = struct.unpack_from('<HHI', b, off)
    assert typ == 0x0001
    cnt, scnt, flags, sstart, _ = struct.unpack_from('<IIIII', b, off + 8)
    utf8 = flags & 0x100
    offs = struct.unpack_from('<%dI' % cnt, b, off + hsz)
    out = []
    for o in offs:
        p = off + sstart + o
        if utf8:
            n = b[p]; p += 2 if n & 0x80 else 1
            n = b[p]
            if n & 0x80: n = ((n & 0x7f) << 8) | b[p + 1]; p += 2
            else: p += 1
            out.append(b[p:p + n].decode('utf8', 'replace'))
        else:
            n = struct.unpack_from('<H', b, p)[0]; p += 2
            if n & 0x8000: n = ((n & 0x7fff) << 16) | struct.unpack_from('<H', b, p)[0]; p += 2
            out.append(b[p:p + 2 * n].decode('utf-16le', 'replace'))
    return out, off + size

def patch(data, libs):
    b = bytearray(data)
    assert struct.unpack_from('<H', b, 0)[0] == 0x0003, 'not binary xml'
    strings, p = parse_strings(b, 8)
    resmap = []
    if struct.unpack_from('<H', b, p)[0] == 0x0180:
        _, hsz, sz = struct.unpack_from('<HHI', b, p)
        resmap = list(struct.unpack_from('<%dI' % ((sz - hsz) // 4), b, p + hsz)); p += sz
    def resid(i): return resmap[i] if i < len(resmap) else None
    done = {}
    while p < len(b):
        typ, hsz, sz = struct.unpack_from('<HHI', b, p)
        if typ == 0x0102:  # start element
            ns, name, aoff, asz, acnt = struct.unpack_from('<IIHHH', b, p + 16)
            if strings[name] == 'uses-library':
                attrs = []
                for i in range(acnt):
                    a = p + 16 + aoff + i * asz
                    ans, aname, araw, vsz, _, vtyp, vdata = struct.unpack_from('<IIIHBBI', b, a)
                    attrs.append((a, aname, araw, vtyp, vdata))
                nm = None
                for a, aname, araw, vtyp, vdata in attrs:
                    if resid(aname) == ATTR_NAME or strings[aname] == 'name':
                        nm = strings[araw] if araw != 0xffffffff else strings[vdata]
                if nm in libs:
                    for a, aname, araw, vtyp, vdata in attrs:
                        if resid(aname) == ATTR_REQUIRED or strings[aname] == 'required':
                            assert vtyp == 0x12, 'required is not a boolean'
                            struct.pack_into('<I', b, a + 16, 0)  # false
                            if araw != 0xffffffff:
                                struct.pack_into('<I', b, a + 8, 0xffffffff)
                            done[nm] = vdata
        p += sz
    return bytes(b), done

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('inp'); ap.add_argument('out')
    ap.add_argument('--lib-optional', action='append', default=[])
    a = ap.parse_args()
    out, done = patch(open(a.inp, 'rb').read(), set(a.lib_optional))
    for n in a.lib_optional:
        print('uses-library %s: %s' % (n, 'was required=%s -> false' % bool(done[n]) if n in done else 'not present / no required attr'))
    open(a.out, 'wb').write(out)
