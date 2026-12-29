package com.samsung.android.sdk.multiwindow;
import android.graphics.Rect;
public interface SMultiWindowListener {
    interface StateChangeListener { void onModeChanged(boolean m); void onSizeChanged(Rect r); void onZoneChanged(int z); }
}
