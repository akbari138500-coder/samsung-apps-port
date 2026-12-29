package com.samsung.android.view;
import android.content.ComponentName;
import android.os.Handler;
/** AOSP stub: not a foldable, no system key hooks. */
public final class SemWindowManager {
    private static final SemWindowManager I = new SemWindowManager();
    private SemWindowManager() {}
    public static SemWindowManager getInstance() { return I; }
    public boolean isFolded() { return false; }
    public void registerFoldStateListener(FoldStateListener l, Handler h) {}
    public void unregisterFoldStateListener(FoldStateListener l) {}
    public void registerSystemKeyEvent(int key, ComponentName cn, int flags) {}
    public void unregisterSystemKeyEvent(int key, ComponentName cn) {}
    public interface FoldStateListener {}
}
