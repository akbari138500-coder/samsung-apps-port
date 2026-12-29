package com.samsung.android.os;
import android.content.Context;
/** AOSP stub: no Samsung CPU/GPU boost; all calls are no-ops. */
public class SemDvfsManager {
    public static SemDvfsManager createInstance(Context c, int type) { return new SemDvfsManager(); }
    public static SemDvfsManager createInstance(Context c, String name) { return new SemDvfsManager(); }
    public void acquire() {}
    public void acquire(int ms) {}
    public void release() {}
    public void setHint(int h) {}
    public void setDvfsValue(int v) {}
    public boolean checkHintSupported(int h) { return false; }
    public int[] getSupportedFrequencyForSsrm() { return new int[0]; }
}
