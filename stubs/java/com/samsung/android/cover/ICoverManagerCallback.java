package com.samsung.android.cover;
import android.os.Binder;
import android.os.IBinder;
import android.os.IInterface;
public interface ICoverManagerCallback extends IInterface {
    abstract class Stub extends Binder implements ICoverManagerCallback {
        public Stub() {}
        public IBinder asBinder() { return this; }
        public static ICoverManagerCallback asInterface(IBinder b) { return null; }
    }
}
