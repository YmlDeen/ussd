#!/usr/bin/env python3
"""USSD TH: ussd | ussd ais | ussd ซื้อวัน | ussd web"""
import json, shutil, subprocess, sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DB = json.loads((ROOT / "data.json").read_text(encoding="utf-8"))
PORT = 8080

def open_url(url):
    if shutil.which("termux-open-url"):
        subprocess.run(["termux-open-url", url])
    else:
        print(url)

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        files = {"/": ("index.html", "text/html"), "/data.json": ("data.json", "application/json")}
        if self.path not in files:
            return self.send_error(404)
        name, kind = files[self.path]
        body = (ROOT / name).read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass

def web():
    url = f"http://localhost:{PORT}/"
    try:
        server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    except OSError:
        print(f"พอร์ต {PORT} ถูกใช้อยู่ ปิดตัวเก่าด้วย: pkill -f http.server")
        return
    print(f"เปิด {url}\nกด Ctrl+C เพื่อปิด")
    open_url(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nปิดแล้ว")

def search(words):
    hits = []
    for c in DB["carriers"]:
        for i in c["items"]:
            text = f'{c["id"]} {c["name"]} {i["group"]} {i["name"]} {i["code"]}'.lower()
            if all(w.lower() in text for w in words):
                hits.append((c, i))
    return hits

def pick(prompt, rows):
    for n, row in enumerate(rows, 1):
        print(f"{n:>3}  {row}")
    answer = input(f"\n{prompt} (Enter = ออก): ").strip()
    if answer.isdigit() and 0 < int(answer) <= len(rows):
        return int(answer) - 1

def cli(words):
    if not words:
        names = [c["name"] for c in DB["carriers"]] + ["เบอร์ฉุกเฉิน", "เปิดหน้าเว็บ"]
        n = pick("เลือก", names)
        if n is None:
            return
        if names[n] == "เปิดหน้าเว็บ":
            return web()
        if names[n] == "เบอร์ฉุกเฉิน":
            for label, code in DB["sos"]:
                print(f"{code:>6}  {label}")
            return
        words = [DB["carriers"][n]["id"]]
    hits = search(words)
    if not hits:
        print("ไม่พบ ลองคำอื่น เช่น เน็ต, ซื้อวัน")
        return
    rows = [f'\033[1;36m{i["code"]}\033[0m\n     {c["name"]} · {i["name"]}' for c, i in hits]
    n = pick("เลขที่จะเปิดในแป้นโทร", rows)
    if n is None:
        return
    code = hits[n][1]["code"]
    if any("ก" <= ch <= "๛" for ch in code):
        print("รหัสนี้ต้องใส่เลขเอง พิมพ์ในแป้นโทร:", code)
    else:
        open_url("tel:" + code.replace("#", "%23"))

if __name__ == "__main__":
    args = sys.argv[1:]
    try:
        web() if args == ["web"] else cli(args)
    except (KeyboardInterrupt, EOFError):
        print()
