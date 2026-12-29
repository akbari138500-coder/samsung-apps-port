#!/usr/bin/env python3
"""Static checks on the patched dex set. Fail the build (exit 1) when:
  - a reference to a class we stub does not resolve to a member of that stub;
  - a framework sem*/SEM_ reference survived the rewrite;
  - a Samsung framework class is still referenced but defined nowhere
    (not in the app dex, not in our stubs, not in android.jar), unless it is
    listed in check-allow.txt with a reason;
  - a Samsung-only member of an AOSP class (sem*, SEM_*, getHoverPopupWindow,
    setHoverPopupType, coverMode ...) is still referenced and does not resolve
    against android.jar, again unless allow-listed.

usage: check.py APP_DEX_DIR STUBCLASSES.txt REPORT.json [ANDROID_JAR]
ANDROID_JAR defaults to $ANDROID_JAR. Other unresolved framework members
(AOSP hidden APIs, newer-SDK APIs used behind version checks) are reported
under 'unresolved_framework_members_info' and do not fail the build."""
import sys, glob, re, json, os, struct, zipfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from dexparse import parse

SAMSUNG_CLASS = re.compile(r'^L(com/samsung/|com/sec/|android/.*/Sem[A-Z]|android/widget/HoverPopupWindow)')
SAMSUNG_MEMBER = re.compile(r'^(sem[A-Z]\w*|SEM_\w*|getHoverPopupWindow|setHoverPopupType|coverMode)[(:]')

def _class(b):
    o = 8; n = struct.unpack_from('>H', b, o)[0]; o += 2; cp = [None] * n; i = 1
    while i < n:
        t = b[o]
        if t == 1:
            l = struct.unpack_from('>H', b, o + 1)[0]; cp[i] = b[o + 3:o + 3 + l].decode('utf8', 'replace'); o += 3 + l
        elif t in (3, 4): o += 5
        elif t in (5, 6): o += 9; i += 1
        elif t == 7: cp[i] = ('C', struct.unpack_from('>H', b, o + 1)[0]); o += 3
        elif t in (8, 16, 19, 20): o += 3
        elif t in (9, 10, 11, 12, 17, 18): o += 5
        elif t == 15: o += 4
        else: raise ValueError('constant tag %d' % t)
        i += 1
    _, this, sup = struct.unpack_from('>HHH', b, o); o += 6
    cn = lambda k: cp[cp[k][1]]
    ni = struct.unpack_from('>H', b, o)[0]; o += 2
    ifs = [cn(struct.unpack_from('>H', b, o + 2 * k)[0]) for k in range(ni)]; o += 2 * ni
    def members():
        nonlocal o
        c = struct.unpack_from('>H', b, o)[0]; o += 2; out = set()
        for _ in range(c):
            _, nm, ds, ac = struct.unpack_from('>HHHH', b, o); o += 8
            for _ in range(ac):
                l = struct.unpack_from('>I', b, o + 2)[0]; o += 6 + l
            out.add((cp[nm], cp[ds]))
        return out
    fs = members(); ms = members()
    return ('L%s;' % cn(this), ('L%s;' % cn(sup)) if sup else None, ['L%s;' % x for x in ifs],
            set('%s:%s' % x for x in fs), set(a + d for a, d in ms))

def load_framework(jar):
    fw = {}
    if not jar or not os.path.exists(jar):
        return fw
    z = zipfile.ZipFile(jar)
    for n in z.namelist():
        if n.endswith('.class'):
            c, s, i, f, m = _class(z.read(n)); fw[c] = (s, i, f, m)
    return fw

def load_allow():
    allow = {}
    p = os.path.join(HERE, 'check-allow.txt')
    if os.path.exists(p):
        for l in open(p):
            l = l.strip()
            if l and not l.startswith('#'):
                k, _, why = l.partition(' ')
                allow[k] = why.strip()
    return allow

