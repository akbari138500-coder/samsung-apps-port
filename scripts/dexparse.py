"""Tiny dex reader: type/method/field ids and the members each class defines."""
import struct

def _uleb(b, o):
    r = s = 0
    while True:
        x = b[o]; o += 1; r |= (x & 0x7f) << s; s += 7
        if x < 0x80: return r, o

def parse(f):
    b = open(f, 'rb').read()
    h = lambda off: struct.unpack_from('<II', b, off)
    ss, so = h(0x38); ts, to = h(0x40); ps, po = h(0x48); fs, fo = h(0x50); ms, mo = h(0x58); cs, co = h(0x60)
    strs = {}
    def s(i):
        if i not in strs:
            off = struct.unpack_from('<I', b, so + 4 * i)[0]; _, o = _uleb(b, off); e = b.index(b'\0', o)
            strs[i] = b[o:e].decode('utf8', 'replace')
        return strs[i]
    types = [s(struct.unpack_from('<I', b, to + 4 * i)[0]) for i in range(ts)]
    def tl(off):
        if off == 0: return []
        n = struct.unpack_from('<I', b, off)[0]
        return [types[struct.unpack_from('<H', b, off + 4 + 2 * i)[0]] for i in range(n)]
    protos = []
    for i in range(ps):
        _, rt, pa = struct.unpack_from('<III', b, po + 12 * i); protos.append('(' + ''.join(tl(pa)) + ')' + types[rt])
    meths = []
    for i in range(ms):
        c, p, n = struct.unpack_from('<HHI', b, mo + 8 * i); meths.append((types[c], s(n) + protos[p]))
    fields = []
    for i in range(fs):
        c, t, n = struct.unpack_from('<HHI', b, fo + 8 * i); fields.append((types[c], s(n) + ':' + types[t]))
    cdefs = set(); cm = {}; cf = {}
    for i in range(cs):
        ci, af, sc, ifo, sf, ao, cd, sv = struct.unpack_from('<IIIIIIII', b, co + 32 * i)
        c = types[ci]; cdefs.add(c); cm[c] = set(); cf[c] = set()
        if cd:
            o = cd; sfs, o = _uleb(b, o); ifs, o = _uleb(b, o); dms, o = _uleb(b, o); vms, o = _uleb(b, o)
            idx = 0
            for _ in range(sfs + ifs):
                if _ == sfs: idx = 0
                d, o = _uleb(b, o); idx += d; cf[c].add(fields[idx][1])
                _, o = _uleb(b, o)
            idx = 0
            for k in range(dms + vms):
                if k == dms: idx = 0
                d, o = _uleb(b, o); idx += d; cm[c].add(meths[idx][1])
                _, o = _uleb(b, o); _, o = _uleb(b, o)
    return types, meths, fields, cdefs, cm, cf
