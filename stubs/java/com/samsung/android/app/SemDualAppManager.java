package com.samsung.android.app;
/** AOSP stub: no Samsung Dual Messenger profile. */
public final class SemDualAppManager {
    private SemDualAppManager() {}
    public static boolean isDualAppId(int id) { return false; }
    public static int getDualAppProfileId() { return -10000; }
    public static String[] getAllWhitelistedPackages() { return new String[0]; }
}
