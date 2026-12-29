package com.samsung.android.os;
public final class SemTemperatureManager {
    private SemTemperatureManager() {}
    public static Thermistor getThermistor(int type) { return new Thermistor(); }
    public static final class Thermistor {
        public int getTemperature() { return 300; /* 30.0 C in tenths */ }
    }
}
