package android.view;
import android.graphics.Bitmap;
/** AOSP stub: Samsung window blur info; never applied (View.semSetBlurInfo is a no-op). */
public final class SemBlurInfo {
    SemBlurInfo() {}
    public static final class Builder {
        public Builder(int mode) {}
        public Builder setBackgroundColor(int c) { return this; }
        public Builder setBackgroundCornerRadius(float r) { return this; }
        public Builder setBackgroundCornerRadius(float a, float b, float c, float d) { return this; }
        public Builder setBitmap(Bitmap b) { return this; }
        public Builder setCanvasScale(int s) { return this; }
        public Builder setColorCurve(float a, float b, float c, float d, float e, float f) { return this; }
        public Builder setColorCurvePreset(int p) { return this; }
        public Builder setRadius(int r) { return this; }
        public SemBlurInfo build() { return new SemBlurInfo(); }
    }
}
