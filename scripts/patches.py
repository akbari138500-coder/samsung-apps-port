#!/usr/bin/env python3
"""App-specific smali patches, applied after rewrite.py.

usage: patches.py SMALI_ROOT APP REPORT.json      (APP = myfiles | notes)

Every patch finds its target by class name or by a unique log string, so it
does not depend on obfuscated names. A required patch that does not match
fails the build; an optional one (diagnostic markers) only warns.

myfiles:
  1. PermissionActivity.setExternalStoragePermission() called
     registerForActivityResult() from onRequestPermissionsResult(), i.e. while the
     activity is already STARTED -> IllegalStateException on AOSP (on Samsung the
     All-files permission is pre-granted, so this code never ran). The launcher
     call is replaced by startActivityForResult(intent, 0x4d46), and an
     onActivityResult() override runs the original result lambda
     (isExternalStorageManager ? redirect() : finishAffinity()).
  2. Diagnostic markers (logcat tag "harkport", with the All-files-access state)
     at the entry of the local delete / move-to-trash / rename-into-trash code
     and of the permission flow.
"""
import os, re, sys, json

REQ = 0x4d46

def walk(root):
    for d, _, fs in os.walk(root):
        for f in fs:
            if f.endswith('.smali'):
                yield os.path.join(d, f)

def find_class(root, cls):
    rel = cls[1:-1] + '.smali'
    for dex in sorted(os.listdir(root)):
        p = os.path.join(root, dex, rel)
        if os.path.exists(p):
            return p, dex
    return None, None

def files_with(root, needles):
    out = {}
    for p in walk(root):
        try:
            s = open(p, encoding='utf8').read()
        except Exception:
            continue
        for n in needles:
            if n in s:
                out.setdefault(n, []).append(p)
    return out

def dex_of(root, path):
    return os.path.relpath(path, root).split(os.sep)[0]

def methods(src):
    """yield (start_line_idx, end_line_idx, header) for every method."""
    lines = src.split('\n'); i = 0
    while i < len(lines):
        if lines[i].startswith('.method '):
            j = i
            while not lines[j].startswith('.end method'): j += 1
            yield i, j, lines[i]
            i = j
        i += 1

def param_words(header):
    p = re.search(r'\(([^)]*)\)', header).group(1); n = 0; i = 0
    while i < len(p):
        arr = False
        while p[i] == '[': arr = True; i += 1
        if p[i] == 'L': i = p.index(';', i)
        n += 1 if (arr or p[i] not in 'JD') else 2
        i += 1
    return n + (0 if ' static ' in header else 1)

def add_marker(lines, s, e, header, tag):
    """insert Diag.mark(tag) at method entry using v0 (unused at entry)."""
    rk = None
    for k in range(s, e):
        m = re.match(r'\s*\.registers (\d+)', lines[k])
        if m: regs = int(m.group(1)); rk = k; break
    if rk is None or regs - param_words(header) < 1:
        return False
    k = rk + 1
    while k < e:
        t = lines[k].strip()
        if t.startswith('.annotation'):
            while not lines[k].strip().startswith('.end annotation'): k += 1
            k += 1; continue
        if t.startswith(('.param', '.end param')) or t == '' or t.startswith('#'):
            k += 1; continue
        break
    lines[k:k] = ['    const-string v0, "%s"' % tag,
                  '    invoke-static {v0}, Lharkport/Diag;->mark(Ljava/lang/String;)V', '']
    return True

