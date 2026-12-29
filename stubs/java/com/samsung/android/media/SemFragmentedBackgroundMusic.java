package com.samsung.android.media;
import java.io.FileDescriptor;
public class SemFragmentedBackgroundMusic extends SemBackgroundMusic {
    public SemFragmentedBackgroundMusic() {}
    public int addBody(FileDescriptor fd, int off, int len) { return 0; }
    public void setIntro(FileDescriptor fd, int off, int len) {}
    public void setPlaybackRule(int a, int b, boolean c) {}
}
