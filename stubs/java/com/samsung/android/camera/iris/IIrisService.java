package com.samsung.android.camera.iris;
import android.os.Binder;
import android.os.Bundle;
import android.os.IBinder;
import android.os.IInterface;
import android.os.RemoteException;
import java.util.List;
/** Iris service: absent (asInterface always returns null). */
public interface IIrisService extends IInterface {
    void authenticate(IBinder a, IBinder b, int c, int d, int e, int f, long g, int h, IIrisServiceReceiver r, int i, String s, Bundle bu, byte[] by) throws RemoteException;
    void cancelAuthentication(IBinder a, String s) throws RemoteException;
    void enableIRImageCallback(int a, String s, int b) throws RemoteException;
    List getEnrolledIrises(int a, String s) throws RemoteException;
    boolean hasDisabledIrises(int a, String s) throws RemoteException;
    boolean hasEnrolledIrises(int a, String s) throws RemoteException;
    boolean isHardwareDetected(long a, String s) throws RemoteException;
    int request(IBinder a, int b, byte[] c, byte[] d, int e, int f, IIrisServiceReceiver r) throws RemoteException;
    void setIrisViewType(int a, String s, int b) throws RemoteException;
    abstract class Stub extends Binder implements IIrisService {
        public Stub() {}
        public IBinder asBinder() { return this; }
        public static IIrisService asInterface(IBinder b) { return null; }
    }
}
