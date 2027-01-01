"""Membuat arsip pengumpulan UAS_PBO_NIM_NamaLengkap.zip.

    python buat_zip_uas.py
"""

import os
import re
import zipfile

from database import Database

SUMBER = os.path.dirname(os.path.abspath(__file__))
ISI = ["main.py", "models.py", "database.py", "exceptions.py", "ui_components.py",
       "installer.py", "buat_zip_uas.py", "test_ampah.py", "build_exe.bat",
       "AmpahCoin.iss", "requirements.txt", "README.md", "LICENSE", ".gitignore",
       "screen.png", "ampah_coin.db", "assets/ampah_coin.ico",
       "assets/ampah_coin.png", "docs/tampilan_aplikasi.png"]


def bersihkan(teks):
    return re.sub(r"[^A-Za-z0-9]", "", teks.title() if " " in teks else teks)


def main():
    nim = bersihkan(input("NIM          : ").strip())
    nama = bersihkan(input("Nama lengkap : ").strip())
    if not nim or not nama:
        print("NIM dan nama wajib diisi.")
        return
    Database()  # memastikan ampah_coin.db sudah ada
    hasil = os.path.join(SUMBER, f"UAS_PBO_{nim}_{nama}.zip")
    with zipfile.ZipFile(hasil, "w", zipfile.ZIP_DEFLATED) as arsip:
        for nama_file in ISI:
            path = os.path.join(SUMBER, nama_file)
            if os.path.isfile(path):
                arsip.write(path, nama_file)
            else:
                print("Lewati (tidak ada):", nama_file)
    print("Selesai:", hasil)


if __name__ == "__main__":
    main()
