package android.os;
import java.util.Locale;
/** AOSP stub: no Samsung system properties; return caller defaults. */
public final class SemSystemProperties {
    private SemSystemProperties() {}
    public static String get(String k) { return ""; }
    public static String get(String k, String def) { return def; }
    public static int getInt(String k, int def) { return def; }
    public static long getLong(String k, long def) { return def; }
    public static boolean getBoolean(String k, boolean def) { return def; }
    public static String getSalesCode() { return ""; }
    public static String getCountryCode() { return ""; }
    public static String getCountryIso() { return Locale.getDefault().getCountry(); }
}
