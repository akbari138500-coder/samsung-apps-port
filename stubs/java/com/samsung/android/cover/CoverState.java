package com.samsung.android.cover;
import android.graphics.Rect;
/** No cover attached. */
public class CoverState {
    public boolean attached = false, fakeCover = false, switchState = true;
    public int color = 0, fotaMode = 0, heightPixel = 0, widthPixel = 0, model = 0, type = 2; // 2 = TYPE_NONE
    public CoverState() {}
    public String getSmartCoverAppUri() { return null; }
    public Rect getVisibleRect() { return new Rect(); }
}
