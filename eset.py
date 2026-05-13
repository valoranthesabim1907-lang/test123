import subprocess
import time

# Ayarlar
ESET_PATH = r"C:\Program Files\ESET\ESET Security\ecp.exe" # Sürüme göre değişebilir
PASSWORD = "YONETICI_SIFRENIZ"

def eset_koruma_degistir(durum="durdur"):
    """
    durum: "durdur" veya "baslat"
    """
    if durum == "durdur":
        # Tüm korumaları (Antivirus, Firewall, Web) durdurma komutu
        # Not: Parametreler ESET sürümüne (Endpoint/File Security) göre değişir
        komut = f'"{ESET_PATH}" /password={PASSWORD} /pause'
    else:
        komut = f'"{ESET_PATH}" /password={PASSWORD} /resume'

    try:
        print(f"ESET {durum}uluyor...")
        subprocess.run(komut, shell=True, check=True)
        return True
    except Exception as e:
        print(f"Hata: ESET bu komutu engelledi. (Self-Defense aktif olabilir) \n{e}")
        return False

# --- ANA AKIŞ ---
if eset_koruma_degistir("durdur"):
    print("Sistem 10 dakika boyunca korumasız kalacak.")
    time.sleep(600) # 10 dakika bekle
    eset_koruma_degistir("baslat")
    print("Koruma tekrar aktif edildi.")