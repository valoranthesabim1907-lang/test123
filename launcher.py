"""
IT Manager - Launcher v2.0
Kullaniciya bu dosya gonderilir. Calistirilinca:
  1. Sunucu baglantisini test eder (IP, port, token)
  2. Calisiyorsa mevcut agent'i durdurur (schtasks + taskkill)
  3. Server'dan guncel agent.py'yi indirir
  4. Gorev zamanlayiciya ekler (logon'da otomatik baslar)
  5. agent.py'yi arkaplanda yeniden baslatir
  6. Bu launcher dosyasini siler
"""

import os, sys, time, shutil, socket, tempfile, subprocess, urllib.request, urllib.error, zipfile, io
from pathlib import Path

# ── Ayarlar (server.py ile eslesmelidir) ─────────────────────────────────────
# ══════════════════════════════════════════════════════════════
#   BURADAN DEĞİŞTİRİN
# ══════════════════════════════════════════════════════════════
SERVER_IP   = "192.168.2.26"   # Sunucu IP adresinizi yazın
SERVER_PORT = "8000"           # Sunucu port numaranızı yazın
# ══════════════════════════════════════════════════════════════
SERVER_URL_HTTP = f"http://{SERVER_IP}:{SERVER_PORT}"
AGENT_TOKEN     = "agent_secret_token_degistir"
SERVICE_NAME    = "IT-Manager-Agent"
CREATE_NO_WINDOW = 0x08000000

# DÜZELTİLDİ: "VersionedChrome" yerine daha nötr bir klasör adı.
# agent/config.py içindeki _AGENT_FOLDER ile aynı olmalı.
AGENT_FOLDER = "WindowsCoreSync"

import datetime as _dt


def log(msg):
    ts = _dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{ts}] {msg}"
    print(line, flush=True)


# ─── 0. Sunucu baglanti testi ─────────────────────────────────────────────────
def test_connection() -> bool:
    log(f"\n[0] Sunucu baglantisi test ediliyor: {SERVER_URL_HTTP}")
    test_url = f"{SERVER_URL_HTTP}/api/agent/version?token={AGENT_TOKEN}"
    try:
        with urllib.request.urlopen(test_url, timeout=8) as resp:
            body = resp.read().decode("utf-8", errors="replace")
            log(f"[0] OK Sunucu yaniti: HTTP {resp.status}  |  {body[:120]}")
            return True
    except urllib.error.HTTPError as e:
        log(f"[0] HATA HTTP {e.code}: {e.reason}")
        if e.code == 401:
            log("     -> AGENT_TOKEN yanlis! launcher.py icindeki token ile server.py'deki eslesmelidir.")
        elif e.code == 404:
            log("     -> Endpoint bulunamadi -- server.py versiyonu eski olabilir.")
        return False
    except urllib.error.URLError as e:
        reason = str(e.reason)
        log(f"[0] HATA Baglanti: {reason}")
        if "timed out" in reason.lower() or "timeout" in reason.lower():
            log(f"     -> Zaman asimi! Kontrol listesi:")
            log(f"       * {SERVER_URL_HTTP} adresine ping atilabiliyor mu?")
            log(f"       * Sunucuda server.py calisiyor mu?  (python server.py)")
            log(f"       * Guvenlik duvari 8000 portunu acik mi?")
            log(f"       * SERVER_URL_HTTP dogru mu: '{SERVER_URL_HTTP}'")
        elif "refused" in reason.lower():
            log(f"     -> Baglanti reddedildi -- sunucu calismıyor ya da yanlis port.")
        elif "name or service" in reason.lower() or "getaddrinfo" in reason.lower():
            log(f"     -> DNS/hostname cozumlenemedi -- IP adresi dogru mu?")
        return False
    except Exception as e:
        log(f"[0] Beklenmeyen hata: {type(e).__name__}: {e}")
        return False


