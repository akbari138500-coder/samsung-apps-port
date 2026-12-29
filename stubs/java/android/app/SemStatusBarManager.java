package android.app;
/** Never returned by getSystemService on AOSP; methods are no-ops. */
public class SemStatusBarManager {
    protected SemStatusBarManager() {}
    public void collapsePanels() {}
    public void disable(int what) {}
    public boolean isPanelExpanded() { return false; }
}
