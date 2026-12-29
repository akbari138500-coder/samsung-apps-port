package com.samsung.android.feature;
/** AOSP stub: every Samsung floating feature is absent. */
public final class SemFloatingFeature {
    private static final SemFloatingFeature I = new SemFloatingFeature();
    private SemFloatingFeature() {}
    public static SemFloatingFeature getInstance() { return I; }
    public boolean getBoolean(String k) { return false; }
    public boolean getBoolean(String k, boolean d) { return d; }
    public int getInt(String k) { return 0; }
    public int getInt(String k, int d) { return d; }
    public String getString(String k) { return ""; }
    public String getString(String k, String d) { return d; }
}
