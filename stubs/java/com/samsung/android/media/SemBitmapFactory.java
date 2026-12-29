package com.samsung.android.media;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import java.io.FileDescriptor;
/** Delegates to android.graphics.BitmapFactory. */
public final class SemBitmapFactory {
    private SemBitmapFactory() {}
    public static Bitmap decodeFile(String p, BitmapFactory.Options o) { return BitmapFactory.decodeFile(p, o); }
    public static Bitmap decodeFileDescriptor(FileDescriptor fd, BitmapFactory.Options o) { return BitmapFactory.decodeFileDescriptor(fd, null, o); }
    public static Bitmap decodeThumbnailFile(String p, BitmapFactory.Options o) { return BitmapFactory.decodeFile(p, o); }
}
