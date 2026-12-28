package x.stick;
import android.app.*; import android.bluetooth.*; import org.json.JSONObject; import android.os.*; import android.net.Uri; import android.net.http.SslError;
import android.webkit.*; import android.widget.EditText; import android.content.*; import android.view.WindowManager;
public class Main extends Activity {
  WebView web; String host = "";
  public void onCreate(Bundle b) {
    super.onCreate(b);
    getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
    web = new WebView(this); setContentView(web);
    web.getSettings().setJavaScriptEnabled(true);
    web.setWebViewClient(new WebViewClient() {
      public void onReceivedSslError(WebView v, SslErrorHandler h, SslError e) {
        // 只接受用户自己输入的那台电脑的自签名证书
        if (host.equals(Uri.parse(e.getUrl()).getHost())) h.proceed(); else h.cancel();
      }
      public void onReceivedError(WebView v, WebResourceRequest r, WebResourceError e) {
        if (r.isForMainFrame()) home("#fail");
      }
    });
    home("");
    checkUpdate();
  }
  static boolean newer(String a, String b) {
    String[] x = a.split("\\."), y = b.split("\\.");
    for (int i = 0; i < Math.max(x.length, y.length); i++) {
      int m = i < x.length ? Integer.parseInt(x[i]) : 0, n = i < y.length ? Integer.parseInt(y[i]) : 0;
      if (m != n) return m > n;
    }
    return false;
  }
  void checkUpdate() {
    new Thread() { public void run() {
      try {
        java.net.HttpURLConnection c = (java.net.HttpURLConnection) new java.net.URL(
          "https://api.github.com/repos/MrGameDragon/PhoneFlightStick/releases/latest").openConnection();
        c.setConnectTimeout(5000); c.setReadTimeout(5000);
        final JSONObject o = new JSONObject(new java.util.Scanner(c.getInputStream(), "UTF-8").useDelimiter("\\A").next());
        final String tag = o.getString("tag_name").replaceFirst("^[vV]", "");
        final String url = o.getString("html_url");
        String now = getPackageManager().getPackageInfo(getPackageName(), 0).versionName;
        if (!newer(tag, now) || !url.startsWith("https://github.com/")) return;
        runOnUiThread(new Runnable() { public void run() {
          if (isFinishing() || isDestroyed()) return;
          new AlertDialog.Builder(Main.this).setTitle("发现新版本 / Update available: " + tag)
            .setPositiveButton("下载 / Download", new DialogInterface.OnClickListener() {
              public void onClick(DialogInterface d, int w) { startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse(url))); }
            }).setNegativeButton("以后 / Later", null).show();
        } });
      } catch (Exception e) { /* 没网或还没有 Release 时不打扰用户 */ }
    } }.start();
  }
  void home(String hash) {
    web.removeJavascriptInterface("BT");
    web.addJavascriptInterface(this, "App");
    web.loadUrl("file:///android_asset/start.html" + hash);
  }
  @JavascriptInterface public String getLang() { return getPreferences(0).getString("lang", ""); }
  @JavascriptInterface public void setLang(String l) { getPreferences(0).edit().putString("lang", l).apply(); }
  @JavascriptInterface public String ip() { return getPreferences(0).getString("ip", ""); }
  @JavascriptInterface public void wifi(final String v) {
    runOnUiThread(new Runnable() { public void run() {
      host = v; getPreferences(0).edit().putString("ip", v).apply();
      web.removeJavascriptInterface("App");
      web.loadUrl("https://" + v + ":8443/#" + getLang());
    } });
  }
  @JavascriptInterface public void bluetooth() {
    runOnUiThread(new Runnable() { public void run() { startBt(); } });
  }
  public void onBackPressed() {
    if (web.getUrl() != null && web.getUrl().contains("start.html")) finish(); else recreate();
  }
  protected void onDestroy() {
    dead = true;
    if (hid != null) { hid.unregisterApp(); BluetoothAdapter.getDefaultAdapter().closeProfileProxy(19, hid); }
    super.onDestroy();
  }
  BluetoothHidDevice hid; BluetoothDevice pc; int buttons = 0; byte[] axes = {0, 0, -127, 0};
  void status(String t) { web.evaluateJavascript("window.st&&st('" + t + "')", null); }
  void startBt() {
    if (Build.VERSION.SDK_INT < 28) { toast("蓝牙模式需要 Android 9 以上 / Needs Android 9+"); return; }
    web.removeJavascriptInterface("App");
    web.addJavascriptInterface(this, "BT");
    web.loadUrl("file:///android_asset/index.html#" + getLang());
    if (Build.VERSION.SDK_INT >= 31) requestPermissions(new String[]{"android.permission.BLUETOOTH_CONNECT", "android.permission.BLUETOOTH_ADVERTISE"}, 1);
    else register();
  }
  public void onRequestPermissionsResult(int c, String[] p, int[] r) {
    if (r.length > 0 && r[0] == 0 && r[r.length - 1] == 0) register(); else toast("没有蓝牙权限,请重开应用并允许 / Bluetooth permission denied");
  }
  void toast(String t) { android.widget.Toast.makeText(this, t, 1).show(); }
  void register() {
    final BluetoothAdapter a = BluetoothAdapter.getDefaultAdapter();
    if (a == null || !a.isEnabled()) { toast("请先打开手机蓝牙,再重开应用 / Turn on Bluetooth, then reopen"); return; }
    a.getProfileProxy(this, new BluetoothProfile.ServiceListener() {
      public void onServiceDisconnected(int p) { hid = null; }
      public void onServiceConnected(int p, BluetoothProfile proxy) {
        hid = (BluetoothHidDevice) proxy;
        int[] d = {0x05,1,0x09,4,0xA1,1, 0x09,0x30,0x09,0x31,0x09,0x32,0x09,0x35,0x15,0x81,0x25,0x7F,0x75,8,0x95,4,0x81,2,
          0x05,9,0x19,1,0x29,8,0x15,0,0x25,1,0x75,1,0x95,8,0x81,2,0xC0};
        byte[] desc = new byte[d.length]; for (int i = 0; i < d.length; i++) desc[i] = (byte) d[i];
        boolean ok = hid.registerApp(new BluetoothHidDeviceAppSdpSettings("XPlane Stick", "flight stick", "x.stick", (byte) 1, desc), null, null,
          new java.util.concurrent.Executor() { public void execute(Runnable r) { runOnUiThread(r); } },
          new BluetoothHidDevice.Callback() {
            public void onAppStatusChanged(BluetoothDevice dev, boolean reg) {
              if (!reg) return;
              status("等待电脑连接"); retry();
              for (BluetoothDevice b : a.getBondedDevices())
                if (b.getBluetoothClass() != null && b.getBluetoothClass().getMajorDeviceClass() == 0x100) hid.connect(b);
              startActivity(new Intent(BluetoothAdapter.ACTION_REQUEST_DISCOVERABLE));
            }
            public void onConnectionStateChanged(BluetoothDevice dev, int st) {
              pc = st == 2 ? dev : null; status(st == 2 ? "蓝牙已连接" : "蓝牙未连接");
            }
          });
        if (!ok) toast("这台手机不支持蓝牙摇杆模式 / Bluetooth stick not supported");
      }
    }, 19);
  }
  boolean retrying = false, dead = false;
  void retry() {
    if (retrying) return; retrying = true;
    new Runnable() { public void run() {
      if (dead || hid == null) return;
      java.util.List<BluetoothDevice> on = hid.getConnectedDevices();
      if (!on.isEmpty()) pc = on.get(0);
      else {
        pc = null;
        for (BluetoothDevice b : BluetoothAdapter.getDefaultAdapter().getBondedDevices())
          if (b.getBluetoothClass() != null && b.getBluetoothClass().getMajorDeviceClass() == 0x100) hid.connect(b);
      }
      status(pc != null ? "蓝牙已连接" : "正在尝试连接电脑");
      web.postDelayed(this, 4000);
    } }.run();
  }
  static byte axis(double v) { return (byte) Math.round(Math.max(-1, Math.min(1, v)) * 127); }
  void report() {
    if (hid != null && pc != null) hid.sendReport(pc, 0, new byte[]{axes[0], axes[1], axes[2], axes[3], (byte) buttons});
  }
  @JavascriptInterface public void send(final String json) {
    runOnUiThread(new Runnable() { public void run() {
      try {
        JSONObject o = new JSONObject(json);
        if (o.has("cmd")) {
          final int bit = 1 << java.util.Arrays.asList("gear","flapsUp","flapsDown","brake","trimUp","trimDown","reverse").indexOf(o.getString("cmd"));
          buttons |= bit;
          web.postDelayed(new Runnable() { public void run() { buttons &= ~bit; report(); } }, 150);
        } else {
          axes[0] = axis(o.getDouble("roll")); axes[1] = axis(o.getDouble("pitch"));
          if (!o.isNull("thr")) axes[2] = axis(o.getDouble("thr") * 2 - 1);
          axes[3] = axis(o.getDouble("yaw"));
        }
        report();
      } catch (org.json.JSONException e) { }
    } });
  }
}
