# IT Manager v2.0 — Kurulum ve Kullanım

## 🆕 v2.0 Yenilikleri

### 🗂 Kategori Sistemi
- "Kategori Yönetimi" sekmesinden kategori oluştur (Muhasebe, Satış, Sunucular...)
- Her kategoriye renk ve açıklama ata
- Kategoriye politika yaz: web engelleme, USB, program engelleme, PowerShell
- **Otomatik uygulama**: Agent bağlandığında kategorisi varsa politikalar gönderilir
- **Manuel uygulama**: "Tüm Üyelere Uygula" butonuyla toplu gönder

### ✏ Özel İsim
- Sol menüde bilgisayar adının yanındaki ✏ butonu
- Hostname yerine "Ahmet'in Bilgisayarı" gibi özel isim ver
- Sistem Bilgisi sekmesinde de görünür

### 🖥 Canlı Ekran İzleme
- "Canlı Ekran" sekmesinden ▶ Canlı İzle butonuna tıkla
- ~1-2 FPS gerçek zamanlı görüntü (düşük bant genişliği)
- Sadece izlemeye başladığında agent ekran yakalamaya başlar
- Son izleyici ayrılınca agent otomatik durur

### 📸 Periyodik Screenshot
- Agent her 10 dakikada bir otomatik ekran görüntüsü alır
- Server'da `screenshots/` klasörüne kaydedilir
- SQLite DB'de indekslenir

### 🔄 Auto-Update
- Agent her bağlantıda `GET /api/agent/version` kontrol eder
- Server'daki `AGENT_VERSION` farklıysa yeni `agent.py` indirilir
- Eski dosyanın üzerine yazılır, process yeniden başlatılır
- **Kullanıcıya hiçbir dosya atmana gerek kalmaz!**

### 📹 Kamera İzleme (v2.1 — Toplantı Odası)
- Admin panelde **"📹 Kamera İzleme"** sekmesi
- 2 PC × 2 kamera = **4 kamera aynı anda** 2×2 grid görünümü
- Agent bağlandığında kameralarını otomatik bildirir
- Sadece izleme başlatıldığında kamera açılır (kaynak tasarrufu)
- Son izleyici ayrılınca kamera otomatik kapanır
- ~5 FPS düşük bant genişliği stream

---

## 📁 Dosya Yapısı
```
yonetim/
├── server.py          ← Merkezi sunucu (Railway/Render'a deploy edilir)
├── agent.py           ← Client PC'lere kurulan agent (bir kez kurulur)
├── admin_panel.py     ← Senin kullandığın yönetim paneli
├── requirements.txt   ← Python bağımlılıkları
├── it_manager.db      ← SQLite DB (otomatik oluşur)
└── screenshots/       ← Periyodik screenshot'lar (otomatik oluşur)
```

---

## 🔄 Agent Güncelleme Akışı

```
1. server.py'de AGENT_VERSION = "2.0.0" → "2.1.0" olarak değiştir
2. agent.py'yi server'ın yanına koy (Railway'de repo'ya push et)
3. Tüm bağlı agent'lar bağlantı yenilediğinde otomatik güncellenir
4. Hiçbir kullanıcıya dosya atmak gerekmez!
```

---

## 🚀 Kurulum

```bash
pip install -r requirements.txt
```

### Server:
```bash
python server.py
```

### Admin Panel:
```bash
python admin_panel.py
```

### Agent (hedef PC):
```bash
python agent.py
```

---

## ☁️ Railway/Production

Environment Variables:
```
ADMIN_TOKEN = guclu_sifre_1
AGENT_TOKEN = guclu_sifre_2
PORT = 8000
```

Agent.py'de SERVER_URL güncelle:
```python
SERVER_URL    = "wss://it-manager-xxx.railway.app"
SERVER_URL_HTTP = "https://it-manager-xxx.railway.app"
```

---

## 🔒 Güvenlik Notları
- Token'ları mutlaka değiştir!
- Production'da HTTPS/WSS kullan
- Agent token ve Admin token farklı olmalı

## 🌐 Edge Tarayıcısı için msedgedriver Kurulumu

**Edge şifrelerini Selenium yöntemiyle çekmek için `msedgedriver` gereklidir.**

### Adımlar:
1. Edge sürümünü öğren: Edge → Ayarlar → Microsoft Edge Hakkında (örn: **136.x.x.x**)
2. [https://developer.microsoft.com/en-us/microsoft-edge/tools/webdriver/](https://developer.microsoft.com/en-us/microsoft-edge/tools/webdriver/) adresinden Edge versiyonuna uygun driver'ı indir
3. İndirilen `msedgedriver.exe`'yi şuraya koy:
   ```
   yonetimv2\msedgedriver\msedgedriver_136.exe
   ```
   *(İsmi `msedgedriver_<major_version>.exe` formatında olmalı)*
4. Agent otomatik olarak Edge major versiyonuyla eşleşen driver'ı seçer

### Klasör yapısı örneği:
```
yonetimv2/
├── agent.py
├── chromedriver/
│   ├── chromedriver_146.exe    ← Chrome için
│   └── chromedriver_148.exe
└── msedgedriver/
    └── msedgedriver_136.exe    ← Edge için (senin Edge versiyonun)
```

> **Not:** Eğer `msedgedriver/` klasörü yoksa oluştur ve içine driver'ı koy.
> Edge major versiyonu ±3 toleransla da eşleşir (136 için 133-139 arası çalışır).
