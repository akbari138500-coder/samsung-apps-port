package android.app;
/** Samsung task manager: absent. Callbacks are never registered. */
public class SemActivityTaskManager {
    private static final SemActivityTaskManager I = new SemActivityTaskManager();
    protected SemActivityTaskManager() {}
    public static SemActivityTaskManager getInstance() { return I; }
    public boolean registerTaskChangeCallback(SemTaskChangeCallback cb) { return false; }
    public boolean unregisterTaskChangeCallback(SemTaskChangeCallback cb) { return false; }
}
