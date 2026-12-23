#!/usr/bin/env python3
"""ussd = เมนู | ussd ais เน็ต = ค้นหา | ussd web = หน้าเว็บ"""
import json, shutil, subprocess, sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DB = json.loads((ROOT / "data.json").read_text(encoding="utf-8"))
URL = "http://localhost:8080/"

def open_url(url):
    if shutil.which("termux-open-url"):
        subprocess.run(["termux-open-url", url])
    else:
        print(url)

class Handler(SimpleHTTPRequestHandler):
    def send_head(self):
        path = self.path.split("?")[0]
        if path not in ("/", "/index.html", "/data.json"):
            self.send_error(404)
            return None
        return super().send_head()

    def log_message(self, *args):
        pass

def web():
    try:
        server = ThreadingHTTPServer(("127.0.0.1", 8080), partial(Handler, directory=str(ROOT)))
    except OSError:
        print("พอร์ต 8080 เปิดอยู่แล้ว กำลังเปิดหน้าเว็บ")
        return open_url(URL)
    print(f"{URL}  (Ctrl+C เพื่อปิด)")
    open_url(URL)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nปิดแล้ว")

def ask(prompt, size):
    a = input(f"\n{prompt} (Enter = ออก): ").strip()
    return int(a) - 1 if a.isdigit() and 0 < int(a) <= size else None

def items(words):
    return [(c, i) for c in DB["carriers"] for i in c["items"]
            if all(w.lower() in f'{c["id"]} {i["group"]} {i["name"]} {i["code"]} {i["note"]}'.lower() for w in words)]

def cli(words):
    if not words:
        names = [c["name"] for c in DB["carriers"]] + ["ฉุกเฉิน", "หน้าเว็บ"]
        for n, name in enumerate(names, 1):
            print(f"{n}  {name}")
        n = ask("เลือก", len(names))
        if n is None:
            return
        if names[n] == "หน้าเว็บ":
            return web()
        if names[n] == "ฉุกเฉิน":
            for code, name in DB["sos"]:
                print(f"{code:>5}  {name}")
            return
        words = [DB["carriers"][n]["id"]]
    hits = items(words)
    if not hits:
        return print("ไม่พบ ลองคำอื่น เช่น เน็ต, ซื้อ")
    group = None
    for n, (c, i) in enumerate(hits, 1):
        head = f'{c["name"]} · {i["group"]}'
        if head != group:
            group = head
            print(f"\n{head}")
        flag = " ⚠️" if i["status"] == "F" else ""
        note = f' ({i["note"]})' if i["note"] else ""
        print(f'{n:>3}  \033[1;36m{i["code"]}\033[0m  {i["name"]}{note}{flag}')
    n = ask("เลขที่จะเปิดในแป้นโทร", len(hits))
    if n is not None:
        code = hits[n][1]["code"]
        if any("ก" <= ch <= "๛" for ch in code):
            print("พิมพ์เองในแป้นโทร:", code)
        else:
            open_url("tel:" + code.replace("#", "%23"))

if __name__ == "__main__":
    try:
        web() if sys.argv[1:] == ["web"] else cli(sys.argv[1:])
    except (KeyboardInterrupt, EOFError):
        print()
