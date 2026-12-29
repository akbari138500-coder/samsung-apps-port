package com.samsung.android.cover;
import android.content.ComponentName;
import android.os.Binder;
import android.os.Bundle;
import android.os.IBinder;
import android.os.IInterface;
import android.os.RemoteException;
/** Cover service: absent (asInterface always returns null). */
public interface ICoverManager extends IInterface {
    void addLedNotification(Bundle b) throws RemoteException;
    void disableCoverManager(boolean d, IBinder t, String s) throws RemoteException;
    boolean disableLcdOffByCover(IBinder t, ComponentName c) throws RemoteException;
    boolean enableLcdOffByCover(IBinder t, ComponentName c) throws RemoteException;
    CoverState getCoverState() throws RemoteException;
    boolean isCoverManagerDisabled() throws RemoteException;
    void registerCallback(IBinder t, ComponentName c) throws RemoteException;
    void registerListenerCallback(IBinder t, ComponentName c, int type) throws RemoteException;
    void registerNfcTouchListenerCallback(int type, IBinder t, ComponentName c) throws RemoteException;
    void removeLedNotification(Bundle b) throws RemoteException;
    void sendDataToCover(int cmd, byte[] d) throws RemoteException;
    void sendDataToNfcLedCover(int cmd, byte[] d) throws RemoteException;
    void sendSystemEvent(Bundle b) throws RemoteException;
    boolean unregisterCallback(IBinder t) throws RemoteException;
    boolean unregisterNfcTouchListenerCallback(IBinder t) throws RemoteException;
    abstract class Stub extends Binder implements ICoverManager {
        public Stub() {}
        public IBinder asBinder() { return this; }
        public static ICoverManager asInterface(IBinder b) { return null; }
    }
}
