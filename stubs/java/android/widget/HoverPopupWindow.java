package android.widget;
import android.view.View;
/** Samsung air-view hover popup: never shown. */
public class HoverPopupWindow {
    public HoverPopupWindow() {}
    public void setContent(View v) {}
    public void setContent(CharSequence s) {}
    public void setPopupGravity(int g) {}
    public void setPopupPosOffset(int x, int y) {}
    public void show(int type) {}
    public void dismiss() {}
    public interface HoverPopupListener { boolean onSetContentView(View v, HoverPopupWindow w); }
}
