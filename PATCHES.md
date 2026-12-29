# Patches applied (Samsung Notes + Samsung My Files -> non-Samsung Android)

Input: the official APKs, downloaded at build time from Samsung's Galaxy Store
stub API (`vas.samsungapps.com/stub/stubDownload.as`). The build fails unless the
APK is signed by exactly one signer whose certificate SHA-256 is
`34df0e7a9f1cf1892e45c056b4973cd81ccf148a4050d11aea4ac5a65f900a42` (Samsung Cert,
O=Samsung Corporation). This repository has no Samsung binaries or decompiled code.

Package names, resources, resources.arsc, assets and native libraries are copied
byte for byte from the original. Both apps are re-signed with one key, so
signature-level permissions between them (`com.sec.android.app.myfiles.permission.*`,
`com.samsung.android.app.notes.*`) are still granted to each other.

## 1. Manifest (binary in-place edit, `scripts/axml_patch.py`)
- Samsung Notes: `<uses-library android:name="com.samsung.device" android:required="true">`
  -> `required="false"`. Without this the install fails with
  INSTALL_FAILED_MISSING_SHARED_LIBRARY. The other Samsung libraries (SmpsManager,
  com.samsung.android.spensdk.framework-v1, samsungkeystoreutils) were already optional.
- My Files: no required Samsung library. Its `<application>` has no `android:icon`
  at all (One UI's launcher supplies the icon itself), so AOSP launchers showed a
  blank icon. `--app-icon mipmap/ic_launcher_my_files_oneui80` adds
  `android:icon` pointing at the app's own official adaptive icon (resource id
  looked up with `aapt2 dump resources`). This rebuilds the manifest's string
  pool (one string, "icon", added to the resource-id map) and inserts the
  attribute in resource-id order; nothing else in the manifest changes
  (verified by decoding it with apktool and diffing).
- Samsung Notes keeps its own `android:icon="@mipmap/ic_launcher"` (adaptive icon,
  only app-local layers). `scripts/icon_check.py` fails the build if badging shows
  no `application-icon-*`, or the icon XML points at framework (0x01) resources.
- Nothing else changes: no sharedUserId in either app, and no protected-broadcast.
  The signatureOrSystem `uses-permission`s are just not granted, which does not
  block the install.

## 2. Dex rewrite (generic patterns, `scripts/rewrite.py`)
- `invoke-*` of a framework method named `sem*` that exists only on Samsung's
  framework (View.semSetBlurInfo, UserHandle.semGetIdentifier, StorageVolume.semGetPath,
  InputMethodManager.semForceHideSoftInput ...) -> `invoke-static` of a stub that takes
  the receiver as its first argument. Without this you get NoSuchMethodError.
  - Real AOSP equivalents are in `harkport.Impl` (user id, StorageVolume path,
    Settings.System.getInt, createPackageContext, app icon, MarginLayoutParams, haptic
    click, MediaPlayer.seekTo, SD card allowed = true, and so on).
  - Everything else goes to the generated `harkport.SemDefaults`: a no-op, or
    false/0/null, or the receiver itself for builder-style calls.
- `sget Build.VERSION.SEM_INT / SEM_PLATFORM_INT / SEM_FIRST_SDK_INT` -> constant 0.
  Every "One UI version >= x" branch then takes the non-Samsung path (the field
  does not exist on AOSP and would throw NoSuchFieldError).
- `iget Configuration.sem*` (semDesktopModeEnabled, semDisplayDeviceType,
  semMobileKeyboardCovered) -> 0. `iput` of them -> nop.
- `sget-object UserHandle.SEM_OWNER/SEM_ALL/SEM_CURRENT` -> `harkport.Impl.UH_*`.
- Only the dex files that changed are reassembled (smali 2.5.2). Method and field
  counts per dex stay the same, because each removed reference is replaced 1:1.

