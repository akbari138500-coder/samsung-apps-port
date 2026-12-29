package com.samsung.android.sepunion;
import android.app.PendingIntent;
import android.content.IntentFilter;
import android.net.Uri;
import java.util.List;
/** Never returned on AOSP; no-ops. */
public class SemEventDelegationManager {
    protected SemEventDelegationManager() {}
    public void registerContentUri(Uri u, PendingIntent p) {}
    public void registerPendingIntent(IntentFilter f, PendingIntent p, int a, List l) {}
}
