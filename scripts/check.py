#!/usr/bin/env python3
"""Static sanity checks on the patched dex set.
usage: check.py APP_DEX_DIR(with all final classes*.dex) STUB_PREFIXES_FILE REPORT
Fails (exit 1) if a reference to a class we stub does not resolve to a member
of that stub, or if a framework sem*/SEM_ reference survived the rewrite."""
import sys, glob, re, json, struct
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from dexparse import parse

def main(d, stubfile, rep):
    stubs = set(l.strip() for l in open(stubfile) if l.strip())
    defs = {}; supers = {}; refs_m = set(); refs_f = set(); dup = []
    for f in sorted(glob.glob(d + '/classes*.dex')):
        types, meths, fields, cdefs, cm, cf = parse(f)
        for c in cdefs:
            if c in defs: dup.append(c)
            defs[c] = f
        for c, m in meths: refs_m.add((c, m))
        for c, x in fields: refs_f.add((c, x))
        for c, ms in cm.items(): supers.setdefault(c, set()).update(ms)
        for c, fs in cf.items(): supers.setdefault(c, set()).update(fs)
    problems = []
    for c, m in sorted(refs_m):
        if c in stubs and m not in supers.get(c, set()):
            problems.append('unresolved method %s->%s' % (c, m))
    for c, x in sorted(refs_f):
        if c in stubs and x not in supers.get(c, set()):
            problems.append('unresolved field %s->%s' % (c, x))
    left = sorted('%s->%s' % (c, m) for c, m in refs_m if re.match(r'L(android|java|dalvik)/', c) and c not in defs and re.match(r'sem[A-Z]', m))
    left += sorted('%s->%s' % (c, x) for c, x in refs_f if re.match(r'L(android|java|dalvik)/', c) and c not in defs and re.match(r'(sem[A-Z]|SEM_)', x))
    missing_samsung = sorted(set(c for c, _ in refs_m | refs_f if re.match(r'L(com/samsung|com/sec)/', c) and c not in defs))
    dups = sorted(c for c in dup if c in stubs)
    out = {'unresolved_stub_refs': problems, 'leftover_framework_sem_refs': left,
           'still_missing_samsung_framework_classes': missing_samsung, 'stub_classes_shadowed_by_app': dups}
    json.dump(out, open(rep, 'w'), indent=1)
    print('unresolved stub refs:', len(problems)); [print('  ', p) for p in problems]
    print('leftover sem refs:', len(left)); [print('  ', p) for p in left]
    print('Samsung framework classes still missing (left unresolved on purpose, lazily fail only if executed):', len(missing_samsung))
    for c in missing_samsung: print('  ', c)
    if problems or left: sys.exit(1)

if __name__ == '__main__':
    main(*sys.argv[1:4])
