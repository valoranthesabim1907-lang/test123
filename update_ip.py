"""
baslat_test.bat tarafindan cagrilir.
Kullanim: python update_ip.py <yeni_ip>
Sadece config.py'deki SERVER_IP degerini gunceller.
Diger dosyalar (launcher.py, admin/shared.py, agent/config.py) zaten
config.py'den okudugu icin otomatik olarak yeni IP'yi kullanir.
"""
import re, sys
from pathlib import Path

if len(sys.argv) < 2:
    print("Kullanim: python update_ip.py <ip_adresi>")
    sys.exit(1)

new_ip = sys.argv[1].strip()
config_path = Path(__file__).parent / "config.py"

with open(config_path, "r", encoding="utf-8") as f:
    txt = f.read()

updated = re.sub(
    r'(os\.environ\.get\("SERVER_IP",\s*")([^"]+)(")',
    lambda m: m.group(1) + new_ip + m.group(3),
    txt
)

with open(config_path, "w", encoding="utf-8") as f:
    f.write(updated)

print(f"  [OK] config.py       -> {new_ip}")
print(f"  [OK] launcher.py     -> config.py'den okur, aktif")
print(f"  [OK] admin/shared.py -> config.py'den okur, aktif")
print(f"  [OK] agent/config.py -> config.py'den okur, aktif")
print()
print(f"  Tum dosyalar yeni IP ile baslatilacak: {new_ip}")
