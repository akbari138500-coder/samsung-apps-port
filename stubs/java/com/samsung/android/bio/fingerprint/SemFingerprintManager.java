package com.samsung.android.bio.fingerprint;
import android.content.Context;
import android.os.Bundle;
import android.os.CancellationSignal;
import android.os.Handler;
import android.os.Looper;
import java.util.ArrayList;
import java.util.List;
/** Samsung fingerprint API: no hardware, nothing enrolled. */
public class SemFingerprintManager {
    public static final int FINGERPRINT_ERROR_HW_UNAVAILABLE = 1;
    protected SemFingerprintManager() {}
    public static SemFingerprintManager createInstance(Context c) { return new SemFingerprintManager(); }
    public static SemFingerprintManager getInstance(Context c) { return new SemFingerprintManager(); }
    public boolean isHardwareDetected() { return false; }
    public boolean hasEnrolledFingerprints() { return false; }
    public List getEnrolledFingerprints() { return new ArrayList(); }
    public void authenticate(CryptoObject crypto, CancellationSignal cancel, final AuthenticationCallback cb, Handler h, int flags, Bundle b) {
        if (cb == null) return;
        Handler hh = h != null ? h : new Handler(Looper.getMainLooper());
        hh.post(new Runnable() { public void run() { cb.onAuthenticationError(FINGERPRINT_ERROR_HW_UNAVAILABLE, "Fingerprint hardware not available"); } });
    }
    public static class CryptoObject { public CryptoObject() {} }
    public static class AuthenticationResult { public AuthenticationResult() {} }
    public static class AuthenticationCallback {
        public AuthenticationCallback() {}
        public void onAuthenticationError(int code, CharSequence msg) {}
        public void onAuthenticationHelp(int code, CharSequence msg) {}
        public void onAuthenticationSucceeded(AuthenticationResult r) {}
        public void onAuthenticationFailed() {}
    }
}
