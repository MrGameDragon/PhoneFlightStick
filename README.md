# Phone Flight Stick for X-Plane
把安卓手机变成 X-Plane&微软飞行 的飞行摇杆。非官方项目,与 X-Plane 开发商无关。
!!仅支持win11电脑
!!微软飞行仅支持蓝牙连接

## 安卓手机
## Wi-Fi
1. 电脑下载pc-server（For-wifi-connect）.exe文件并运行。
2. 手机打开 App(或浏览器),输入窗口显示的 IP。

## 蓝牙 (Android 9+)
1. 手机打开蓝牙，打开 App，点“用蓝牙连接”。
2. 允许权限和“可被发现”，停在操控界面。
3. 第一次使用时，电脑进入“设置 → 蓝牙和设备 → 添加设备”，选择你的手机蓝牙名称，两边确认配对码。
4. App 显示“蓝牙已连接”后，启动 X-Plane。
5. 打开 “Settings → Joystick”，Device 选 **XPlane Stick**。

**设置轴 (Xplane)**

关掉手机的倾斜操控，一次只动一个控件，看哪条蓝色进度条移动，再给那条轴选功能：

| 手机操作 | 选择 |
|---|---|
| 摇杆左右 | Roll |
| 摇杆上下 | Pitch |
| 油门条 | Throttle |
| 方向舵条 | Yaw |

方向反了就勾选 **Reverse Axis**。

**设置按钮**

点每一行的 **Edit**，搜索指令并选中：

| 按钮 | 功能 | 搜索指令 |
|---|---|---|
| Btn 0 | 起落架 | `landing_gear_toggle` |
| Btn 1 | 收襟翼 | `flaps_up` |
| Btn 2 | 放襟翼 | `flaps_down` |
| Btn 3 | 停机刹车 | `brakes_toggle_max` |
| Btn 4 | 配平抬头 | `pitch_trim_up` |
| Btn 5 | 配平低头 | `pitch_trim_down` |
| Btn 6 | 反推 | `thrust_reverse_toggle` |

按手机上的键时，对应编号会亮起，可以用来核对。全部设好后点 **Done**，先在地面上试一遍。

##**设置轴&按钮 (微软飞行)**
1. 进入 Settings（设置）→ Controls（控制），选 XPlane Stick。
2. 绑定轴，具体名称可能略有不同：
| 手机操作 | 搜索 |
|---|------|
| 摇杆左右 | ailerons axis |
| 摇杆上下 | elevator axis |
| 油门条 | throttle axis |
| 方向舵条 | rudder axis |

3. 绑定按钮：gear、flaps（decrease / increase）、parking brake、elevator trim（up / down）、reverse thrust。

## 苹果手机 （！！仅支持wifi连接）
用 Safari 打开网页版

1. 电脑运行 pc-server(For-wifi-connect).exe文件。
2. iPhone 连同一个 Wi-Fi。
3. Safari 打开 https://<<电脑IP>>:8443，遇到证书警告时选“显示详细信息”→“访问此网站”。
4. 点“倾斜操控”时，允许访问动作与方向传感器

## 安全提示
Wi-Fi 模式没有密码,同一网络的人可以操控;App 会信任你输入地址的自签名证书。只在自己的网络上使用。

## 测试情况
蓝牙连接在 HONOR 200 Smart (Android 15) 上可被 X-Plane 识别。其他功能和机型未充分测试。

# Phone Flight Stick for X-Plane
Turn your Android phone into an X-Plane&MSFS flight joystick. Unofficial project, not affiliated with X-Plane developers.
!!Only supports win11 computers
!!MSFS Only support Bluetooth connection

## Android phone
##Wi-Fi
1. Download the pc-server (For-wifi-connect).exe file on your computer and run it.
2. Open the App (or browser) on your mobile phone and enter the IP displayed in the window.

## Bluetooth (Android 9+)
1. Turn on Bluetooth on your phone, open the App, and click "Connect using Bluetooth".
2. Allow permissions and "discoverable" and stop at the control interface.
3. When using it for the first time, go to "Settings → Bluetooth and Devices → Add Device" on your computer, select your phone's Bluetooth name, and confirm the pairing code on both sides.
4. After the App displays "Bluetooth Connected", start X-Plane.
5. Open “Settings → Joystick” and select **XPlane Stick** for Device.

**Set Axis**

Turn off the tilt control of the phone, move only one control at a time, see which blue progress bar moves, and then select the function for that axis:

| Mobile operation | Selection |
|---|---|
| Joystick left and right | Roll |
| Joystick up and down | Pitch |
| Throttle strip | Throttle |
| Rudder strip | Yaw |

If the direction is reversed, check **Reverse Axis**.

**SETUP BUTTON**

Click **Edit** on each line, search for the command and select:

| Button | Function | Search command |
|---|---|---|
| Btn 0 | Landing gear | `landing_gear_toggle` |
| Btn 1 | Flaps up | `flaps_up` |
| Btn 2 | Flaps down | `flaps_down` |
| Btn 3 | Parking brake | `brakes_toggle_max` |
| Btn 4 | Trim up | `pitch_trim_up` |
| Btn 5 | Trim down | `pitch_trim_down` |
| Btn 6 | Reverse thrust | `thrust_reverse_toggle` |

When you press a key on your phone, the corresponding number will light up and can be used for verification. After setting everything, click **Done** and try it on the ground first.

## IOS mobile phone (!!Only supports wifi connection)
Open the web version in Safari

1. Run the pc-server(For-wifi-connect).exe file on the computer.
2. iPhone along with a Wi-Fi.
3. Open https://<<Computer IP>>:8443 in Safari, and select "Show details" → "Visit this website" when encountering a certificate warning.
4. Allow access to motion and direction sensors when clicking "Tilt Control"

## Safety Tips
Wi-Fi mode has no password and can be controlled by people on the same network; the App will trust the self-signed certificate of the address you enter. Only use on your own network.

## Test situation
Bluetooth connections are recognized by X-Plane on HONOR 200 Smart (Android 15). Other features and models have not been fully tested.
