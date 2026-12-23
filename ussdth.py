#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
╔══════════════════════════════════════════════════════════════╗
║          USSD TH  —  รหัสลัดมือถือไทยครบทุกค่าย            ║
║          รองรับ Termux · Android · Xiaomi 11T Pro           ║
╚══════════════════════════════════════════════════════════════╝
  pip install rich --break-system-packages
"""

import sys
import os
import subprocess
import platform
from copy import deepcopy

# ─── Dependency check ──────────────────────────────────────────────────────────
try:
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
    from rich.text import Text
    from rich.columns import Columns
    from rich.prompt import Prompt, Confirm
    from rich.layout import Layout
    from rich.rule import Rule
    from rich import box
    from rich.style import Style
    from rich.align import Align
    from rich.padding import Padding
    from rich.live import Live
    import time
except ImportError:
    print("\n[!] ต้องติดตั้ง rich ก่อนนะ:")
    print("    pip install rich --break-system-packages\n")
    sys.exit(1)

console = Console()
IS_ANDROID = "android" in platform.platform().lower() or os.path.exists("/data/data/com.termux")

# ══════════════════════════════════════════════════════════════════════════════
#  DATA  —  ฐานข้อมูลรหัส USSD ครบทุกค่าย  (แก้ไข/เพิ่มได้ที่นี่)
# ══════════════════════════════════════════════════════════════════════════════

CARRIERS = {

    # ─── AIS (เอไอเอส / วันทูคอล) ─────────────────────────────────────────
    "AIS": {
        "label":   "🔴 AIS วันทูคอล",
        "color":   "bold red",
        "hotline": "1175",
        "app":     "myAIS",
        "groups": {
            "💰 เช็คยอด / วัน": [
                ("เช็คยอดเงินคงเหลือ + วัน",        "*121#"),
                ("เช็คยอดเงิน (เติมเงิน)",          "*121*#"),
                ("เช็คนาทีโบนัส / เหมาเหมา",        "*121*1#"),
                ("เช็คยอดโบนัสคงเหลือ",              "*121*2#"),
                ("เช็คยอดแพ็กเกจทุกตัว",             "*121*3#"),
                ("เช็คยอดค้างชำระ (รายเดือน)",       "*121*3#"),
                ("เช็คแพ็กเกจปัจจุบัน",             "*121*5# → กด 1"),
                ("เช็คยอดอินเทอร์เน็ต",             "*121# → กด 4"),
            ],
            "📶 เช็คเน็ต / โปรโมชั่น": [
                ("เช็คเน็ต / โปรเสริมคงเหลือ",      "*121*32#"),
                ("เช็คโปรโมชั่นปัจจุบัน",           "*777#"),
                ("สมัคร / เปลี่ยนแพ็กเกจ",          "*777#"),
            ],
            "📱 เช็คเบอร์ตัวเอง": [
                ("เช็คเบอร์ตัวเอง",                  "*545#"),
                ("เช็คว่าเบอร์ลงทะเบียนชื่อใคร",    "*545# (ดูใต้เบอร์)"),
            ],
            "📅 ซื้อวัน / เติมวัน": [
                ("ซื้อวัน 30 วัน (30 บาท) + โทรฟรี","*777*30#  → ยืนยัน"),
                ("ซื้อวัน 180 วัน",                  "ผ่านแอป myAIS"),
                ("ซื้อวัน 365 วัน",                  "ผ่านแอป myAIS"),
                ("โอนวันให้เบอร์อื่น",               "*140*2*เบอร์*จำนวนวัน#"),
            ],
            "💳 เติมเงิน / โอนเงิน": [
                ("เติมเงินด้วยบัตร",                  "*120*รหัส16หลัก#"),
                ("โอนเงินให้เบอร์อื่น",              "*140*1*เบอร์*จำนวน#"),
                ("เติมให้เบอร์อื่น",                 "*130*เบอร์*รหัสบัตร#"),
                ("ออกค่าโทรแทนให้เบอร์อื่น",         "*222*เบอร์#"),
            ],
            "🌐 บริการอื่นๆ": [
                ("เปลี่ยนภาษา (ไทย/อังกฤษ)",         "*118*1#"),
                ("เช็ค 5G รองรับไหม",                "*987#"),
                ("บล็อก SMS ที่ไม่ต้องการ",           "*137#"),
                ("เปิด/ปิด โรมมิ่ง",                 "ผ่านแอป myAIS"),
                ("ย้ายค่ายเบอร์เดิม (MNP)",          "*151*เลขบัตรประชาชน13หลัก#"),
                ("Call Center",                       "โทร 1175"),
            ],
        },
    },

    # ─── True / dtac (ทรูมูฟ เอช / ดีแทค — รวมค่าย) ──────────────────────
    "TRUE": {
        "label":   "🔵 TrueMove H (True-dtac)",
        "color":   "bold blue",
        "hotline": "1242",
        "app":     "True ID / dtac app",
        "groups": {
            "💰 เช็คยอด / วัน": [
                ("เช็คยอดเงินคงเหลือ",                "*123#"),
                ("เช็คอายุซิม / วันคงเหลือ",          "#123#"),
                ("เช็คยอดค้างชำระ (รายเดือน)",        "*939*1#"),
            ],
            "📶 เช็คเน็ต / โปรโมชั่น": [
                ("เช็คเน็ต / โปรคงเหลือ",             "*900#"),
                ("เช็คโปรโมชั่นปัจจุบัน",             "*935#"),
            ],
            "📱 เช็คเบอร์ตัวเอง": [
                ("เช็คเบอร์ตัวเอง",                   "*933#"),
                ("เช็คว่าเบอร์อยู่เครือข่ายทรูไหม",  "*933*เบอร์ปลายทาง#"),
            ],
            "📅 ซื้อวัน / เติมวัน (TrueMove H)": [
                ("ซื้อวัน 30 วัน (2 บาท)",            "*934*30#"),
                ("ซื้อวัน 90 วัน (6 บาท)",            "*934*90#"),
                ("ซื้อวัน 180 วัน (12 บาท)",          "*934*180#"),
            ],
            "💳 เติมเงิน": [
                ("เติมเงินด้วยบัตร",                  "*100*รหัส16หลัก#"),
            ],
            "🌐 บริการอื่นๆ": [
                ("เปลี่ยนภาษา",                       "9304 (โทรออก)"),
                ("True WiFi hotspot",                  "เชื่อมต่อ .@TRUEWIFI"),
                ("Call Center True",                   "โทร 1242"),
                ("Call Center dtac",                   "โทร 1678"),
            ],
        },
    },

    # ─── dtac (ดีแทค Happy) ─────────────────────────────────────────────────
    "DTAC": {
        "label":   "🟡 dtac Happy",
        "color":   "bold yellow",
        "hotline": "1678",
        "app":     "dtac app",
        "groups": {
            "💰 เช็คยอด / วัน": [
                ("เช็คยอดเงินคงเหลือ (เติมเงิน)",     "*101#  หรือ  *101*9# (EN)"),
                ("เช็คอายุซิม / วันคงเหลือ",          "*101*9#"),
                ("เช็คยอดค้างชำระ (รายเดือน)",        "*121*3#"),
            ],
            "📶 เช็คเน็ต / โปรโมชั่น": [
                ("เช็คเน็ต / โปรเสริมคงเหลือ",        "*101*1#"),
                ("เช็คโปรโมชั่นปัจจุบัน",             "*103*8#"),
            ],
            "📱 เช็คเบอร์ตัวเอง": [
                ("เช็คเบอร์ตัวเอง",                   "*102#"),
                ("เช็คว่าเบอร์อยู่เครือข่าย dtac",   "*102*1*เบอร์10หลัก*9#"),
            ],
            "📅 ซื้อวัน / เติมวัน": [
                ("ซื้อวัน 30 วัน",                    "*113*30#  (ตรวจสอบราคาที่ dtac)"),
                ("ซื้อวัน 90 วัน (9 บาท)",            "*113*90#"),
                ("ซื้อวัน 180 วัน",                   "*113*180# (ตรวจสอบราคาที่ dtac)"),
                ("ซื้อวัน 365 วัน",                   "ผ่านแอป dtac"),
                ("ยืดอายุแบบประหยัด (2บ./30วัน)",    "*113*30*9#  เงื่อนไข: ใช้งาน≥90วัน, ใช้ไป≥200บ."),
                ("ยืดอายุ 60 วัน (4 บาท)",            "*113*60*9#"),
                ("ยืดอายุ 90 วัน (6 บาท)",            "*113*90*9#"),
                ("ยืดอายุ 180 วัน (12 บาท)",          "*113*180*9#"),
            ],
            "💳 เติมเงิน / โอนเงิน": [
                ("เติมเงินด้วยบัตร",                  "*111*รหัส16หลัก#"),
                ("โอนเงินให้เบอร์อื่น",              "*100*เบอร์*จำนวน#"),
            ],
            "🌐 บริการอื่นๆ": [
                ("เปลี่ยนภาษา (ไทย/อังกฤษ)",         "*107*1#"),
                ("เปิด/ปิด อินเทอร์เน็ต Happy",       "*104*71*9# (เปิด) / *104*72*9# (ปิด)"),
                ("เช็ค 5G รองรับไหม",                 "ตรวจสอบผ่านแอป dtac"),
                ("ย้ายค่ายเบอร์เดิม (MNP)",           "*151*เลขบัตรประชาชน13หลัก#"),
                ("Call Center",                        "โทร 1678 กด 7 (EN)"),
            ],
        },
    },

    # ─── NT Mobile / my by NT (โทรคมนาคมแห่งชาติ) ──────────────────────────
    "NT": {
        "label":   "🟢 NT Mobile (my by NT)",
        "color":   "bold green",
        "hotline": "1888",
        "app":     "my by NT app",
        "groups": {
            "💰 เช็คยอด / วัน": [
                ("เช็คยอดเงินคงเหลือ (เติมเงิน)",     "*165*2#"),
                ("เช็คยอดค้างชำระ (รายเดือน)",        "*165*3#"),
                ("เช็คยอดโปรเสริม",                   "*1993#"),
            ],
            "📶 เช็คเน็ต / โปรโมชั่น": [
                ("เช็คยอดการใช้งานโปรเสริม",          "*1993#  → พิมพ์เลขโปร → Send"),
            ],
            "📱 เช็คเบอร์ตัวเอง": [
                ("เช็คเบอร์ตัวเอง (NT Mobile / TOT)", "*153#"),
                ("เช็คเบอร์ตัวเอง (my by CAT เดิม)", "*99#"),
                ("เช็คเบอร์ปลายทางว่าอยู่เครือข่ายNT","*153*เบอร์ปลายทาง#"),
            ],
            "💳 เติมเงิน": [
                ("เติมเงินด้วยบัตร",                  "*901*รหัสPIN16หลัก#"),
            ],
            "🔄 ย้ายค่าย": [
                ("ขอรหัสย้ายค่าย (MNP)",              "*151*เลขบัตรประชาชน13หลัก#  → รับรหัส 8 หลัก"),
            ],
            "🌐 บริการอื่นๆ": [
                ("SMS Filter (ป้องกัน spam)",         "https://smsfilter.mybynt.com/login"),
                ("Call Center",                        "โทร 1888 (24 ชม.)"),
                ("ชำระบิลออนไลน์",                    "https://www.nteservice.com/eservice"),
            ],
        },
    },

    # ─── GOMO by AIS ────────────────────────────────────────────────────────
    "GOMO": {
        "label":   "🟠 GOMO by AIS",
        "color":   "bold dark_orange",
        "hotline": "1175",
        "app":     "GOMO app (บริการหลัก)",
        "groups": {
            "📱 เช็คเบอร์ตัวเอง": [
                ("เช็คเบอร์ตัวเอง",                   "*545#  (ใช้รหัส AIS เดียวกัน)"),
            ],
            "💡 หมายเหตุ": [
                ("GOMO เน้นบริการผ่านแอปเป็นหลัก",   "ดาวน์โหลด GOMO app"),
                ("เช็คยอด / เน็ต / โปร",              "ผ่านแอป GOMO เท่านั้น"),
                ("Call Center",                        "โทร 1175 (ใช้ศูนย์ AIS)"),
            ],
        },
    },

    # ─── FINN Mobile (by True) ───────────────────────────────────────────────
    "FINN": {
        "label":   "🩵 FINN Mobile (by True)",
        "color":   "bold cyan",
        "hotline": "1242",
        "app":     "FINN app (บริการหลัก)",
        "groups": {
            "📱 เช็คเบอร์ตัวเอง": [
                ("เช็คเบอร์ตัวเอง",                   "*933#  (ใช้รหัส TrueMove เดียวกัน)"),
            ],
            "💡 หมายเหตุ": [
                ("FINN เน้นบริการผ่านแอปเป็นหลัก",   "ดาวน์โหลด FINN app"),
                ("เช็คยอด / เน็ต / โปร",              "ผ่านแอป FINN เท่านั้น"),
                ("Call Center",                        "โทร 1242 (ใช้ศูนย์ True)"),
            ],
        },
    },

    # ─── Penguin SIM (by AIS) ────────────────────────────────────────────────
    "PENGUIN": {
        "label":   "🐧 Penguin SIM (by AIS)",
        "color":   "bold white",
        "hotline": "1175",
        "app":     "Penguin app",
        "groups": {
            "📱 เช็คเบอร์ตัวเอง": [
                ("เช็คเบอร์ตัวเอง",                   "*545#  (ใช้รหัส AIS เดียวกัน)"),
            ],
            "💡 หมายเหตุ": [
                ("วิ่งบนโครงข่าย AIS",                "ใช้รหัส USSD ชุด AIS ได้เลย"),
                ("เช็คโปร / เน็ต",                    "*121# หรือ *777#"),
                ("Call Center",                        "โทร 1175"),
            ],
        },
    },

    # ─── รหัสสากล (Universal) ──────────────────────────────────────────────
    "UNIVERSAL": {
        "label":   "🌍 รหัสสากล (ทุกค่าย)",
        "color":   "bold magenta",
        "hotline": "—",
        "app":     "—",
        "groups": {
            "📋 รหัสทั่วไป": [
                ("เช็ค IMEI เครื่อง",                 "*#06#"),
                ("เช็ค Serial Number",                 "*#0000# หรือ *#*#4636#*#*"),
                ("รีเซ็ต Network Settings (Samsung)",  "*#*#4636#*#*"),
                ("ย้ายค่ายเบอร์เดิม (ทุกค่าย)",       "*151*เลขบัตรประชาชน13หลัก#"),
                ("เปิดโหมด Emergency Call",            "112"),
                ("แจ้งเหตุฉุกเฉิน (ตำรวจ)",           "191"),
                ("แจ้งเหตุฉุกเฉิน (กู้ภัย/แพทย์)",   "1669"),
                ("แจ้งเหตุเพลิงไหม้",                 "199"),
            ],
        },
    },
}

# ══════════════════════════════════════════════════════════════════════════════
#  USER-EDITABLE NOTES  —  โน้ตส่วนตัว (แก้ไขได้เสรี)
# ══════════════════════════════════════════════════════════════════════════════
USER_NOTES = [
    "📌 dtac ซื้อวัน *113*30# ราคา 3  บาท / 30 วัน  ← ",
    "📌 dtac ซื้อวัน *113*90# ราคา 9 บาท / 90 วัน",
    "📌 dtac ซื้อวัน *113*180# ราคา 15  บาท / 180 วัน  ← ",
    "📌 เพิ่มโน้ตของคุณที่นี่ได้เลย — แก้ตัวแปร USER_NOTES ในไฟล์",
	"dtac * ราคา 0 บาท / 0 วัน ← ราคายังไม่ทราบ",
]

# ══════════════════════════════════════════════════════════════════════════════
#  UI HELPERS
# ══════════════════════════════════════════════════════════════════════════════

BANNER = r"""
 ██╗   ██╗███████╗███████╗██████╗     ████████╗██╗  ██╗
 ██║   ██║██╔════╝██╔════╝██╔══██╗    ╚══██╔══╝██║  ██║
 ██║   ██║███████╗███████╗██║  ██║       ██║   ███████║
 ██║   ██║╚════██║╚════██║██║  ██║       ██║   ██╔══██║
 ╚██████╔╝███████║███████║██████╔╝       ██║   ██║  ██║
  ╚═════╝ ╚══════╝╚══════╝╚═════╝        ╚═╝   ╚═╝  ╚═╝
