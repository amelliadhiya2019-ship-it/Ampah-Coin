"""Installer Ampah Coin untuk Windows (tanpa hak admin, tanpa edit registry).

    python installer.py              pasang + buat shortcut Desktop
    python installer.py --uninstall  hapus aplikasi (database tetap disimpan)
"""

import importlib.util
import os
import shutil
import subprocess
import sys

NAMA = "AmpahCoin"
SUMBER = os.path.dirname(os.path.abspath(__file__))
FILE_KODE = ["main.py", "models.py", "database.py", "exceptions.py",
             "ui_components.py"]


def folder_instalasi():
    return os.path.join(os.environ["LOCALAPPDATA"], NAMA)


def pastikan_dependensi(daftar):
    """daftar berisi pasangan (nama_import, nama_pip)."""
    kurang = [pip for modul, pip in daftar if importlib.util.find_spec(modul) is None]
    if kurang:
        print("Memasang:", ", ".join(kurang))
        subprocess.check_call([sys.executable, "-m", "pip", "install", *kurang])


def cari_exe():
    for path in (os.path.join(SUMBER, "dist", NAMA + ".exe"),
                 os.path.join(SUMBER, NAMA + ".exe")):
        if os.path.isfile(path):
            return path
    return None


def bangun_exe():
    print("AmpahCoin.exe belum ada, mencoba membuatnya (beberapa menit)...")
    try:
        pastikan_dependensi([("openpyxl", "openpyxl"), ("PyInstaller", "pyinstaller")])
        subprocess.check_call(
            [sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean",
             "--onefile", "--noconsole", "--name", NAMA,
             "--icon", os.path.join("assets", "ampah_coin.ico"),
             "--add-data", "assets" + os.pathsep + "assets", "main.py"],
            cwd=SUMBER)
    except (subprocess.CalledProcessError, OSError) as galat:
        print("Build .exe gagal:", galat)
        return None
    return cari_exe()


def buat_shortcut(target, argumen, folder_kerja, ikon):
    # Nilai dikirim lewat environment variable, bukan ditempel ke teks perintah,
    # sehingga path berisi spasi atau tanda kutip tetap aman.
    skrip = (
        "$ErrorActionPreference='Stop';"
        "$desktop=[Environment]::GetFolderPath('Desktop');"
        "$s=(New-Object -ComObject WScript.Shell).CreateShortcut("
        "(Join-Path $desktop 'Ampah Coin.lnk'));"
        "$s.TargetPath=$env:AC_TARGET;"
        "$s.Arguments=$env:AC_ARG;"
        "$s.WorkingDirectory=$env:AC_DIR;"
        "$s.IconLocation=$env:AC_IKON;"
        "$s.Description='Sistem Pencatatan Setoran Bank Sampah';"
        "$s.Save()")
    lingkungan = dict(os.environ, AC_TARGET=target, AC_ARG=argumen,
                      AC_DIR=folder_kerja, AC_IKON=ikon)
    subprocess.check_call(
        ["powershell", "-NoProfile", "-NonInteractive", "-Command", skrip],
        env=lingkungan)


def pasang():
    tujuan = folder_instalasi()
    exe = cari_exe() or bangun_exe()
    os.makedirs(os.path.join(tujuan, "assets"), exist_ok=True)
    for nama in ("ampah_coin.ico", "ampah_coin.png"):
        shutil.copy2(os.path.join(SUMBER, "assets", nama),
                     os.path.join(tujuan, "assets", nama))
    ikon = os.path.join(tujuan, "assets", "ampah_coin.ico")

    if exe:
        target, argumen = os.path.join(tujuan, NAMA + ".exe"), ""
        shutil.copy2(exe, target)
    else:
        print("Memakai mode Python (tanpa .exe).")
        pastikan_dependensi([("openpyxl", "openpyxl")])
        for nama in FILE_KODE:
            shutil.copy2(os.path.join(SUMBER, nama), os.path.join(tujuan, nama))
        target = os.path.join(os.path.dirname(sys.executable), "pythonw.exe")
        if not os.path.isfile(target):
            target = sys.executable
        argumen = '"%s"' % os.path.join(tujuan, "main.py")

    # Database milik pengguna tidak pernah ditimpa
    db_tujuan = os.path.join(tujuan, "ampah_coin.db")
    db_sumber = os.path.join(SUMBER, "ampah_coin.db")
    if not os.path.exists(db_tujuan) and os.path.isfile(db_sumber):
        shutil.copy2(db_sumber, db_tujuan)

    buat_shortcut(target, argumen, tujuan, ikon)
    print("\nBerhasil dipasang di:", tujuan)
    print("Shortcut 'Ampah Coin' sudah ada di Desktop.")


def hapus():
    tujuan = folder_instalasi()
    subprocess.check_call(
        ["powershell", "-NoProfile", "-NonInteractive", "-Command",
         "$p=Join-Path ([Environment]::GetFolderPath('Desktop')) 'Ampah Coin.lnk';"
         "if(Test-Path -LiteralPath $p){Remove-Item -LiteralPath $p}"])
    # Hanya hapus file yang dipasang installer ini
    for nama in [NAMA + ".exe", *FILE_KODE, os.path.join("assets", "ampah_coin.ico"),
                 os.path.join("assets", "ampah_coin.png")]:
        path = os.path.join(tujuan, nama)
        if os.path.isfile(path):
            os.remove(path)
    print("Aplikasi dihapus. Database tetap ada di:", tujuan)


def main():
    kode = 0
    if sys.platform != "win32":
        print("installer.py khusus Windows. Di OS lain jalankan: python main.py")
        return 1
    try:
        hapus() if "--uninstall" in sys.argv else pasang()
    except PermissionError:
        print("Gagal: tutup dulu aplikasi Ampah Coin, lalu jalankan ulang.")
        kode = 1
    except (OSError, KeyError, subprocess.CalledProcessError) as galat:
        print("Instalasi gagal:", galat)
        kode = 1
    finally:
        if sys.stdin and sys.stdin.isatty():
            input("\nTekan Enter untuk keluar...")
    return kode


if __name__ == "__main__":
    sys.exit(main())
