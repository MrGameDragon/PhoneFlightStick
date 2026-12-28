import asyncio, datetime, ipaddress, json, socket, ssl, struct, time
from pathlib import Path
from aiohttp import web, WSMsgType
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa

HERE = Path(__file__).parent
XPLANE = ("127.0.0.1", 49000)
PORT = 8443
udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

AXES = {
    "pitch": "sim/joystick/yoke_pitch_ratio",
    "roll": "sim/joystick/yoke_roll_ratio",
    "yaw": "sim/joystick/yoke_heading_ratio",
}
THROTTLE = "sim/cockpit2/engine/actuators/throttle_ratio_all"
COMMANDS = {
    "reverse": "sim/engines/thrust_reverse_toggle",
    "gear": "sim/flight_controls/landing_gear_toggle",
    "flapsUp": "sim/flight_controls/flaps_up",
    "flapsDown": "sim/flight_controls/flaps_down",
    "brake": "sim/flight_controls/brakes_toggle_max",
    "trimUp": "sim/flight_controls/pitch_trim_up",
    "trimDown": "sim/flight_controls/pitch_trim_down",
}
clients = {}  # websocket -> time of last message


def dref(name, value):
    udp.sendto(struct.pack("<5sf500s", b"DREF\0", value, name.encode()), XPLANE)


def release():
    for name in AXES.values():
        dref(name, 0.0)
    dref("sim/operation/override/override_joystick", 0)


ATTITUDE = ("sim/flightmodel/position/theta", "sim/flightmodel/position/phi")  # 俯仰, 坡度


async def attitude():
    """向 X-Plane 订阅飞机姿态,转发给手机。"""
    att, got, asked = [0.0, 0.0], 0.0, 0.0
    udp.setblocking(False)
    while True:
        await asyncio.sleep(0.05)
        if not clients:
            continue
        try:
            if time.time() - asked > 2:  # 定期重新订阅,X-Plane 重启后也能恢复
                asked = time.time()
                for i, name in enumerate(ATTITUDE):
                    udp.sendto(struct.pack("<5sii400s", b"RREF\0", 20, i, name.encode()), XPLANE)
            while True:
                data = udp.recv(2048)
                if data[:4] == b"RREF":
                    for offset in range(5, len(data) - 7, 8):
                        i, value = struct.unpack_from("<if", data, offset)
                        if i in (0, 1):
                            att[i], got = value, time.time()
        except OSError:  # 暂时没有数据,或 X-Plane 没开
            pass
        if time.time() - got < 1:
            for ws in list(clients):
                try:
                    await ws.send_json({"att": att})
                except (ConnectionError, RuntimeError):
                    pass


async def index(request):
    return web.FileResponse(HERE / "index.html")


async def socket_handler(request):
    ws = web.WebSocketResponse(heartbeat=5)
    await ws.prepare(request)
    print("手机已连接")
    clients[ws] = time.time()
    try:
        async for msg in ws:
            if msg.type != WSMsgType.TEXT:
                continue
            data = json.loads(msg.data)
            clients[ws] = time.time()
            if "cmd" in data:
                if data["cmd"] in COMMANDS:
                    udp.sendto(b"CMND\0" + COMMANDS[data["cmd"]].encode() + b"\0", XPLANE)
                continue
            dref("sim/operation/override/override_joystick", 1)
            for key, name in AXES.items():
                dref(name, max(-1.0, min(1.0, float(data[key]))))
            if data.get("thr") is not None:
                dref(THROTTLE, max(0.0, min(1.0, float(data["thr"]))))
    finally:
        clients.pop(ws, None)
        release()
        print("手机已断开")
    return ws


async def watchdog(app):
    async def loop():
        stale = False
        while True:
            await asyncio.sleep(0.5)
            now_stale = bool(clients) and all(time.time() - t > 1 for t in clients.values())
            if now_stale and not stale:
                release()  # 手机锁屏或信号中断时交还控制权
            stale = now_stale
    task = asyncio.create_task(loop())
    reader = asyncio.create_task(attitude())
    yield
    task.cancel()
    reader.cancel()
    release()


def local_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


def make_cert(ip):
    """手机浏览器要求 HTTPS 才允许读取倾斜传感器,所以生成自签名证书。"""
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    name = x509.Name([x509.NameAttribute(x509.NameOID.COMMON_NAME, "xp-stick")])
    now = datetime.datetime.now(datetime.timezone.utc)
    cert = (x509.CertificateBuilder().subject_name(name).issuer_name(name)
            .public_key(key.public_key()).serial_number(x509.random_serial_number())
            .not_valid_before(now - datetime.timedelta(days=1))
            .not_valid_after(now + datetime.timedelta(days=365))
            .add_extension(x509.SubjectAlternativeName(
                [x509.IPAddress(ipaddress.ip_address(ip))]), critical=False)
            .sign(key, hashes.SHA256()))
    (HERE / "cert.pem").write_bytes(cert.public_bytes(serialization.Encoding.PEM))
    (HERE / "key.pem").write_bytes(key.private_bytes(
        serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption()))


if __name__ == "__main__":
    ip = local_ip()
    make_cert(ip)
    ctx = ssl.create_default_context(ssl.Purpose.CLIENT_AUTH)
    ctx.load_cert_chain(HERE / "cert.pem", HERE / "key.pem")
    app = web.Application()
    app.add_routes([web.get("/", index), web.get("/ws", socket_handler)])
    app.cleanup_ctx.append(watchdog)
    print(f"\n在手机浏览器打开:  https://{ip}:{PORT}\n按 Ctrl+C 退出\n")
    web.run_app(app, port=PORT, ssl_context=ctx, print=None)
