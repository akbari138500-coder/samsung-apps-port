package com.samsung.android.media;
import java.io.File;
/** Samsung extended JPEG/MP4 data blocks: not supported. */
public final class SemExtendedFormat {
    private SemExtendedFormat() {}
    public static boolean hasData(File f, String key) { return false; }
    public static int addData(File f, String key, byte[] data, int a, int b) { return -1; }
}
