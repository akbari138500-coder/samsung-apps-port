package com.samsung.android.knox;
import android.content.Context;
import android.os.Bundle;
/** No Knox/MDM: no application restrictions. */
public class SemEnterpriseDeviceManager {
    protected SemEnterpriseDeviceManager() {}
    public static SemEnterpriseDeviceManager getInstance(Context c) { return new SemEnterpriseDeviceManager(); }
    public Bundle getApplicationRestrictions(String pkg, int user) { return new Bundle(); }
}
