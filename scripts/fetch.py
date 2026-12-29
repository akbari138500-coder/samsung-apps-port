#!/usr/bin/env python3
"""Download an app from Samsung's own Galaxy Store stub API and verify that
it is signed by Samsung (signing-certificate SHA-256 must match).

usage: fetch.py PACKAGE EXPECTED_CERT_SHA256 OUT.apk APKSIGNER_CMD...
"""
import re, subprocess, sys, time, urllib.request, hashlib, json

DEVICES = ['SM-S938B', 'SM-S928B', 'SM-S921B', 'SM-X920']
SDKS = ['36', '35', '34']

def stub(pkg, dev, sdk):
    u = ('https://vas.samsungapps.com/stub/stubDownload.as?appId=%s&deviceId=%s&mcc=240&mnc=01'
         '&csc=EUX&sdkVer=%s&pd=0&systemId=1608665720954&callerId=com.sec.android.app.samsungapps'
         '&abiType=64&extuk=0191d6627f38685f') % (pkg, dev, sdk)
    x = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'SAMSUNG-Android'}), timeout=60).read().decode('utf8', 'replace')
    g = lambda t: (re.search(r'<%s>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</%s>' % (t, t), x, re.S) or [None, None])[1]
    return g('resultCode'), g('downloadURI'), g('versionCode'), g('versionName'), g('contentSize')

def main():
    pkg, want, out = sys.argv[1:4]; signer = sys.argv[4:]
    for dev in DEVICES:
        for sdk in SDKS:
            code, uri, vc, vn, size = stub(pkg, dev, sdk)
            if code == '1' and uri:
                print('stub: %s via %s/sdk%s -> %s (%s), %s bytes' % (pkg, dev, sdk, vn, vc, size))
                for i in range(3):
                    try:
                        urllib.request.urlretrieve(uri.strip(), out); break
                    except Exception as e:
                        print('download retry', e); time.sleep(5)
                data = open(out, 'rb').read()
                if size and len(data) != int(size):
                    sys.exit('size mismatch %d != %s' % (len(data), size))
                v = subprocess.run(signer + ['verify', '--print-certs', out], capture_output=True, text=True)
                m = re.search(r'Signer #1 certificate SHA-256 digest: ([0-9a-f]{64})', v.stdout)
                if v.returncode != 0 or not m:
                    sys.exit('signature verification failed:\n' + v.stdout + v.stderr)
                if m.group(1) != want.lower():
                    sys.exit('UNEXPECTED SIGNER for %s: %s (expected %s)' % (pkg, m.group(1), want))
                if len(re.findall(r'Signer #\d+ certificate SHA-256', v.stdout)) != 1:
                    sys.exit('more than one signer')
                info = {'package': pkg, 'versionName': vn, 'versionCode': vc, 'device': dev, 'sdkVer': sdk,
                        'sha256': hashlib.sha256(data).hexdigest(), 'size': len(data), 'cert_sha256': m.group(1)}
                json.dump(info, open(out + '.json', 'w'), indent=1)
                print('OK signed by expected Samsung cert', m.group(1)); print(json.dumps(info))
                return
            print('stub: %s not available for %s/sdk%s (code %s)' % (pkg, dev, sdk, code))
    sys.exit('app not available from Galaxy Store stub API')

if __name__ == '__main__':
    main()
