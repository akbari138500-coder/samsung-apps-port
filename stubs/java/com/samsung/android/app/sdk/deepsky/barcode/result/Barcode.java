package com.samsung.android.app.sdk.deepsky.barcode.result;
import android.graphics.Point;
import android.graphics.Rect;
/** Plain data holder (the Samsung barcode engine itself is absent). */
public class Barcode {
    private final String value; private final Rect rect; private final Point[] poly; private final ActionUIResource ui;
    public Barcode(String value, Rect rect, Point[] poly, ActionUIResource ui) {
        this.value = value; this.rect = rect; this.poly = poly == null ? new Point[0] : poly; this.ui = ui == null ? new ActionUIResource() : ui;
    }
    /** Kotlin default-arguments constructor, referenced as-is by the app. */
    public Barcode(String value, Rect rect, Point[] poly, ActionUIResource ui, int mask, kotlin.jvm.internal.DefaultConstructorMarker m) {
        this(value, rect, poly, ui);
    }
    public String getValue() { return value; }
    public Rect getRect() { return rect; }
    public Point[] getPoly() { return poly; }
    public ActionUIResource getUiResource() { return ui; }
}
