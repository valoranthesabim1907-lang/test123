import re
try:
    txt = open("config.py", encoding="utf-8").read()
    m = re.search(r'SERVER_IP\s*=\s*os\.environ\.get\("SERVER_IP",\s*"([^"]+)"', txt)
    print(m.group(1) if m else "192.168.1.100")
except:
    print("192.168.1.100")
