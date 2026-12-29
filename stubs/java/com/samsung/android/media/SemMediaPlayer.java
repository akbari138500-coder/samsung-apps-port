package com.samsung.android.media;
import android.media.MediaPlayer;
import android.media.PlaybackParams;
import android.os.Handler;
import android.os.Looper;
import android.util.Log;
import java.io.FileDescriptor;
/** SemMediaPlayer on top of android.media.MediaPlayer (Samsung extras are no-ops). */
public class SemMediaPlayer {
    private final MediaPlayer mp = new MediaPlayer();
    private final Handler h = new Handler(Looper.myLooper() != null ? Looper.myLooper() : Looper.getMainLooper());
    private OnInitCompleteListener initL; private OnErrorListener errL; private OnInfoListener infoL;
    private OnPlaybackCompleteListener doneL; private OnSeekCompleteListener seekL;
    public SemMediaPlayer() {
        final SemMediaPlayer self = this;
        mp.setOnCompletionListener(new MediaPlayer.OnCompletionListener() { public void onCompletion(MediaPlayer m) { if (doneL != null) doneL.onPlaybackComplete(self); } });
        mp.setOnSeekCompleteListener(new MediaPlayer.OnSeekCompleteListener() { public void onSeekComplete(MediaPlayer m) { if (seekL != null) seekL.onSeekComplete(self); } });
        mp.setOnErrorListener(new MediaPlayer.OnErrorListener() { public boolean onError(MediaPlayer m, int w, int e) { return errL != null && errL.onError(self, w, e); } });
        mp.setOnInfoListener(new MediaPlayer.OnInfoListener() { public boolean onInfo(MediaPlayer m, int w, int e) { return infoL != null && infoL.onInfo(self, w, e); } });
    }
    public void init(FileDescriptor fd) {
        final SemMediaPlayer self = this;
        try {
            mp.setDataSource(fd); mp.prepare();
            h.post(new Runnable() { public void run() { if (initL != null) initL.onInitComplete(self, new TrackInfo[0]); } });
        } catch (Exception e) {
            Log.w("harkport", "SemMediaPlayer.init failed", e);
            h.post(new Runnable() { public void run() { if (errL != null) errL.onError(self, 1, -1004); } });
        }
    }
    public int getCurrentPosition() { try { return mp.getCurrentPosition(); } catch (Exception e) { return 0; } }
    public int getDuration() { try { return mp.getDuration(); } catch (Exception e) { return 0; } }
    public PlaybackParams getPlaybackParams() { try { return mp.getPlaybackParams(); } catch (Exception e) { return new PlaybackParams(); } }
    public void setPlaybackParams(PlaybackParams p) { try { mp.setPlaybackParams(p); } catch (Exception e) { Log.w("harkport", "setPlaybackParams", e); } }
    public void start() { try { mp.start(); } catch (Exception e) { Log.w("harkport", "start", e); } }
    public void pause() { try { mp.pause(); } catch (Exception e) { Log.w("harkport", "pause", e); } }
    public void reset() { try { mp.reset(); } catch (Exception e) {} }
    public void release() { try { mp.release(); } catch (Exception e) {} }
    public void seekTo(int ms) { try { mp.seekTo(ms); } catch (Exception e) {} }
    public void seekTo(int ms, int mode) { try { mp.seekTo((long) ms, mode); } catch (Exception e) { seekTo(ms); } }
    public void setBackgroundMusic(SemBackgroundMusic m) {}
    public boolean setParameter(int key, int value) { return false; }
    public boolean setParameter(int key, String value) { return false; }
    public void setOnErrorListener(OnErrorListener l) { errL = l; }
    public void setOnInfoListener(OnInfoListener l) { infoL = l; }
    public void setOnInitCompleteListener(OnInitCompleteListener l) { initL = l; }
    public void setOnPlaybackCompleteListener(OnPlaybackCompleteListener l) { doneL = l; }
    public void setOnSeekCompleteListener(OnSeekCompleteListener l) { seekL = l; }
    public static class TrackInfo { public TrackInfo() {} }
    public interface OnErrorListener { boolean onError(SemMediaPlayer p, int what, int extra); }
    public interface OnInfoListener { boolean onInfo(SemMediaPlayer p, int what, int extra); }
    public interface OnInitCompleteListener { void onInitComplete(SemMediaPlayer p, TrackInfo[] t); }
    public interface OnPlaybackCompleteListener { void onPlaybackComplete(SemMediaPlayer p); }
    public interface OnSeekCompleteListener { void onSeekComplete(SemMediaPlayer p); }
}
