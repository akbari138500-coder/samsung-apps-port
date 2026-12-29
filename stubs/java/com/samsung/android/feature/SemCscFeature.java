package com.samsung.android.feature;
/** AOSP stub: no carrier (CSC) features. */
public final class SemCscFeature {
    private static final SemCscFeature I = new SemCscFeature();
    private SemCscFeature() {}
    public static SemCscFeature getInstance() { return I; }
    public boolean getBoolean(String k) { return false; }
    public boolean getBoolean(String k, boolean d) { return d; }
    public int getInt(String k) { return 0; }
    public int getInt(String k, int d) { return d; }
    public String getString(String k) { return ""; }
    public String getString(String k, String d) { return d; }
}
