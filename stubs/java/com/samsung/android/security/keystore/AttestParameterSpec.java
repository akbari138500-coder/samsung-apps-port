package com.samsung.android.security.keystore;
import android.security.keystore.KeyGenParameterSpec;
public class AttestParameterSpec {
    private AttestParameterSpec() {}
    public static class Builder {
        public Builder(String alias, byte[] challenge) {}
        public Builder setAlgorithm(String a) { return this; }
        public Builder setDeviceAttestation(boolean b) { return this; }
        public Builder setKeyGenParameterSpec(KeyGenParameterSpec s) { return this; }
        public Builder setVerifiableIntegrity(boolean b) { return this; }
        public AttestParameterSpec build() { return new AttestParameterSpec(); }
    }
}