- Samsung methods on AOSP classes without the sem prefix: `View.getHoverPopupWindow()`
  (-> a no-op `android.widget.HoverPopupWindow`), `View.setHoverPopupType(int)` (no-op);
  field `WindowManager.LayoutParams.coverMode` (get -> 0, put -> nop).

## 2b. App-specific patches (`scripts/patches.py`, matched by class name / log string)
- My Files `PermissionActivity.setExternalStoragePermission()` called
  `registerForActivityResult()` from `onRequestPermissionsResult()` (activity already
  STARTED -> IllegalStateException). On Samsung the All-files permission is
  pre-granted so this never ran. Now: `startActivityForResult(intent, 0x4d46)` plus an
  `onActivityResult()` override that runs the original result handler
  (`isExternalStorageManager()` ? continue : finishAffinity()).
- Diagnostic markers (logcat tag `harkport`, includes the All-files-access state) at the
  entry of the local delete, move-to-trash, internal move and trash-cleanup methods,
  and of the permission flow: `adb logcat -s harkport`.

## 3. Stub classes (extra classesN.dex, `stubs/java`)
These are written from scratch and return safe defaults (feature absent):
android.os.SemSystemProperties, android.view.SemBlurInfo(+Builder),
android.content.pm.SemUserInfo, android.hardware.display.SemWifiDisplayStatus,
android.os.VibrationEffect$SemMagnitudeType, com.samsung.android.feature.SemFloatingFeature,
SemCscFeature, com.samsung.android.util.SemLog (-> android.util.Log), desktopmode
SemDesktopModeManager/State (DeX off), app.SemMultiWindowManager, app.SemDualAppManager,
knox.SemPersonaManager (no Knox / Secure Folder), emergencymode.SemEmergencyManager,
view.SemWindowManager (not folded), widget.SemHoverPopupWindow / SemTipPopup (never shown),
os.SemDvfsManager / SemTemperatureManager, com.samsung.audio.SmpsManager (isSupport=false).
Since fix 1, every Samsung framework class the apps reference is stubbed
("hardware/feature absent"), including inner classes, listeners and AIDL `Stub`s:
fingerprint (`SemFingerprintManager`: no hardware, nothing enrolled, authenticate ->
HW_UNAVAILABLE error), iris and cover AIDL (`asInterface` -> null), clipboard panel,
`SemMediaPlayer` (delegates to `android.media.MediaPlayer`), background music,
`SemBitmapFactory` (-> `BitmapFactory`), `SemExtendedFormat` (no data), smart memory,
info extraction, Knox enterprise/remote content (no restrictions / not available),
`AttestationUtils` (constructor throws, which the app treats as "attestation not
supported"), `SemLockPatternUtils` (not secure), `SemTspStateManager`,
`SemEventDelegationManager`, `SemActivityTaskManager`, `SemStatusBarManager`,
`android.widget.HoverPopupWindow`, deepsky barcode data classes, the spr engine
`R$styleable` (framework attrs in ascending id order), and class-literal-only probes
(`SemGfxImageFilter`, `MultiWindowStyle`, `SMultiWindowListener`).

## 4. Static checks (`scripts/check.py`, fail the build)
- Every reference to a stubbed class resolves to a member that the stub defines.
- No framework `sem*` / `SEM_*` reference is left.
- No Samsung framework class is referenced (as owner, cast, catch, signature type...)
  without being defined in the app, the stubs or android.jar
  (`still_missing_samsung_framework_classes` must be empty; exceptions only via
  `scripts/check-allow.txt` with a reason).
- Every Samsung-only member of an AOSP class resolves against android.jar after the
  rewrite. Other unresolved framework members (AOSP hidden APIs) are listed for review.
- `aapt2 dump badging` shows no required `com.samsung.*` library.

## 5. Packaging
Old signature removed (META-INF/CERT.*, MANIFEST.MF). The zip is rebuilt with each
entry's original compression, `zipalign -P 16 4` (16 KB page alignment), and
apksigner signs it v2+v3 with the repo's keystore.
