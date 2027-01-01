<div align="center">

![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Tkinter](https://img.shields.io/badge/GUI-Tkinter-2A6A48?style=for-the-badge)
![SQLite](https://img.shields.io/badge/Database-SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-4E8D68?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-UAS%20PBO%20TI324-success?style=for-the-badge)

# 🌿 Ampah Coin

**Sistem Pencatatan Setoran Bank Sampah**: aplikasi desktop, satu alur CRUD, tanpa login.

[📦 Unduh](#-unduh) • [✨ Fitur](#-fitur) • [🖼️ Cuplikan](#️-cuplikan) • [🚀 Instalasi](#-instalasi) • [🎥 Video Demo](#-video-demo-uas)

## 📦 Unduh

[![Download untuk Windows](https://img.shields.io/badge/Download_untuk_Windows-AmpahCoin.exe-2A6A48?style=for-the-badge&logo=windows&logoColor=white)](../../releases/latest/download/AmpahCoin.exe)
[![Download Source Code](https://img.shields.io/badge/Download_Source_Code-ZIP-4E8D68?style=for-the-badge&logo=github&logoColor=white)](../../archive/refs/heads/main.zip)

File `.exe` bisa langsung dijalankan tanpa memasang Python. Jika muncul peringatan Windows, baca [SmartScreen dan Antivirus](#️-windows-smartscreen-dan-antivirus).

</div>

Nama **"Ampah"** diambil dari bahasa Dayak. Dipadukan dengan **"Coin"**, karena setiap setoran sampah dikonversi menjadi rupiah dan poin.

Proyek UAS Pemrograman Berorientasi Objek (TI324), Teknik Informatika, Sekolah Tinggi Teknologi Bontang. Dosen: Ir. Abadi Nugroho, S.Kom., M.Kom.

## ✨ Fitur

- Tambah, tampil, ubah, dan hapus setoran (tersimpan permanen di SQLite)
- Dua kategori: **Organik** (Rp2.000 & 2 poin/kg) dan **Anorganik** (Rp5.000 & 5 poin/kg)
- Estimasi nilai dan poin otomatis saat berat diketik
- Pesan error inline dari custom exception, aplikasi tidak crash
- Ringkasan total setoran dan total poin
- Export riwayat ke Excel (`.xlsx`)
- Animasi ringan dengan `.after()`: hover, efek tekan, flash, fade banner
- Pintasan: `Enter` simpan (Tambah/Ubah), `Esc` bersihkan form

## 🖼️ Cuplikan

**Aplikasi yang berjalan** (diambil di Linux; di Windows font memakai Segoe UI):

![Tampilan aplikasi](docs/tampilan_aplikasi.png)

**Desain acuan** (Google Stitch):

![Desain acuan](screen.png)

## 📁 Struktur Folder

```text
AmpahCoin/
├── main.py            # class AplikasiGUI(tk.Tk): antarmuka dan aksi CRUD
├── models.py          # ABC SetoranSampah + SampahOrganik, SampahAnorganik
├── database.py        # SQLite, CRUD, total, export Excel
├── exceptions.py      # ValidasiSetoranError, ExportDataError
├── ui_components.py   # widget kustom, ikon vektor, animasi
├── ampah_coin.db      # database (dibuat otomatis bila tidak ada)
├── assets/            # ikon aplikasi (.ico, .png)
├── docs/              # cuplikan aplikasi
├── screen.png         # desain acuan
├── installer.py       # pemasang + shortcut Desktop
├── build_exe.bat      # membuat dist\AmpahCoin.exe
├── AmpahCoin.iss      # installer Inno Setup (opsional)
├── buat_zip_uas.py    # membuat UAS_PBO_NIM_NamaLengkap.zip
├── test_ampah.py      # unit test
├── requirements.txt
├── LICENSE
│
├── dist/AmpahCoin.exe             # rilis .exe (hasil build_exe.bat)
└── UAS_PBO_NIM_NamaLengkap.zip    # arsip pengumpulan (hasil buat_zip_uas.py)
```

## 🧩 Penerapan OOP

```mermaid
classDiagram
    class SetoranSampah {
        <<abstract>>
        +id
        #_nama
        #_berat
        +nama property
        +berat property
        +hitung_nilai()* int
        +hitung_poin()* float
        +__str__()
        +__repr__()
    }
    class SampahOrganik {
        TARIF_PER_KG = 2000
        POIN_PER_KG = 2
        +hitung_nilai()
        +hitung_poin()
    }
    class SampahAnorganik {
        TARIF_PER_KG = 5000
        POIN_PER_KG = 5
        +hitung_nilai()
        +hitung_poin()
    }
    SetoranSampah <|-- SampahOrganik
    SetoranSampah <|-- SampahAnorganik
    AplikasiGUI --> Database : memanggil CRUD
    Database --> SetoranSampah : list of objects
```

| Konsep | Lokasi | Penjelasan |
|---|---|---|
| Abstraction | `models.py` | `SetoranSampah(ABC)` dengan `@abstractmethod`, tidak bisa diinstansiasi |
| Inheritance | `models.py` | Dua subclass memanggil `super().__init__()` |
| Polymorphism | `models.py` | `hitung_nilai()` dan `hitung_poin()` di-override |
| Encapsulation | `models.py` | `_nama`, `_berat` diakses lewat `@property` dan setter validasi |
| Dunder method | `models.py` | `__str__` (dialog hapus) dan `__repr__` (debugging) |
| Collections | `database.py`, `main.py` | list of objects dan dictionary `{id: objek}` |
| Exception | `exceptions.py`, `main.py` | `try-except-else-finally` pada CRUD dan export |

## 🚀 Instalasi

Butuh Python 3.9 atau lebih baru dari [python.org](https://www.python.org/downloads/) (centang *Add python.exe to PATH*).

### Cara 1: installer.py (disarankan)

```bat
python installer.py
```

Aplikasi dipasang ke `%LOCALAPPDATA%\AmpahCoin` dan muncul shortcut **Ampah Coin** di Desktop. Jika `.exe` belum ada, installer mencoba membuatnya; bila gagal, shortcut menjalankan versi Python. Hapus dengan `python installer.py --uninstall` (database tidak ikut terhapus).

### Cara 2: jalankan langsung

```bat
pip install -r requirements.txt
python main.py
```

### Cara 3: pakai .exe

Klik dua kali `build_exe.bat`, lalu jalankan `dist\AmpahCoin.exe`.

### Opsional: installer Inno Setup

1. Pasang [Inno Setup 6](https://jrsoftware.org/isdl.php).
2. Jalankan `build_exe.bat`.
3. Buka `AmpahCoin.iss`, tekan **F9**.
4. Hasilnya `installer_output\Setup_AmpahCoin.exe`.

## 💾 Lokasi Database

| Cara menjalankan | Lokasi `ampah_coin.db` |
|---|---|
| `python main.py` | folder proyek |
| `AmpahCoin.exe` | folder tempat `.exe` berada |
| `.exe` di folder yang tidak bisa ditulis | `%LOCALAPPDATA%\AmpahCoin` |

Database tidak pernah disimpan di folder sementara `_MEI` milik PyInstaller.

## 🛡️ Windows SmartScreen dan Antivirus

`.exe` proyek ini **tidak ditandatangani digital**, jadi Windows bisa menampilkan *"Windows protected your PC"*, dan antivirus kadang salah mendeteksi `.exe` buatan PyInstaller `--onefile`.

Langkah aman:

1. Jalankan hanya `.exe` yang Anda build sendiri atau berasal dari repositori tepercaya.
2. Cocokkan hash: `certutil -hashfile dist\AmpahCoin.exe SHA256`.
3. Pindai dengan Windows Security, atau unggah ke [VirusTotal](https://www.virustotal.com).
4. Jika sudah yakin: klik **More info → Run anyway**.
5. Jangan mematikan antivirus. Bila ragu, jalankan `python main.py`.

## 🧪 Pengujian

```bat
python -m unittest -v
```

## 🎥 Video Demo UAS

Durasi minimal 15 menit. Sesuaikan waktu dengan hasil rekaman sebelum ditempel ke deskripsi YouTube.

| Timestamp | Segmen | Yang ditunjukkan |
|---|---|---|
| 00:00 | Perkenalan dan Struktur Folder | Nama, NIM, tema Bank Sampah, file modular |
| 00:45 | Class, Inheritance, Abstraction | ABC, `@abstractmethod`, 2 subclass, property, dunder |
| 10:00 | Collections dan Custom Exception | list/dictionary of objects, exception, `try-except-else-finally` |
| 15:00 | GUI Tkinter dan Database | `AplikasiGUI` memanggil method `Database` |
| 20:15 | Demo dan Uji Error | Tambah, Ubah, Hapus, Export, input salah |

## 📄 Lisensi

[MIT](LICENSE)
