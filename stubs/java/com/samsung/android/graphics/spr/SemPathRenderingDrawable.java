package com.samsung.android.graphics.spr;
import android.graphics.Bitmap;
import android.graphics.drawable.Drawable;
/** Never created on AOSP (only instanceof/cast checks against it). */
public abstract class SemPathRenderingDrawable extends Drawable {
    protected SemPathRenderingDrawable() {}
    public Bitmap getBitmap() { return null; }
}
