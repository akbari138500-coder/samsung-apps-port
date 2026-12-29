package com.samsung.android.widget;
import android.view.View;
/** AOSP stub: One UI tip bubbles never show. */
public class SemTipPopup {
    public SemTipPopup(View parent) {}
    public SemTipPopup(View parent, int mode) {}
    public void setMessage(CharSequence m) {}
    public void setAction(CharSequence a, View.OnClickListener l) {}
    public void setExpanded(boolean e) {}
    public void setTargetPosition(int x, int y) {}
    public void setBackgroundColor(int c) {}
    public void setBorderColor(int c) {}
    public void setMessageTextColor(int c) {}
    public void setOnStateChangeListener(OnStateChangeListener l) {}
    public void show(int direction) {}
    public void update() {}
    public void dismiss(boolean anim) {}
    public boolean isShowing() { return false; }
    public interface OnStateChangeListener {}
}
