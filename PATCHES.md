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
- My Files: no required Samsung library, so no manifest change.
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
Other Samsung framework classes (cover, iris, fingerprint, clipboard, media player,
smart memory, ...) are left unresolved on purpose. ART only fails when such code
actually runs, and it all sits behind the SEM_INT=0 or feature checks above.
`check-report.json` lists them.

## 4. Static checks (`scripts/check.py`, fail the build)
- Every reference to a stubbed class resolves to a member that the stub defines.
- No framework `sem*` / `SEM_*` reference is left.
- `aapt2 dump badging` shows no required `com.samsung.*` library.

## 5. Packaging
Old signature removed (META-INF/CERT.*, MANIFEST.MF). The zip is rebuilt with each
entry's original compression, `zipalign -P 16 4` (16 KB page alignment), and
apksigner signs it v2+v3 with the repo's keystore.
