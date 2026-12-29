package com.samsung.audio;
import android.content.Context;
import android.view.MotionEvent;
/** AOSP stub of Samsung's pen sound engine: reports unsupported. */
public class SmpsManager {
    public static boolean isSupport = false;
    public SmpsManager(Context c) {}
    public void generateSound(MotionEvent e) {}
    public int getPenIndex(int i) { return 0; }
    public boolean setActivePen(int i) { return false; }
    public boolean setThickness(double d) { return false; }
    public void onDestroy() {}
}
