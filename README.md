USSD TH Finder

ค้นหารหัส USSD ของค่ายมือถือไทย (AIS, True, dtac และอื่นๆ)

ไฟล์
- ussd_th_finder.html  หน้าเว็บค้นหาแบบ standalone เปิดด้วยเบราว์เซอร์ได้เลย
- ussdth.py            เวอร์ชัน command line
- ussd.py              สคริปต์ USSD

วิธีเปิดหน้าเว็บบน Termux
cd ussd && python3 -m http.server 8080 --bind 127.0.0.1
แล้วเปิด http://localhost:8080/ussd_th_finder.html
