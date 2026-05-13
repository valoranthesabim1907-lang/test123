"""
IT Manager - Merkezi Yapılandırma
==================================
Sunucu IP adresini ve diğer bağlantı ayarlarını buradan değiştirin.
Tüm .py dosyaları bu dosyadan okur.

Kullanım:
  - SERVER_IP satırını istediğiniz IP ile değiştirin.
  - Port değiştirmek isterseniz SERVER_PORT satırını düzenleyin.
"""

import os

# ══════════════════════════════════════════════════════════════
#   BURADAN DEĞİŞTİRİN
# ══════════════════════════════════════════════════════════════

SERVER_IP   = os.environ.get("SERVER_IP",   "192.168.2.26")
SERVER_PORT = os.environ.get("SERVER_PORT", "8000")

# ══════════════════════════════════════════════════════════════
#   Aşağısını değiştirmenize gerek yok
# ══════════════════════════════════════════════════════════════

SERVER_URL_HTTP = f"http://{SERVER_IP}:{SERVER_PORT}"
SERVER_URL_WS   = f"ws://{SERVER_IP}:{SERVER_PORT}"
