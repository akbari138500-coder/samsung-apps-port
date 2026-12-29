#!/usr/bin/env python3
"""In-place patcher for a compiled (binary XML) AndroidManifest.xml.

Usage: axml_patch.py IN OUT --lib-optional NAME [--lib-optional NAME ...]
Sets android:required="false" on <uses-library android:name=NAME>.
Only rewrites the 4-byte value of an existing boolean attribute, so the
file size and every offset stay unchanged; resources are not rebuilt.

  --app-icon 0x7fXXXXXX   add android:icon=@<id> to <application> when it has
                          none (Samsung's My Files ships without one: One UI's
                          launcher supplies it, AOSP launchers show a blank
                          icon). The id must be one of the APK's own resources.
                          This is the only edit that changes the file's layout:
                          the string pool is rebuilt with the "icon" attribute
                          name added to the resource-id map, and the attribute
                          is inserted in resource-id order.
"""
import struct, sys, argparse

ATTR_NAME = 0x01010003      # android:name
ATTR_REQUIRED = 0x0101028e  # android:required
ATTR_ICON = 0x01010002      # android:icon
ANDROID_NS = 'http://schemas.android.com/apk/res/android'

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

def _enc_pool(strings, utf8):
    data = bytearray(); offs = []
    for t in strings:
        offs.append(len(data))
        if utf8:
            e = t.encode('utf8'); n16 = len(t)
            for n in (n16, len(e)):
                if n > 0x7f: data += bytes([0x80 | (n >> 8), n & 0xff])
                else: data += bytes([n])
            data += e + b'\0'
        else:
            e = t.encode('utf-16le'); n = len(e) // 2
            if n > 0x7fff: data += struct.pack('<HH', 0x8000 | (n >> 16), n & 0xffff)
            else: data += struct.pack('<H', n)
            data += e + b'\0\0'
    while len(data) % 4: data += b'\0'
    return offs, bytes(data)

def add_app_icon(data, resid):
    b = bytes(data)
    assert struct.unpack_from('<H', b, 0)[0] == 0x0003, 'not binary xml'
    typ, hsz, size = struct.unpack_from('<HHI', b, 8)
    cnt, scnt, flags, sstart, stystart = struct.unpack_from('<IIIII', b, 16)
    assert scnt == 0 and stystart == 0, 'styled strings in manifest pool'
    strings, p = parse_strings(b, 8)
    _, rhsz, rsz = struct.unpack_from('<HHI', b, p); assert _ == 0x0180
    resmap = list(struct.unpack_from('<%dI' % ((rsz - rhsz) // 4), b, p + rhsz)); p += rsz
    nodes = bytearray(b[p:])
    # does <application> already have android:icon?  find it first
    def walk(nb):
        q = 0
        while q < len(nb):
            t, h, sz = struct.unpack_from('<HHI', nb, q); yield q, t, sz; q += sz
    app = None
    for q, t, sz in walk(nodes):
        if t == 0x0102:
            ns, name = struct.unpack_from('<II', nodes, q + 16)
            if strings[name] == 'application': app = q; break
    assert app is not None, 'no <application>'
    aoff, asz, acnt = struct.unpack_from('<HHH', nodes, app + 24)
    names = [struct.unpack_from('<I', nodes, app + 16 + aoff + i * asz + 4)[0] for i in range(acnt)]
    if any(n < len(resmap) and resmap[n] == ATTR_ICON for n in names):
        return data, False
    R = len(resmap); new = R  # new string index for "icon"
    shift = lambda i: i + 1 if (i != 0xffffffff and i >= new) else i
    for q, t, sz in walk(nodes):
        if t in (0x0100, 0x0101):           # namespace start/end: comment, prefix, uri
            for o in (12, 16, 20): struct.pack_into('<I', nodes, q + o, shift(struct.unpack_from('<I', nodes, q + o)[0]))
        elif t == 0x0102:
            for o in (12, 16, 20): struct.pack_into('<I', nodes, q + o, shift(struct.unpack_from('<I', nodes, q + o)[0]))
            ao, asz2, ac = struct.unpack_from('<HHH', nodes, q + 24)
            for i in range(ac):
                a = q + 16 + ao + i * asz2
                for o in (0, 4, 8): struct.pack_into('<I', nodes, a + o, shift(struct.unpack_from('<I', nodes, a + o)[0]))
                if nodes[a + 15] == 0x03:   # TYPE_STRING value
                    struct.pack_into('<I', nodes, a + 16, shift(struct.unpack_from('<I', nodes, a + 16)[0]))
        elif t == 0x0103:
            for o in (12, 16, 20): struct.pack_into('<I', nodes, q + o, shift(struct.unpack_from('<I', nodes, q + o)[0]))
        elif t == 0x0104:
            for o in (12, 16): struct.pack_into('<I', nodes, q + o, shift(struct.unpack_from('<I', nodes, q + o)[0]))
    strings2 = strings[:new] + ['icon'] + strings[new:]
    resmap2 = resmap + [ATTR_ICON]
    nsidx = strings2.index(ANDROID_NS)
    # insert the attribute into <application>, keeping resource-id order
    ao, asz2, ac = struct.unpack_from('<HHH', nodes, app + 24)
    pos = ac
    for i in range(ac):
        n = struct.unpack_from('<I', nodes, app + 16 + ao + i * asz2 + 4)[0]
        rid = resmap2[n] if n < len(resmap2) else 0xffffffff
        if rid > ATTR_ICON: pos = i; break
    attr = struct.pack('<IIIHBBI', nsidx, new, 0xffffffff, 8, 0, 0x01, resid)
    assert asz2 == 20
    ins = app + 16 + ao + pos * asz2
    nodes[ins:ins] = attr
    struct.pack_into('<I', nodes, app + 4, struct.unpack_from('<I', nodes, app + 4)[0] + 20)
    struct.pack_into('<H', nodes, app + 28, ac + 1)
    for o in (30, 32, 34):   # id/class/style attribute indexes (1-based, 0 = none)
        v = struct.unpack_from('<H', nodes, app + o)[0]
        if v and v - 1 >= pos: struct.pack_into('<H', nodes, app + o, v + 1)
    utf8 = flags & 0x100
    offs, sdata = _enc_pool(strings2, utf8)
    sh = 28; start = sh + 4 * len(offs)
    pool = struct.pack('<HHIIIIII', 0x0001, sh, start + len(sdata), len(offs), 0, flags, start, 0) + struct.pack('<%dI' % len(offs), *offs) + sdata
    rm = struct.pack('<HHI', 0x0180, 8, 8 + 4 * len(resmap2)) + struct.pack('<%dI' % len(resmap2), *resmap2)
    body = pool + rm + bytes(nodes)
    return struct.pack('<HHI', 0x0003, 8, 8 + len(body)) + body, True

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('inp'); ap.add_argument('out')
    ap.add_argument('--lib-optional', action='append', default=[])
    ap.add_argument('--app-icon', default=None)
    a = ap.parse_args()
    out, done = patch(open(a.inp, 'rb').read(), set(a.lib_optional))
    if a.app_icon:
        out, added = add_app_icon(out, int(a.app_icon, 16))
        print('application android:icon: %s' % ('added @0x%08x' % int(a.app_icon, 16) if added else 'already present, unchanged'))
    for n in a.lib_optional:
        print('uses-library %s: %s' % (n, 'was required=%s -> false' % bool(done[n]) if n in done else 'not present / no required attr'))
    open(a.out, 'wb').write(out)
