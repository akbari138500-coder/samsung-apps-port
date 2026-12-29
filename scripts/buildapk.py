#!/usr/bin/env python3
"""Rebuild an APK from the original zip: drop the old signature, replace
AndroidManifest.xml / chosen classesN.dex, add new dex files. Every other
entry is copied byte-for-byte with its original compression (so resources,
resources.arsc and native libs stay exactly as Samsung built them).
usage: buildapk.py ORIG.apk OUT.apk NAME=FILE [NAME=FILE ...]"""
import sys, zipfile, re

SIG = re.compile(r'^META-INF/([^/]+\.(SF|RSA|DSA|EC)|MANIFEST\.MF)$')

def main(orig, out, *repl):
    rep = dict(r.split('=', 1) for r in repl)
    zin = zipfile.ZipFile(orig)
    zout = zipfile.ZipFile(out, 'w', allowZip64=False)
    seen = set()
    for zi in zin.infolist():
        if SIG.match(zi.filename): continue
        n = zipfile.ZipInfo(zi.filename, date_time=zi.date_time)
        n.compress_type = zi.compress_type; n.external_attr = zi.external_attr
        data = open(rep[zi.filename], 'rb').read() if zi.filename in rep else zin.read(zi.filename)
        if zi.filename in rep and zi.filename.endswith('.dex'):
            n.compress_type = zipfile.ZIP_DEFLATED
        zout.writestr(n, data); seen.add(zi.filename)
    for name, path in rep.items():
        if name in seen: continue
        n = zipfile.ZipInfo(name, date_time=(2009, 1, 1, 0, 0, 0)); n.compress_type = zipfile.ZIP_DEFLATED
        zout.writestr(n, open(path, 'rb').read()); print('added', name)
    zout.close()

if __name__ == '__main__':
    main(*sys.argv[1:])
