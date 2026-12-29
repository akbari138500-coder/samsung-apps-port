package com.samsung.android.camera.iris;
import android.os.Binder;
import android.os.IBinder;
import android.os.IInterface;
public interface IIrisServiceReceiver extends IInterface {
    abstract class Stub extends Binder implements IIrisServiceReceiver {
        public Stub() {}
        public IBinder asBinder() { return this; }
        public static IIrisServiceReceiver asInterface(IBinder b) { return null; }
    }
}
