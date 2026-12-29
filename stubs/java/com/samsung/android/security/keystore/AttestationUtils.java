package com.samsung.android.security.keystore;
import java.security.Key;
import java.security.KeyPair;
import java.security.ProviderException;
import java.security.cert.Certificate;
/** Samsung key attestation (SAK): unavailable. The constructor throws, which the app's
 *  KmxFaultBarrier turns into "attestation not supported" (field stays null). Every method
 *  also throws in case an instance is ever made. */
public class AttestationUtils {
    public AttestationUtils() { throw new UnsupportedOperationException("Samsung attestation not available"); }
    private static ProviderException na() { return new ProviderException("Samsung attestation not available"); }
    public Iterable attestDevice(AttestParameterSpec s) throws DeviceIdAttestationException { throw new DeviceIdAttestationException("Samsung attestation not available"); }
    public void deleteKey(String alias) { throw na(); }
    public KeyPair generateKeyPair(AttestParameterSpec s) { throw na(); }
    public KeyPair generateKeyPair(String alias, byte[] challenge) { throw na(); }
    public Certificate[] getCertificateChain(String alias) { return null; }
    public Key getKey(String alias) { return null; }
    public void storeCertificateChain(String alias, Iterable chain) { throw na(); }
}