def patch_myfiles(root, rep):
    cls = 'Lcom/sec/android/app/myfiles/ui/PermissionActivity;'
    path, dex = find_class(root, cls)
    if not path:
        sys.exit('ERROR: PermissionActivity not found')
    src = open(path, encoding='utf8').read()
    sup = re.search(r'^\.super (L\S+;)', src, re.M).group(1)
    lines = src.split('\n'); done = False; lam = None
    for s, e, h in list(methods(src)):
        if 'setExternalStoragePermission$lambda$0(' in h:
            lam = re.search(r'(setExternalStoragePermission\$lambda\$0\([^)]*\)V)', h).group(1)
    for s, e, h in list(methods(src)):
        if not re.search(r' setExternalStoragePermission\(\)V$', h):
            continue
        body = lines[s:e]
        ri = [i for i, l in enumerate(body) if '->registerForActivityResult(' in l]
        li = [i for i, l in enumerate(body) if re.search(r'invoke-virtual \{p0, (v\d+)\}, L[^;]+;->a\(Ljava/lang/Object;\)V', l)]
        if len(ri) != 1 or len(li) != 1 or li[0] < ri[0]:
            sys.exit('ERROR: PermissionActivity.setExternalStoragePermission shape changed')
        intent = re.search(r'\{p0, (v\d+)\}', body[li[0]]).group(1)
        # first new-instance after the setData() call = the ActivityResultContract
        sd = [i for i, l in enumerate(body) if 'Landroid/content/Intent;->setData(' in l]
        ni = [i for i, l in enumerate(body) if l.strip().startswith('new-instance') and sd and i > sd[0]]
        if not sd or not ni or ni[0] > ri[0]:
            sys.exit('ERROR: PermissionActivity: setData/new-instance not found')
        free = 'v1' if intent != 'v1' else 'v2'
        repl = ['    const/16 %s, 0x%x' % (free, REQ),
                '    invoke-virtual {p0, %s, %s}, Landroid/app/Activity;->startActivityForResult(Landroid/content/Intent;I)V' % (intent, free)]
        body[ni[0]:li[0] + 1] = repl
        lines[s:e] = body
        done = True
        break
    if not done or not lam:
        sys.exit('ERROR: PermissionActivity patch did not apply')
    if 'onActivityResult(IILandroid/content/Intent;)V' in src:
        sys.exit('ERROR: PermissionActivity already has onActivityResult')
    lines += ['', '.method protected onActivityResult(IILandroid/content/Intent;)V',
              '    .registers 5',
              '    invoke-super {p0, p1, p2, p3}, %s->onActivityResult(IILandroid/content/Intent;)V' % sup,
              '    const/16 v0, 0x%x' % REQ,
              '    if-ne p1, v0, :harkport_done',
              '    const/4 v0, 0x0',
              '    invoke-static {p0, v0}, %s->%s' % (cls, lam),
              '    :harkport_done',
              '    return-void',
              '.end method', '']
    # markers in the permission flow
    src2 = '\n'.join(lines); lines = src2.split('\n')
    for s, e, h in sorted(methods(src2), reverse=True):
        for name in ('setExternalStoragePermission()V', 'onRequestPermissionsResult(I[Ljava/lang/String;[I)V'):
            if h.endswith(' ' + name):
                add_marker(lines, s, e, h, 'PermissionActivity.' + name.split('(')[0])
    open(path, 'w', encoding='utf8').write('\n'.join(lines))
    rep['patched'].append('PermissionActivity: startActivityForResult + onActivityResult (%s)' % dex)
    rep['changed_dex'].add(dex)
    # diagnostic markers on delete paths (optional)
    needles = {'deleteFile() ] src(': 'LocalOperation.deleteFile',
               'moveToTrash() ] can not create nomedia file': 'LocalOperation.moveToTrash',
               'internalMove() ] src(': 'LocalOperation.internalMove',
               'deleteTrashFileInfo() ] clear sub list(': 'LocalOperation.deleteTrashFileInfo'}
    hits = files_with(root, list(needles))
    for n, tag in needles.items():
        ps = hits.get(n, [])
        if len(ps) != 1:
            rep['warnings'].append('marker %s: %d files' % (tag, len(ps))); continue
        p = ps[0]; src = open(p, encoding='utf8').read(); lines = src.split('\n'); ok = False
        for s, e, h in sorted(methods(src), reverse=True):
            if any(n in l for l in lines[s:e]):
                ok = add_marker(lines, s, e, h, tag + ' ' + h.split()[-1]); break
        if ok:
            open(p, 'w', encoding='utf8').write('\n'.join(lines))
            rep['patched'].append('marker ' + tag); rep['changed_dex'].add(dex_of(root, p))
        else:
            rep['warnings'].append('marker %s: no free register' % tag)

def main(root, app, report):
    rep = {'patched': [], 'warnings': [], 'changed_dex': set()}
    if app == 'myfiles':
        patch_myfiles(root, rep)
    rep['changed_dex'] = sorted(rep['changed_dex'])
    json.dump(rep, open(report, 'w'), indent=1)
    print(json.dumps(rep))

if __name__ == '__main__':
    main(*sys.argv[1:4])
