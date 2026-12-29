package harkport;
import android.os.Environment;
import android.util.Log;
/** Diagnostic markers injected by scripts/patches.py (logcat tag "harkport"). */
public final class Diag {
    private Diag() {}
    public static void mark(String where) {
        boolean all;
        try { all = Environment.isExternalStorageManager(); } catch (Throwable t) { all = false; }
        Log.i("harkport", where + " allFilesAccess=" + all + " thread=" + Thread.currentThread().getName());
    }
}