# ─── Python yolu bul ─────────────────────────────────────────────────────────
def find_python() -> str:
    current = sys.executable
    if "WindowsApps" not in current and "Microsoft" not in current:
        return current
    try:
        import winreg
        for root in (winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER):
            for subkey in (
                r"SOFTWARE\Python\PythonCore",
                r"SOFTWARE\WOW6432Node\Python\PythonCore",
            ):
                try:
                    with winreg.OpenKey(root, subkey) as k:
                        i = 0
                        while True:
                            try:
                                ver = winreg.EnumKey(k, i); i += 1
                                with winreg.OpenKey(k, ver + r"\InstallPath") as ip:
                                    p = winreg.QueryValueEx(ip, "ExecutablePath")[0]
                                    if p and Path(p).exists() and "WindowsApps" not in p:
                                        return p
                            except OSError:
                                break
                except OSError:
                    pass
    except Exception:
        pass
    try:
        r = subprocess.run(["py", "-3", "-c", "import sys; print(sys.executable)"],
                           capture_output=True, timeout=5, creationflags=CREATE_NO_WINDOW)
        p = r.stdout.decode().strip()
        if p and "WindowsApps" not in p and Path(p).exists():
            return p
    except Exception:
        pass
    local = os.environ.get("LOCALAPPDATA", "")
    for base in [
        r"C:\Python313", r"C:\Python312", r"C:\Python311", r"C:\Python310",
        r"C:\Program Files\Python313", r"C:\Program Files\Python312",
        os.path.join(local, "Programs", "Python", "Python313"),
        os.path.join(local, "Programs", "Python", "Python312"),
        os.path.join(local, "Programs", "Python", "Python311"),
    ]:
        p = os.path.join(base, "python.exe")
        if Path(p).exists():
            return p
    log(f"[BILGI] Store Python kullaniliyor (3.12+, desteklenir): {current}")
    return current


# ─── Calisan agent'i durdur ───────────────────────────────────────────────────
def stop_existing_agent():
    log(f"\n[2] Mevcut agent durduruluyor...")

    r = subprocess.run(
        ["schtasks", "/end", "/tn", SERVICE_NAME],
        capture_output=True, creationflags=CREATE_NO_WINDOW
    )
    if r.returncode == 0:
        log(f"[2] Gorev zamanlayici task durduruldu: {SERVICE_NAME}")
    else:
        log(f"[2] Task zaten duruyordu veya bulunamadi (sorun degil): {SERVICE_NAME}")

    # DÜZELTİLDİ: Agent klasör adı güncellendi
    try:
        result = subprocess.run(
            ["wmic", "process", "where",
             "name='python.exe' or name='pythonw.exe' or name like 'python%.exe' or name like 'pythonw%.exe'",
             "get", "ProcessId,CommandLine", "/format:csv"],
            capture_output=True, timeout=10, creationflags=CREATE_NO_WINDOW
        )
        lines = result.stdout.decode("utf-8", errors="replace").splitlines()
        killed = 0
        folder_lower = AGENT_FOLDER.lower()
        for line in lines:
            if "agent" in line.lower() and folder_lower in line.lower():
                parts = line.split(",")
                if len(parts) >= 3:
                    pid_str = parts[-1].strip()
                    if pid_str.isdigit():
                        try:
                            subprocess.run(
                                ["taskkill", "/PID", pid_str, "/F"],
                                capture_output=True, creationflags=CREATE_NO_WINDOW
                            )
                            log(f"[2] Agent process olduruldu (PID: {pid_str})")
                            killed += 1
                        except Exception as ke:
                            log(f"[2] Process oldurülemedi (PID {pid_str}): {ke}")
        if killed == 0:
            log("[2] Calisan agent process bulunamadi (zaten durmus olabilir).")
    except Exception as e:
        log(f"[2] Process tarama hatasi: {e}")

    time.sleep(1.5)