def main(d, stubfile, rep, jar=None):
    jar = jar or os.environ.get('ANDROID_JAR')
    stubs = set(l.strip() for l in open(stubfile) if l.strip())
    defs = {}; members = {}; refs_m = set(); refs_f = set(); types = set(); dup = []; hier = {}
    for f in sorted(glob.glob(d + '/classes*.dex')):
        tys, meths, fields, cdefs, cm, cf = parse(f)
        for c in cdefs:
            if c in defs: dup.append(c)
            defs[c] = f
        types.update(t.lstrip('[') for t in tys)
        refs_m.update(meths); refs_f.update(fields)
        for c, ms in cm.items(): members.setdefault(c, set()).update(ms)
        for c, fs in cf.items(): members.setdefault(c, set()).update(fs)
        hier.update(_hier(f))
    fw = load_framework(jar); allow = load_allow()
    problems = []
    for c, m in sorted(refs_m):
        if c in stubs and m not in members.get(c, set()):
            problems.append('unresolved method %s->%s' % (c, m))
    for c, x in sorted(refs_f):
        if c in stubs and x not in members.get(c, set()):
            problems.append('unresolved field %s->%s' % (c, x))
    left = sorted('%s->%s' % (c, m) for c, m in refs_m if re.match(r'L(android|java|dalvik)/', c) and c not in defs and re.match(r'sem[A-Z]', m))
    left += sorted('%s->%s' % (c, x) for c, x in refs_f if re.match(r'L(android|java|dalvik)/', c) and c not in defs and re.match(r'(sem[A-Z]|SEM_)', x))
    # every referenced Samsung class (method/field owners and plain type refs: casts, catches, signatures)
    owners = set(c for c, _ in refs_m | refs_f) | set(t for t in types if t.startswith('L'))
    missing = sorted(c for c in owners if SAMSUNG_CLASS.match(c) and c not in defs and c not in fw)
    missing_bad = [c for c in missing if c not in allow]
    # member resolution against app classes + android.jar
    def resolve(c, mem, field, seen):
        if c is None or c in seen: return None
        seen.add(c)
        if c in defs:
            if mem in members.get(c, set()): return 'app'
            s, i = hier.get(c, (None, []))
            for x in [s] + i:
                r = resolve(x, mem, field, seen)
                if r: return r
            if c not in fw: return None
        if c in fw:   # the boot class path wins over an app copy of a framework class
            s, i, fs, ms = fw[c]
            if mem in (fs if field else ms): return 'fw'
            for x in [s] + i:
                r = resolve(x, mem, field, seen)
                if r: return r
            return None
        return 'unknown-class'
    unres_samsung = []; unres_info = []
    if fw:
        for (c, m), field in [(r, False) for r in refs_m] + [(r, True) for r in refs_f]:
            if c.startswith('['): continue
            if c in defs and not field and m in members.get(c, set()): continue
            r = resolve(c, m, field, set())
            if r is None:
                key = '%s->%s' % (c, m)
                (unres_samsung if SAMSUNG_MEMBER.match(m) else unres_info).append(key)
    unres_samsung = sorted(set(unres_samsung)); unres_info = sorted(set(unres_info))
    unres_bad = [k for k in unres_samsung if k not in allow]
    dups = sorted(c for c in dup if c in stubs)
    out = {'unresolved_stub_refs': problems, 'leftover_framework_sem_refs': left,
           'still_missing_samsung_framework_classes': missing_bad,
           'allowlisted_missing_samsung_classes': {c: allow[c] for c in missing if c in allow},
           'unresolved_samsung_framework_members': unres_bad,
           'unresolved_framework_members_info': unres_info,
           'stub_classes_shadowed_by_app': dups,
           'framework_jar': jar if fw else None}
    json.dump(out, open(rep, 'w'), indent=1)
    print('unresolved stub refs:', len(problems)); [print('  ', p) for p in problems]
    print('leftover sem refs:', len(left)); [print('  ', p) for p in left]
    print('Samsung framework classes still missing:', len(missing_bad)); [print('  ', c) for c in missing_bad]
    print('Samsung-only framework members unresolved:', len(unres_bad)); [print('  ', c) for c in unres_bad]
    print('other unresolved framework members (info only):', len(unres_info))
    print('stub classes shadowed by app classes:', len(dups)); [print('  ', c) for c in dups]
    if not fw: print('WARNING: no android.jar, member resolution skipped')
    if problems or left or missing_bad or unres_bad or dups:
        sys.exit(1)

def _hier(f):
    """superclass + interfaces of each class defined in dex f."""
    b = open(f, 'rb').read()
    ts, to = struct.unpack_from('<II', b, 0x40); ss, so = struct.unpack_from('<II', b, 0x38)
    cs, co = struct.unpack_from('<II', b, 0x60)
    def s(i):
        off = struct.unpack_from('<I', b, so + 4 * i)[0]
        while b[off] & 0x80: off += 1
        off += 1; e = b.index(b'\0', off); return b[off:e].decode('utf8', 'replace')
    T = lambda i: s(struct.unpack_from('<I', b, to + 4 * i)[0])
    out = {}
    for i in range(cs):
        ci, af, sc, ifo = struct.unpack_from('<IIII', b, co + 32 * i)
        ifs = []
        if ifo:
            n = struct.unpack_from('<I', b, ifo)[0]
            ifs = [T(struct.unpack_from('<H', b, ifo + 4 + 2 * k)[0]) for k in range(n)]
        out[T(ci)] = (T(sc) if sc != 0xffffffff else None, ifs)
    return out

if __name__ == '__main__':
    main(*sys.argv[1:5])
