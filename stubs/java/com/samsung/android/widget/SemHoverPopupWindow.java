package com.samsung.android.widget;
import android.view.View;
/** AOSP stub: S Pen hover popups never show. */
public class SemHoverPopupWindow {
    public SemHoverPopupWindow() {}
    public SemHoverPopupWindow(View anchor) {}
    public void setContent(View v) {}
    public void setContent(CharSequence s) {}
    public void setGravity(int g) {}
    public void setOffset(int x, int y) {}
    public void setHoverDetectTime(int ms) {}
    public void setTouchable(boolean t) {}
    public void setOnSetContentViewListener(OnSetContentViewListener l) {}
    public void show() {}
    public void dismiss() {}
    public boolean isShowing() { return false; }
    public interface OnSetContentViewListener {}
}
