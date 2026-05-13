"""
IT Manager - Admin Paneli v2.0
Giriş noktası — tüm mantık admin/ paketi içinde.

Modül yapısı:
  admin/shared.py                → Ortak importlar, COLORS, STYLE_MAIN
  admin/widgets.py               → ApiWorker, InfoCard
  admin/dialogs.py               → CategoryDialog, AgentUpdateDialog
  admin/panel_agents.py          → AgentListPanel (sol liste)
  admin/panel_screen.py          → LiveScreenWidget, CameraFeedWidget, stream thread'leri
  admin/panel_categories.py      → CategoryPanel
  admin/panel_remote_helpers.py  → _RemoteControlScreen
  admin/panel_detail.py          → AgentDetailPanel (mixin'leri birleştirir)
  admin/tabs/tab_sysinfo.py      → SysInfo, PS/Dosya, Süreçler, Programlar, Geçmiş sekmesi
  admin/tabs/tab_service.py      → Servis sekmesi
  admin/tabs/tab_policies.py     → Kısıtlamalar/Politikalar sekmesi
  admin/tabs/tab_screen_rc.py    → Canlı Ekran + Uzak Kontrol sekmesi
  admin/tabs/tab_base.py         → load_agent, refresh_all, tüm action handler'lar
  admin/main_window.py           → MainWindow + uygulama giriş noktası
"""

from admin.main_window import MainWindow
import sys
from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QColor, QPalette
from admin.shared import COLORS, STYLE_MAIN

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    palette = QPalette()
    palette.setColor(QPalette.Window,          QColor(COLORS['bg_dark']))
    palette.setColor(QPalette.WindowText,      QColor(COLORS['text_primary']))
    palette.setColor(QPalette.Base,            QColor(COLORS['bg_card']))
    palette.setColor(QPalette.AlternateBase,   QColor(COLORS['bg_input']))
    palette.setColor(QPalette.Text,            QColor(COLORS['text_primary']))
    palette.setColor(QPalette.Button,          QColor(COLORS['bg_input']))
    palette.setColor(QPalette.ButtonText,      QColor(COLORS['text_primary']))
    palette.setColor(QPalette.Highlight,       QColor(COLORS['accent_blue']))
    palette.setColor(QPalette.HighlightedText, QColor("#ffffff"))
    app.setPalette(palette)

    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
