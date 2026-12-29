#!/usr/bin/env python3
"""Rewrite Samsung-framework-only references in baksmali output so the app
runs on a non-Samsung (AOSP-based) Android.

usage: rewrite.py SMALI_ROOT OUT_DEFAULTS_SMALI_DIR REPORT.json
  SMALI_ROOT contains one sub-directory per dex (classes, classes2, ...).

What it does (generic, pattern based - no app code is shipped in this repo):
  1. invoke-* of a framework method named sem[A-Z]* (Samsung's additions to
     AOSP classes such as View.semSetBlurInfo) -> invoke-static of a stub with
     the receiver as first argument. Stubs live in harkport.Impl (hand-written,
     see stubs/java) or the generated harkport.SemDefaults (safe default).
  2. sget Build$VERSION.SEM_INT / SEM_PLATFORM_INT / SEM_FIRST_SDK_INT -> 0,
     so every "is this One UI >= x" branch takes the non-Samsung path.
  3. iget Configuration.sem* -> 0;  iput Configuration.sem* -> nop.
  4. sget-object UserHandle.SEM_ALL/SEM_CURRENT/SEM_OWNER -> harkport.Impl fields.
Only dex dirs that changed are listed in the report (to be re-assembled).
"""
import os, re, sys, json, collections

FRAMEWORK_PREFIXES = ('Landroid/', 'Ljava/', 'Ldalvik/', 'Lcom/android/')

# key "Owner->name(params)ret" -> Impl method name (static, receiver first)
OVERRIDES = {
 'Landroid/os/UserHandle;->semGetIdentifier()I': 'uhId',
 'Landroid/os/UserHandle;->semGetMyUserId()I': 'myUserId',
 'Landroid/os/UserHandle;->semGetCallingUserId()I': 'callingUserId',
 'Landroid/os/UserHandle;->semOf(I)Landroid/os/UserHandle;': 'uhOf',
 'Landroid/os/UserManager;->semGetSemUserInfo(I)Landroid/content/pm/SemUserInfo;': 'semGetSemUserInfo',
 'Landroid/os/UserManager;->semGetUsers()Ljava/util/List;': 'semGetUsers',
 'Landroid/os/storage/StorageVolume;->semGetPath()Ljava/lang/String;': 'volumePath',
 'Landroid/provider/Settings$System;->semGetIntForUser(Landroid/content/ContentResolver;Ljava/lang/String;II)I': 'settingsSystemGetIntForUser',
 'Landroid/content/Context;->semCreatePackageContextAsUser(Ljava/lang/String;ILandroid/os/UserHandle;)Landroid/content/Context;': 'createPackageContextAsUser',
 'Landroid/content/pm/PackageManager;->semGetApplicationIconForIconTray(Ljava/lang/String;I)Landroid/graphics/drawable/Drawable;': 'iconTray',
 'Landroid/content/pm/PackageManager;->semGetApplicationIconForIconTray(Landroid/content/pm/ApplicationInfo;I)Landroid/graphics/drawable/Drawable;': 'iconTray',
 'Landroid/view/View;->semGetHoverPopup(Z)Lcom/samsung/android/widget/SemHoverPopupWindow;': 'hoverPopup',
 'Landroid/os/VibrationEffect;->semCreateWaveform(IILandroid/os/VibrationEffect$SemMagnitudeType;)Landroid/os/VibrationEffect;': 'createWaveform',
 'Landroid/view/HapticFeedbackConstants;->semGetVibrationIndex(I)I': 'identityInt',
 'Landroid/media/AudioManager;->semGetStreamType(I)I': 'audioStreamType',
 'Landroid/media/AudioManager;->semGetSituationVolume(II)F': 'situationVolume',
 'Landroid/hardware/display/DisplayManager;->semGetWifiDisplayStatus()Landroid/hardware/display/SemWifiDisplayStatus;': 'wifiDisplayStatus',
 'Landroid/media/MediaPlayer;->semSeekTo(II)V': 'mediaSeekTo',
 'Landroid/app/admin/DevicePolicyManager;->semGetAllowStorageCard(Landroid/content/ComponentName;)Z': 'allowStorageCard',
 'Landroid/view/accessibility/AccessibilityManager;->semIsScreenReaderEnabled()Z': 'screenReaderEnabled',
 'Landroid/hardware/input/InputManager;->semGetLidState()I': 'lidState',
 'Landroid/app/Activity;->semOverridePendingTransition(II)V': 'overridePendingTransition',
 'Landroid/view/ViewGroup$MarginLayoutParams;->semSetMarginsRelative(IIII)V': 'setMarginsRelative',
 'Landroid/view/inputmethod/InputMethodManager;->semIsInputMethodShown()Z': 'imeShown',
 # Samsung additions to AOSP classes whose names do not start with "sem"
 'Landroid/view/View;->getHoverPopupWindow()Landroid/widget/HoverPopupWindow;': 'hoverPopupWindow',
}
# Samsung-only framework methods without the sem prefix (matched on any framework owner)
NONSEM_METHODS = ('getHoverPopupWindow', 'setHoverPopupType')
IMPL = 'Lharkport/Impl;'
DEFAULTS = 'Lharkport/SemDefaults;'

