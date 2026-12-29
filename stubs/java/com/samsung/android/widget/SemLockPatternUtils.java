package com.samsung.android.widget;
import android.content.Context;
/** No Samsung lock pattern / Find My Mobile lock. */
public class SemLockPatternUtils {
    public SemLockPatternUtils(Context c) {}
    public boolean isFmmLockEnabled(int user) { return false; }
    public boolean isSecure(int user) { return false; }
}