"""

CARRIER_KEYS = list(CARRIERS.keys())


def clear():
    os.system("cls" if os.name == "nt" else "clear")


def dial_ussd(code: str):
    """พยายามโทรออก USSD บนอุปกรณ์ Android"""
    raw = code.split("→")[0].strip().split(" ")[0].strip()
    if not (raw.startswith("*") or raw.startswith("#")):
        return False
    if IS_ANDROID:
        try:
            enc = raw.replace("*", "%2A").replace("#", "%23")
            subprocess.Popen(["am", "start", "-a", "android.intent.action.CALL",
                              "-d", f"tel:{enc}"])
            return True
        except Exception:
            return False
    return False


def show_banner():
    console.print(Text(BANNER, style="bold cyan"), justify="center")
    console.print(
        Panel(
            "[bold white]รหัส USSD ครบทุกค่ายในไทย[/] · [dim]AIS · True-dtac · NT · GOMO · FINN · Penguin[/]",
            style="cyan", border_style="bright_cyan", padding=(0, 4)
        ), justify="center"
    )


def show_menu():
    console.print()
    console.print(Rule("[bold cyan]เลือกค่ายมือถือ[/]", style="cyan"))
    console.print()

    items = []
    for i, key in enumerate(CARRIER_KEYS, 1):
        c = CARRIERS[key]
        items.append(
            Panel(
                f"[{c['color']}]{c['label']}[/]\n[dim]Hotline: {c['hotline']}[/]",
                border_style=c['color'].replace("bold ", ""),
                padding=(0, 2),
                title=f"[bold white]{i}[/]",
                title_align="left",
                width=32,
            )
        )
    console.print(Columns(items, equal=True, expand=False), justify="center")

    console.print()
    console.print(
        Panel(
            f"[bold magenta]{len(CARRIER_KEYS)+1}[/]  📝 โน้ตส่วนตัวของฉัน\n"
            f"[bold green]{len(CARRIER_KEYS)+2}[/]  🔍 ค้นหารหัส (Search)\n"
            f"[bold red]{len(CARRIER_KEYS)+3}[/]  ❌ ออกจากโปรแกรม",
            border_style="dim", title="[dim]ตัวเลือกอื่นๆ[/]", title_align="left",
        )
    )


def make_ussd_table(carrier_key: str) -> None:
    carrier = CARRIERS[carrier_key]
    console.print()
    console.print(Rule(f"[{carrier['color']}]{carrier['label']}[/]", style=carrier['color'].replace('bold ','')))

    for group_name, codes in carrier["groups"].items():
        t = Table(
            title=group_name,
            title_style="bold white",
            box=box.ROUNDED,
            border_style="bright_black",
            header_style="bold cyan",
            show_header=True,
            expand=False,
            min_width=54,
        )
        t.add_column("บริการ / คำอธิบาย", style="white", min_width=28, no_wrap=False)
        t.add_column("รหัส USSD / วิธีกด", style="bold yellow", min_width=24, no_wrap=False)

        for desc, code in codes:
            t.add_row(desc, code)

        console.print(Padding(t, (0, 2)))

    console.print(
        Panel(
            f"[dim]📞 Call Center:[/] [bold]{carrier['hotline']}[/]   "
            f"[dim]📱 แอป:[/] [bold]{carrier['app']}[/]",
            border_style="dim", padding=(0, 2)
        )
    )


def show_notes():
    console.print()
    console.print(Rule("[bold magenta]📝 โน้ตส่วนตัว[/]", style="magenta"))
    t = Table(box=box.SIMPLE_HEAD, border_style="magenta", expand=False)
    t.add_column("#", style="dim", width=3)
    t.add_column("โน้ต", style="white")
    for i, note in enumerate(USER_NOTES, 1):
        t.add_row(str(i), note)
    console.print(Padding(t, (0, 2)))
    console.print("[dim]→ แก้ไขที่ตัวแปร USER_NOTES ในไฟล์ ussd_th.py[/]")


def search_codes(query: str):
    q = query.lower().strip()
    console.print()
    console.print(Rule(f"[bold green]🔍 ผลลัพธ์: [white]{query}[/][/]", style="green"))
    found = False
    for key, carrier in CARRIERS.items():
        for group, codes in carrier["groups"].items():
            for desc, code in codes:
                if q in desc.lower() or q in code.lower():
                    if not found:
                        found = True
                    console.print(
                        f"  [{carrier['color']}]{carrier['label']}[/] "
                        f"[dim]{group}[/]\n"
                        f"  [white]{desc}[/]  →  [bold yellow]{code}[/]\n"
                    )
    if not found:
        console.print("[dim]  ไม่พบรหัสที่ตรงกับคำค้นหา[/]")


def dial_prompt(carrier_key: str):
    """ให้ผู้ใช้เลือกกดรหัสโดยตรง (Android เท่านั้น)"""
    if not IS_ANDROID:
        return
    carrier = CARRIERS[carrier_key]
    all_codes = []
    for group, codes in carrier["groups"].items():
        for desc, code in codes:
            all_codes.append((desc, code))

    console.print()
    console.print("[dim]กด Enter ข้ามไปหน้าถัดไป หรือพิมพ์ [bold]d[/bold] แล้ว Enter เพื่อโทร USSD ตรงๆ[/]")
    choice = Prompt.ask("[cyan]เลือกหมายเลข (1–{}) หรือ Enter ข้าม".format(len(all_codes)),
                        default="", show_default=False)
    if choice.strip() == "":
        return
    try:
        idx = int(choice) - 1
        desc, code = all_codes[idx]
        ok = dial_ussd(code)
        if ok:
            console.print(f"[green]✓ กำลังโทร {code}...[/]")
        else:
            console.print(f"[yellow]ℹ กด {code} บนเครื่องด้วยตัวเองนะ[/]")
    except Exception:
        pass


def animated_exit():
    msgs = [
        "บันทึกข้อมูล...",
        "ออกจากระบบ...",
        "✅ ขอบคุณที่ใช้งาน USSD TH!",
    ]
    with Live(console=console, refresh_per_second=10) as live:
        for msg in msgs:
            live.update(Panel(f"[bold cyan]{msg}[/]", border_style="cyan"))
            time.sleep(0.6)


# ══════════════════════════════════════════════════════════════════════════════
#  MAIN LOOP
# ══════════════════════════════════════════════════════════════════════════════

def main():
    while True:
        clear()
        show_banner()
        show_menu()

        total = len(CARRIER_KEYS)
        choice = Prompt.ask(
            "\n[bold cyan]เลือกหมายเลข[/]",
            default="1",
        ).strip()

        # ── Carrier detail
        if choice.isdigit() and 1 <= int(choice) <= total:
            idx = int(choice) - 1
            key = CARRIER_KEYS[idx]
            clear()
            make_ussd_table(key)
            if IS_ANDROID:
                dial_prompt(key)
            else:
                console.print("\n[dim]กด Enter เพื่อกลับเมนู...[/]")
                input()

        # ── Notes
        elif choice == str(total + 1):
            clear()
            show_notes()
            console.print("\n[dim]กด Enter เพื่อกลับเมนู...[/]")
            input()

        # ── Search
        elif choice == str(total + 2):
            q = Prompt.ask("[bold green]🔍 พิมพ์คำค้นหา")
            clear()
            search_codes(q)
            console.print("\n[dim]กด Enter เพื่อกลับเมนู...[/]")
            input()

        # ── Exit
        elif choice == str(total + 3) or choice.lower() in ("q", "exit", "quit", "ออก"):
            clear()
            animated_exit()
            sys.exit(0)

        else:
            console.print("[red]⚠ กรุณาเลือกหมายเลขที่ถูกต้อง[/]")
            time.sleep(1)


if __name__ == "__main__":
    main()

