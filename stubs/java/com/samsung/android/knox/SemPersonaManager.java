package com.samsung.android.knox;
import android.content.Context;
import android.os.Bundle;
import java.util.ArrayList;
import java.util.List;
/** AOSP stub: no Knox / Secure Folder. */
public class SemPersonaManager {
    public static boolean isKnoxId(int id) { return false; }
    public static boolean isSecureFolderId(int id) { return false; }
    public static Bundle getKnoxInfoForApp(Context c) { return new Bundle(); }
    public static Bundle getKnoxInfoForApp(Context c, String s) { return new Bundle(); }
    public List getKnoxIds(boolean b) { return new ArrayList(); }
    public ArrayList getMoveToKnoxMenuList(Context c) { return new ArrayList(); }
}
