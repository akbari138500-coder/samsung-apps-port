package com.samsung.android.knox;
import android.net.Uri;
import java.util.List;
/** Knox remote content (Secure Folder move): absent, "rcp" service is null on AOSP. */
public class SemRemoteContentManager {
    protected SemRemoteContentManager() {}
    public long moveFiles(int to, List a, List b, int user) { return -1L; }
    public long moveFiles(int to, Uri uri, int a, int b) { return -1L; }
}
