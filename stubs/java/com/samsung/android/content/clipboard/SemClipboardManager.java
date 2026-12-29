package com.samsung.android.content.clipboard;
import android.content.Context;
import com.samsung.android.content.clipboard.data.SemClipData;
import java.util.ArrayList;
import java.util.List;
/** Samsung clipboard panel: absent ("semclipboard" service is null on AOSP). */
public class SemClipboardManager {
    protected SemClipboardManager() {}
    public void addClip(Context c, SemClipData d, OnAddClipResultListener l) {}
    public void dismissDialog() {}
    public void showDialog() {}
    public void filterClip(int type, OnPasteListener l) {}
    public List getClips() { return new ArrayList(); }
    public int getCount() { return 0; }
    public SemClipData getLatestClip(int type) { return null; }
    public boolean isEnabled() { return false; }
    public boolean isShowing() { return false; }
    public interface OnPasteListener { void onPaste(SemClipData d); }
    public interface OnAddClipResultListener {}
}
