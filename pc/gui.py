import asyncio, json, ssl, threading, urllib.request, webbrowser
import tkinter as tk
from aiohttp import web
import server

VERSION = "2.3"  # 发布新版时改成和 GitHub Release 的 Tag 一致
REPO = "MrGameDragon/PhoneFlightStick"

TEXT = {
    "zh": dict(title="手机飞行摇杆", hint="在手机 App 里输入这个 IP", web="或用浏览器打开 {}",
               start="正在启动…", wait="● 等待手机连接", ok="● 手机已连接", fail="启动失败(是否已经开了一个?): ",
               copy="复制 IP", quit="停止并退出", lang="English", update="发现新版本 {}"),
    "en": dict(title="Phone Flight Stick", hint="Enter this IP in the phone app", web="or open {} in a browser",
               start="Starting…", wait="● Waiting for phone", ok="● Phone connected", fail="Failed to start (already running?): ",
               copy="Copy IP", quit="Stop and exit", lang="中文", update="New version {}"),
}
lang, state, error = "zh", "start", ""
ip = server.local_ip()
latest = ""


def version_tuple(v):
    return tuple(int(x) for x in v.lstrip("vV").split("."))


def check_update():
    global latest
    try:
        api = f"https://api.github.com/repos/{REPO}/releases/latest"
        with urllib.request.urlopen(api, timeout=5) as r:
            tag = json.load(r)["tag_name"]
        if version_tuple(tag) > version_tuple(VERSION):
            latest = tag
    except Exception:
        pass  # 没网、还没有 Release 或版本号格式不对时不打扰用户


async def serve():
    global state
    server.make_cert(ip)
    ctx = ssl.create_default_context(ssl.Purpose.CLIENT_AUTH)
    ctx.load_cert_chain(server.HERE / "cert.pem", server.HERE / "key.pem")
    app = web.Application()
    app.add_routes([web.get("/", server.index), web.get("/ws", server.socket_handler)])
    app.cleanup_ctx.append(server.watchdog)
    runner = web.AppRunner(app)
    await runner.setup()
    await web.TCPSite(runner, port=server.PORT, ssl_context=ctx).start()
    state = "wait"
    await asyncio.Event().wait()


def run():
    global state, error
    try:
        asyncio.run(serve())
    except Exception as e:
        state, error = "fail", str(e)


root = tk.Tk()
root.configure(bg="#14181c", padx=28, pady=20)
root.resizable(False, False)


def label(size, color="#eef2f4", bold=False):
    w = tk.Label(root, bg="#14181c", fg=color, wraplength=380,
                 font=("Segoe UI", size, "bold" if bold else "normal"))
    w.pack(pady=4)
    return w


def button(command):
    w = tk.Button(root, command=command, bg="#2b353d", fg="#eef2f4", activebackground="#ffb000",
                  relief="flat", font=("Segoe UI", 11), width=22, pady=5)
    w.pack(pady=4)
    return w


def copy():
    root.clipboard_clear()
    root.clipboard_append(ip)


def switch():
    global lang
    lang = "en" if lang == "zh" else "zh"


def stop():
    server.release()  # 交还摇杆控制权
    root.destroy()


title, hint = label(16, bold=True), label(11, "#9fb0bc")
address, url, status = label(30, "#ffb000", True), label(10, "#9fb0bc"), label(12)
b_copy, b_lang, b_quit = button(copy), button(switch), button(stop)
b_update = button(lambda: webbrowser.open(f"https://github.com/{REPO}/releases/latest"))
b_update.configure(bg="#ffb000", fg="#14181c")
b_update.pack_forget()  # 有新版本时才显示


def refresh():
    t = TEXT[lang]
    root.title(t["title"])
    title["text"], hint["text"], address["text"] = t["title"], t["hint"], ip
    url["text"] = t["web"].format(f"https://{ip}:{server.PORT}")
    b_copy["text"], b_lang["text"], b_quit["text"] = t["copy"], t["lang"], t["quit"]
    key = ("ok" if server.clients else "wait") if state == "wait" else state
    status["text"] = t[key] + error
    status["fg"] = {"ok": "#7ee0a0", "fail": "#ff8a75"}.get(key, "#ffb000")
    if latest:
        b_update["text"] = t["update"].format(latest)
        b_update.pack(pady=4)
    root.after(300, refresh)


root.protocol("WM_DELETE_WINDOW", stop)
threading.Thread(target=run, daemon=True).start()
threading.Thread(target=check_update, daemon=True).start()
refresh()
root.mainloop()
