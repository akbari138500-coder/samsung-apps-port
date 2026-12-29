#!/usr/bin/env bash
# Port one Samsung APK to AOSP.
# usage: port.sh ORIG.apk OUT.apk WORKDIR APP [--lib-optional NAME]... [--app-icon TYPE/NAME]
#   APP = myfiles | notes (selects the app-specific smali patches in patches.py)
# Needs: java, $ANDROID_JAR, $BT (build-tools dir with zipalign, apksigner, d8),
#        $TOOLS (baksmali.jar, smali.jar), $KS $KS_PASS $KEY_ALIAS $KEY_PASS.
set -euo pipefail
ORIG=$1; OUT=$2; W=$3; APP=$4; shift 4
AXML_ARGS=()
while [ $# -gt 0 ]; do
  case "$1" in
    --lib-optional) AXML_ARGS+=(--lib-optional "$2"); shift 2;;
    --app-icon)
      # resolve an existing resource of the APK itself (official artwork only)
      ICON_ID=$("$BT/aapt2" dump resources "$ORIG" | awk -v n="$2" '$1=="resource" && $3==n {print $2; exit}')
      [ -n "$ICON_ID" ] || { echo "ERROR: resource $2 not found in $ORIG"; exit 1; }
      echo "app icon: $2 = $ICON_ID"; AXML_ARGS+=(--app-icon "$ICON_ID"); shift 2;;
    *) echo "unknown option $1"; exit 1;;
  esac
done
HERE=$(cd "$(dirname "$0")" && pwd); ROOT=$(dirname "$HERE")
rm -rf "$W"; mkdir -p "$W"/{dex,smali,newdex,stubcls}
cd "$W"
unzip -q -o "$ORIG" 'classes*.dex' AndroidManifest.xml -d dex
# 1. manifest: required Samsung shared libraries -> optional (binary in-place edit)
python3 "$HERE/axml_patch.py" dex/AndroidManifest.xml newdex/AndroidManifest.xml "${AXML_ARGS[@]}"
# 2. disassemble every dex (parallel)
NPROC=$(nproc)
ls dex/*.dex | xargs -P "$NPROC" -I{} sh -c 'n=$(basename {} .dex); java -Xmx2g -jar "$TOOLS/baksmali.jar" d -a 30 -o smali/$n {}'
# 3. rewrite Samsung framework references
python3 "$HERE/rewrite.py" smali gen rewrite-report.json
# 3b. app-specific patches (PermissionActivity fix, diagnostic markers)
python3 "$HERE/patches.py" smali "$APP" patches-report.json
CHANGED=$(python3 -c "import json;print(' '.join(sorted(set(json.load(open('rewrite-report.json'))['changed_dex'])|set(json.load(open('patches-report.json'))['changed_dex']))))")
echo "changed dex: $CHANGED"
# 4. re-assemble only changed dex files
for n in $CHANGED; do echo "$n"; done | xargs -P "$NPROC" -I{} sh -c 'java -Xmx3g -jar "$TOOLS/smali.jar" a -a 30 -o newdex/{}.dex smali/{}'
# 5. stub dex: hand-written Java stubs + generated SemDefaults
mkdir -p compileonly
find "$ROOT/stubs/compileonly" -name '*.java' > compileonly.txt
javac -nowarn -source 8 -target 8 -encoding UTF-8 -d compileonly @compileonly.txt 2>&1 | grep -v 'warning: \[options\]' || true
find "$ROOT/stubs/java" -name '*.java' > stubs.txt
javac -nowarn -source 8 -target 8 -encoding UTF-8 -cp "$ANDROID_JAR:compileonly" -d stubcls @stubs.txt 2>&1 | grep -v 'warning: \[options\]' || true
test -f stubcls/harkport/Impl.class || { echo "ERROR: stub compile failed"; exit 1; }
( cd stubcls && jar cf ../stubs.jar . )
java -jar "$TOOLS/smali.jar" a -a 30 -o gen.dex gen
mkdir -p stubdex
"$BT/d8" --min-api 29 --lib "$ANDROID_JAR" --output stubdex stubs.jar gen.dex
ls stubdex
N=$(ls dex/classes*.dex | wc -l); NEXT=$((N+1))
cp stubdex/classes.dex "newdex/classes${NEXT}.dex"
# list of stub classes for the resolver check
python3 -c "
import sys; sys.path.insert(0, '$HERE')
from dexparse import parse
print('\n'.join(sorted(parse('stubdex/classes.dex')[3])))" > stubclasses.txt
# 6. final dex set for checks
mkdir -p final; cp dex/classes*.dex final/; cp newdex/classes*.dex final/
python3 "$HERE/check.py" final stubclasses.txt check-report.json "$ANDROID_JAR"
# 7. zip, align, sign
REPL="AndroidManifest.xml=newdex/AndroidManifest.xml"
for f in newdex/classes*.dex; do REPL="$REPL $(basename $f)=$f"; done
python3 "$HERE/buildapk.py" "$ORIG" unsigned.apk $REPL
"$BT/zipalign" -f -P 16 4 unsigned.apk aligned.apk
"$BT/apksigner" sign --ks "$KS" --ks-pass env:KS_PASS --ks-key-alias "$KEY_ALIAS" --key-pass env:KEY_PASS \
   --v1-signing-enabled false --v2-signing-enabled true --v3-signing-enabled true --out "$OUT" aligned.apk
"$BT/zipalign" -c -P 16 4 "$OUT"
"$BT/apksigner" verify --print-certs "$OUT" | grep -E 'Verif|SHA-256'
"$BT/aapt2" dump badging "$OUT" > badging.txt || "$BT/aapt" dump badging "$OUT" > badging.txt
grep -E "^package:|sdkVersion|uses-library" badging.txt || true
if grep -E "^uses-library:'com\.samsung" badging.txt; then echo "ERROR: a Samsung library is still required"; exit 1; fi
grep -E "^application-icon-|^application:|^launchable-activity" badging.txt || true
python3 "$HERE/icon_check.py" "$OUT" badging.txt
echo "PORTED: $OUT"
