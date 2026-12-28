package android.bluetooth;
public abstract class BluetoothHidDevice implements BluetoothProfile {
  public static abstract class Callback {
    public void onAppStatusChanged(BluetoothDevice d, boolean r) {}
    public void onConnectionStateChanged(BluetoothDevice d, int s) {}
  }
  public boolean unregisterApp() { return false; }
  public boolean sendReport(BluetoothDevice d, int id, byte[] b) { return false; }
  public boolean connect(BluetoothDevice d) { return false; }
  public boolean registerApp(BluetoothHidDeviceAppSdpSettings s, BluetoothHidDeviceAppQosSettings i, BluetoothHidDeviceAppQosSettings o, java.util.concurrent.Executor e, Callback c) { return false; }
}