INV = re.compile(r'^(\s*)invoke-(virtual|super|direct|interface|static)(/range)? \{([^}]*)\}, (L[^;]+;)->(sem[A-Z]\w*|getHoverPopupWindow|setHoverPopupType)\(([^)]*)\)(\S+)\s*$')
SEMVER = re.compile(r'^(\s*)sget (\S+), Landroid/os/Build\$VERSION;->SEM_\w+:I\s*$')
# Samsung int fields on AOSP classes: Configuration.sem*, WindowManager.LayoutParams.coverMode
CFG_GET = re.compile(r'^(\s*)iget (\S+), (\S+), (?:Landroid/content/res/Configuration;->sem\w+|Landroid/view/WindowManager\$LayoutParams;->coverMode):I\s*$')
CFG_PUT = re.compile(r'^(\s*)iput (\S+), (\S+), (?:Landroid/content/res/Configuration;->sem\w+|Landroid/view/WindowManager\$LayoutParams;->coverMode):I\s*$')
UH = re.compile(r'^(\s*)sget-object (\S+), Landroid/os/UserHandle;->(SEM_\w+):Landroid/os/UserHandle;\s*$')
LEFTOVER = re.compile(r'(L(?:android|java|dalvik|com/android)/[^;]+;)->((?:sem|SEM_)\w*)')

def defined_classes(root):
    s = set()
    for d, _, fs in os.walk(root):
        for f in fs:
            if f.endswith('.smali'):
                with open(os.path.join(d, f), encoding='utf8') as fh:
                    m = re.match(r'\.class .*?(L\S+;)', fh.readline())
                    if m: s.add(m.group(1))
    return s

def split_params(p):
    out, i = [], 0
    while i < len(p):
        j = i
        while p[j] == '[': j += 1
        if p[j] == 'L': j = p.index(';', j)
        out.append(p[i:j + 1]); i = j + 1
    return out

def gen_defaults(methods, outdir):
    os.makedirs(outdir, exist_ok=True)
    L = ['.class public final Lharkport/SemDefaults;', '.super Ljava/lang/Object;',
         '# generated: safe no-op/default bodies for Samsung-only framework methods', '']
    for (name, params, ret, recv) in sorted(methods):
        ps = split_params(params)
        words = sum(2 if t in ('J', 'D') else 1 for t in ps)
        L.append('.method public static %s(%s)%s' % (name, params, ret))
        L.append('    .registers %d' % (words + 2))
        if ret == 'V':
            L.append('    return-void')
        elif ret in ('J', 'D'):
            L += ['    const-wide/16 v0, 0x0', '    return-wide v0']
        elif ret[0] in 'L[':
            if recv and ps and ps[0] == ret:   # builder style: return receiver
                L.append('    return-object p0')
            else:
                L += ['    const/4 v0, 0x0', '    return-object v0']
        else:
            L += ['    const/4 v0, 0x0', '    return v0']
        L += ['.end method', '']
    open(os.path.join(outdir, 'SemDefaults.smali'), 'w').write('\n'.join(L))

def main(root, defdir, report):
    app_defs = defined_classes(root)
    defaults = set(); stats = collections.Counter(); changed = set(); leftovers = collections.Counter()
    calls = collections.Counter()
    for dex in sorted(os.listdir(root)):
        dexroot = os.path.join(root, dex)
        for d, _, fs in os.walk(dexroot):
            for f in fs:
                if not f.endswith('.smali'): continue
                path = os.path.join(d, f)
                src = open(path, encoding='utf8').read()
                if 'sem' not in src and 'SEM_' not in src and 'HoverPopup' not in src and 'coverMode' not in src: continue
                lines = src.split('\n'); mod = False
                for i, ln in enumerate(lines):
                    m = INV.match(ln)
                    if m:
                        ind, kind, rng, regs, owner, name, params, ret = m.groups()
                        if owner in app_defs or not owner.startswith(FRAMEWORK_PREFIXES):
                            continue
                        key = '%s->%s(%s)%s' % (owner, name, params, ret)
                        sparams = params if kind == 'static' else owner + params
                        if key in OVERRIDES:
                            tgt = '%s->%s(%s)%s' % (IMPL, OVERRIDES[key], sparams, ret)
                        else:
                            defaults.add((name, sparams, ret, kind != 'static'))
                            tgt = '%s->%s(%s)%s' % (DEFAULTS, name, sparams, ret)
                        lines[i] = '%sinvoke-static%s {%s}, %s' % (ind, rng or '', regs, tgt)
                        calls[key] += 1; stats['invoke'] += 1; mod = True; continue
                    m = SEMVER.match(ln)
                    if m:
                        lines[i] = '%sconst/16 %s, 0x0' % (m.group(1), m.group(2)); stats['sem_version'] += 1; mod = True; continue
                    m = CFG_GET.match(ln)
                    if m:
                        lines[i] = '%sconst/4 %s, 0x0' % (m.group(1), m.group(2)); stats['config_get'] += 1; mod = True; continue
                    m = CFG_PUT.match(ln)
                    if m:
                        lines[i] = '%snop' % m.group(1); stats['config_put'] += 1; mod = True; continue
                    m = UH.match(ln)
                    if m:
                        lines[i] = '%ssget-object %s, %s->UH_%s:Landroid/os/UserHandle;' % (m.group(1), m.group(2), IMPL, m.group(3))
                        stats['userhandle'] += 1; mod = True; continue
                if mod:
                    open(path, 'w', encoding='utf8').write('\n'.join(lines)); changed.add(dex)
                for ln in lines:
                    if ln.lstrip().startswith(('invoke', 'sget', 'iget', 'sput', 'iput')):
                        for o, n in LEFTOVER.findall(ln):
                            if o not in app_defs: leftovers['%s->%s' % (o, n)] += 1
    gen_defaults(defaults, defdir)
    rep = {'changed_dex': sorted(changed), 'stats': stats, 'calls': calls, 'defaults': len(defaults),
           'leftover_refs': leftovers}
    json.dump(rep, open(report, 'w'), indent=1, sort_keys=True)
    print(json.dumps({'changed_dex': sorted(changed), 'stats': stats, 'defaults': len(defaults), 'leftovers': len(leftovers)}))

if __name__ == '__main__':
    main(*sys.argv[1:4])
