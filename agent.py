"""
IT Manager - Client Agent v2.0
Giriş noktası — tüm mantık agent/ paketi içinde.

Modül yapısı:
  agent/config.py       → Sabitler, ChromeDriver, AgentID
  agent/update.py       → Auto-update
  agent/sysinfo.py      → Sistem bilgisi
  agent/screen.py       → Ekran / kamera
  agent/processes.py    → Süreçler, programlar
  agent/browser.py      → Geçmiş, çerezler, Selenium
  agent/elevator.py     → Elevator tarama
  agent/printer.py      → Yazıcı yönetimi
  agent/policy.py       → Registry / GPO politikaları
  agent/remote.py       → Uzak kontrol (mouse/klavye)
  agent/tester.py       → Tester EXE tarama
  agent/filemanager.py  → Dosya yönetimi
  agent/security.py     → Web/USB/program engelleme
  agent/service.py      → Windows servisi
  agent/dispatcher.py   → Komut yönlendiricisi + main()
"""

import asyncio
from agent.dispatcher import main

if __name__ == "__main__":
    asyncio.run(main())
