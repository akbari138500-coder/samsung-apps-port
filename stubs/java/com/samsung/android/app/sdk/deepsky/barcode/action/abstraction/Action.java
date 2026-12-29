package com.samsung.android.app.sdk.deepsky.barcode.action.abstraction;
import android.content.Intent;
public abstract class Action {
    public Action() {}
    public boolean execute() { return false; }
    public Intent getIntent() { return null; }
    public int getTitleId() { return 0; }
}