# ─── agent.py + agent/ paketi indir (ZIP) ───────────────────────────────────
def download_agent(agent_script: Path) -> bool:
    install_dir = agent_script.parent
    log(f"\n[3] Guncel agent paketi indiriliyor: {SERVER_URL_HTTP}")
    try:
        url = f"{SERVER_URL_HTTP}/api/agent/download?token={AGENT_TOKEN}"
        with urllib.request.urlopen(url, timeout=20) as resp:
            raw_bytes = resp.read()

        if raw_bytes[:2] == b"PK":
            import zipfile as _zf, io as _io
            install_dir.mkdir(parents=True, exist_ok=True)
            with _zf.ZipFile(_io.BytesIO(raw_bytes)) as zf:
                zf.extractall(install_dir)
            log(f"[3] Paket ZIP olarak cikarildi -> {install_dir}")
        else:
            install_dir.mkdir(parents=True, exist_ok=True)
            agent_script.write_bytes(raw_bytes)
            log(f"[3] agent.py indirildi -> {agent_script} ({len(raw_bytes):,} byte)")

        # config.py kontrolu
        config_dst = install_dir / "config.py"
        if not config_dst.exists():
            log("[3] UYARI: config.py bulunamadi, degerler launcher'dan yaziliyor.")
            _ws_url = SERVER_URL_HTTP.replace("http://", "ws://").replace("https://", "wss://")
            config_dst.write_text(
                f'SERVER_URL_HTTP = "{SERVER_URL_HTTP}"\n'
                f'SERVER_URL_WS   = "{_ws_url}"\n',
                encoding="utf-8"
            )
            log(f"[3] config.py olusturuldu -> {config_dst}")
        else:
            log(f"[3] config.py ZIP'ten geldi -> {config_dst}")

        return True
    except Exception as e:
        log(f"[3] HATA agent paketi indirilemedi: {e}")
        return False


# ─── Gerekli paketleri kur ───────────────────────────────────────────────────
REQUIRED_PACKAGES = ["psutil", "websockets"]

def install_packages(real_python: str):
    log(f"\n[3b] Gerekli Python paketleri kontrol ediliyor...")
    for pkg in REQUIRED_PACKAGES:
        try:
            r = subprocess.run(
                [real_python, "-c", f"import {pkg}"],
                capture_output=True, timeout=10, creationflags=CREATE_NO_WINDOW
            )
            if r.returncode == 0:
                log(f"[3b] OK: {pkg} zaten kurulu")
                continue
        except Exception:
            pass
        log(f"[3b] Kuruluyor: {pkg} ...")
        try:
            r = subprocess.run(
                [real_python, "-m", "pip", "install", pkg, "--quiet", "--no-warn-script-location"],
                capture_output=True, timeout=120, creationflags=CREATE_NO_WINDOW
            )
            if r.returncode == 0:
                log(f"[3b] OK: {pkg} kuruldu")
            else:
                err = r.stderr.decode("utf-8", errors="replace").strip()
                log(f"[3b] HATA: {pkg} kurulamadi: {err}")
        except Exception as e:
            log(f"[3b] HATA: {pkg} kurulum istisna: {e}")


# ─── Gorev zamanlayici kur ────────────────────────────────────────────────────
def setup_scheduler(agent_script: Path, real_python: str):
    log(f"\n[4] Gorev zamanlayici kuruluyor...")

    pythonw = str(Path(real_python).parent / "pythonw.exe")
    if not Path(pythonw).exists():
        pythonw = real_python
    is_store = "WindowsApps" in pythonw
    log(f"[4] Python: {pythonw}  (Store={is_store})")

    current_user  = os.environ.get("USERNAME", "")
    computer_name = os.environ.get("COMPUTERNAME", "")
    full_user     = f"{computer_name}\\{current_user}" if computer_name else current_user
    script_path   = str(agent_script)

    task_command   = pythonw
    task_arguments = f'"{script_path}"'

    task_xml = (
        '<?xml version="1.0" encoding="UTF-16"?>\n'
        '<Task version="1.2" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">\n'
        '  <Triggers><LogonTrigger><Enabled>true</Enabled><Delay>PT5S</Delay>'
        f'<UserId>{full_user}</UserId></LogonTrigger></Triggers>\n'
        '  <Principals><Principal id="Author"><LogonType>InteractiveToken</LogonType>'
        '<RunLevel>LeastPrivilege</RunLevel></Principal></Principals>\n'
        '  <Settings><MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy>'
        '<DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries>'
        '<StopIfGoingOnBatteries>false</StopIfGoingOnBatteries>'
        '<ExecutionTimeLimit>PT0S</ExecutionTimeLimit><Hidden>true</Hidden>'
        '<RestartOnFailure><Interval>PT1M</Interval><Count>10</Count></RestartOnFailure>'
        '</Settings>\n'
        f'  <Actions Context="Author"><Exec>'
        f'<Command>&quot;{task_command}&quot;</Command>'
        f'<Arguments>{task_arguments}</Arguments>'
        f'</Exec></Actions>\n</Task>'
    )

    subprocess.run(["schtasks", "/delete", "/tn", SERVICE_NAME, "/f"],
                   capture_output=True, creationflags=CREATE_NO_WINDOW)

    tmp_xml = tempfile.mktemp(suffix=".xml")
    try:
        with open(tmp_xml, "w", encoding="utf-16") as f:
            f.write(task_xml)
        r = subprocess.run(
            ["schtasks", "/create", "/tn", SERVICE_NAME, "/xml", tmp_xml, "/f"],
            capture_output=True, timeout=15
        )
        err = r.stderr.decode("utf-8", errors="replace").strip()
        if r.returncode == 0:
            log(f"[4] Gorev zamanlayici kuruldu: {SERVICE_NAME}")
        else:
            log(f"[4] HATA Gorev zamanlayici: {err}")
    finally:
        try: os.unlink(tmp_xml)
        except: pass

    return pythonw, is_store


