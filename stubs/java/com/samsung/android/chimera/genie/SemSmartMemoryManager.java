package com.samsung.android.chimera.genie;
import android.content.Context;
/** Samsung smart memory (Chimera): absent, all calls are no-ops. */
public class SemSmartMemoryManager {
    protected SemSmartMemoryManager() {}
    public static SemSmartMemoryManager getInstance(Context c) { return new SemSmartMemoryManager(); }
    public void prepare() {}
    public void release() {}
    public void request(SemMemRequest r) {}
}
