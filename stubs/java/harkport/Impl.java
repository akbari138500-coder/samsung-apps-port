package harkport;

import android.app.Activity;
import android.content.ComponentName;
import android.content.ContentResolver;
import android.content.Context;
import android.content.pm.ApplicationInfo;
import android.content.pm.PackageManager;
import android.content.pm.SemUserInfo;
import android.graphics.drawable.Drawable;
import android.hardware.display.DisplayManager;
import android.hardware.display.SemWifiDisplayStatus;
import android.hardware.input.InputManager;
import android.media.AudioManager;
import android.media.MediaPlayer;
import android.os.Binder;
import android.os.Process;
import android.os.UserHandle;
import android.os.UserManager;
import android.os.VibrationEffect;
import android.os.storage.StorageVolume;
import android.provider.Settings;
import android.view.View;
import android.view.ViewGroup;
import android.view.accessibility.AccessibilityManager;
import android.view.inputmethod.InputMethodManager;
import com.samsung.android.widget.SemHoverPopupWindow;
import java.io.File;
import java.util.ArrayList;
import java.util.List;

/** AOSP-only replacements for Samsung framework additions (sem* methods/fields).
 *  Every method is static and takes the original receiver as first argument. */
public final class Impl {
    private Impl() {}
    private static final int PER_USER_RANGE = 100000;

    public static final UserHandle UH_SEM_OWNER = UserHandle.getUserHandleForUid(0);
    public static final UserHandle UH_SEM_ALL = UserHandle.getUserHandleForUid(-1 * PER_USER_RANGE);
    public static final UserHandle UH_SEM_CURRENT = UserHandle.getUserHandleForUid(-2 * PER_USER_RANGE);
    public static final UserHandle UH_SEM_CURRENT_OR_SELF = UserHandle.getUserHandleForUid(-3 * PER_USER_RANGE);

    // UserHandle.hashCode() returns the user id on AOSP.
    public static int uhId(UserHandle h) { return h == null ? 0 : h.hashCode(); }
    public static int myUserId() { return Process.myUserHandle().hashCode(); }
    public static int callingUserId() { return Binder.getCallingUid() / PER_USER_RANGE; }
    public static UserHandle uhOf(int id) { return UserHandle.getUserHandleForUid(id * PER_USER_RANGE); }

    public static SemUserInfo semGetSemUserInfo(UserManager um, int id) { return new SemUserInfo(id); }
    public static List semGetUsers(UserManager um) {
        ArrayList<SemUserInfo> l = new ArrayList<>(); l.add(new SemUserInfo(myUserId())); return l;
    }

    public static String volumePath(StorageVolume v) {
        if (v == null) return null;
        try { File f = v.getDirectory(); return f == null ? null : f.getPath(); } catch (Throwable t) { return null; }
    }

    public static int settingsSystemGetIntForUser(ContentResolver cr, String name, int def, int user) {
        try { return Settings.System.getInt(cr, name, def); } catch (Throwable t) { return def; }
    }

    public static Context createPackageContextAsUser(Context c, String pkg, int flags, UserHandle u) throws PackageManager.NameNotFoundException {
        return c.createPackageContext(pkg, flags);
    }

    public static Drawable iconTray(PackageManager pm, String pkg, int mode) {
        try { return pm.getApplicationIcon(pkg); } catch (Throwable t) { return pm.getDefaultActivityIcon(); }
    }
    public static Drawable iconTray(PackageManager pm, ApplicationInfo ai, int mode) {
        try { return pm.getApplicationIcon(ai); } catch (Throwable t) { return pm.getDefaultActivityIcon(); }
    }

    /** View.getHoverPopupWindow() (Samsung): a popup object whose methods do nothing. */
    public static android.widget.HoverPopupWindow hoverPopupWindow(View v) { return new android.widget.HoverPopupWindow(); }
    public static SemHoverPopupWindow hoverPopup(View v, boolean create) { return new SemHoverPopupWindow(v); }

    public static VibrationEffect createWaveform(int index, int repeat, android.os.VibrationEffect$SemMagnitudeType type) {
        return VibrationEffect.createPredefined(VibrationEffect.EFFECT_CLICK);
    }

    public static int identityInt(int i) { return i; }
    public static int audioStreamType(AudioManager am, int t) { return t; }
    public static int audioStreamType(int t) { return t; }
    public static float situationVolume(AudioManager am, int a, int b) { return 1.0f; }
    public static SemWifiDisplayStatus wifiDisplayStatus(DisplayManager dm) { return new SemWifiDisplayStatus(); }
    public static void mediaSeekTo(MediaPlayer mp, int ms, int mode) { try { mp.seekTo(ms); } catch (Throwable ignored) {} }
    public static boolean allowStorageCard(android.app.admin.DevicePolicyManager dpm, ComponentName cn) { return true; }
    public static boolean screenReaderEnabled(AccessibilityManager am) {
        try { return am.isEnabled() && am.isTouchExplorationEnabled(); } catch (Throwable t) { return false; }
    }
    public static int lidState(InputManager im) { return -1; /* LID_ABSENT */ }
    public static void overridePendingTransition(Activity a, int enter, int exit) {
        try { a.overridePendingTransition(enter, exit); } catch (Throwable ignored) {}
    }
    public static void setMarginsRelative(ViewGroup.MarginLayoutParams lp, int start, int top, int end, int bottom) {
        lp.setMarginStart(start); lp.topMargin = top; lp.setMarginEnd(end); lp.bottomMargin = bottom;
    }
    public static boolean imeShown(InputMethodManager imm) {
        try { return imm.isAcceptingText(); } catch (Throwable t) { return false; }
    }
}