# ─── agent.py'yi baslat ──────────────────────────────────────────────────────
def start_agent(agent_script: Path, pythonw: str, is_store: bool):
    log(f"\n[5] agent.py arkaplanda baslatiliyor...")
    script_path = str(agent_script)
    try:
        subprocess.Popen(
            [pythonw, script_path],
            creationflags=CREATE_NO_WINDOW,
            close_fds=True
        )
        log(f"[5] agent.py baslatildi")
    except Exception as e:
        log(f"[5] HATA agent.py baslatilirken: {e}")


# ─── Ana akis ─────────────────────────────────────────────────────────────────
def main():
    log("=" * 55)
    log("  IT Manager Launcher v2.0")
    log(f"  Sunucu: {SERVER_URL_HTTP}")
    log(f"  Klasor: {AGENT_FOLDER}")
    log("=" * 55)

    # 0. Baglanti testi
    if not test_connection():
        log("\nHATA: Sunucuya ulasilamiyor -- kurulum iptal edildi.")
        log("Yukaridaki hata mesajini kontrol edin.")
        input("\nDevam etmek icin Enter'a basin...")
        sys.exit(1)

    # Klasor olustur
    appdata     = os.environ.get("APPDATA", str(Path.home()))
    install_dir = Path(appdata) / AGENT_FOLDER
    agent_script = install_dir / "agent.py"
    log(f"\n[1] Klasor: {install_dir}")
    install_dir.mkdir(parents=True, exist_ok=True)

    # 2. Calisan agent'i durdur
    stop_existing_agent()

    # 3. Guncel agent.py'yi indir
    if not download_agent(agent_script):
        log("\nHATA: agent.py indirilemedi -- kurulum iptal edildi.")
        input("\nDevam etmek icin Enter'a basin...")
        sys.exit(1)

    # 3b. Gerekli paketleri kur
    real_python = find_python()
    install_packages(real_python)

    # 4. Gorev zamanlayici
    pythonw, is_store = setup_scheduler(agent_script, real_python)

    # 5. agent.py'yi baslat
    start_agent(agent_script, pythonw, is_store)

    # 6. Launcher'i sil
    log(f"\n[6] Launcher siliniyor...")
    time.sleep(2)
    try:
        Path(__file__).resolve().unlink()
        log(f"[6] Launcher silindi")
    except Exception as e:
        log(f"[6] Launcher silinemedi (zararsiz): {e}")

    log("\n" + "=" * 55)
    log("  Kurulum tamamlandi!")
    log(f"  agent.py : {agent_script}")
    log(f"  Gorev    : {SERVICE_NAME}")
    log(f"  Sunucu   : {SERVER_URL_HTTP}")
    log("=" * 55)
    time.sleep(3)


if __name__ == "__main__":
    main()