package com.samsung.android.app.sdk.deepsky.barcode.result;
import java.util.ArrayList;
import java.util.List;
public class ActionUIResource {
    private final String title, body; private final List actions;
    public ActionUIResource() { this("", "", new ArrayList()); }
    public ActionUIResource(String title, String body, List actions) { this.title = title; this.body = body; this.actions = actions == null ? new ArrayList() : actions; }
    public List getActions() { return actions; }
    public String getBody() { return body; }
    public String getTitle() { return title; }
}
