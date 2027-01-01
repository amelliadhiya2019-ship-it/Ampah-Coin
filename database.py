"""Koneksi SQLite, query CRUD, dan export Excel."""

import os
import sqlite3
import sys
import tempfile
from contextlib import closing

from exceptions import ExportDataError, ValidasiSetoranError
from models import buat_setoran

NAMA_DATABASE = "ampah_coin.db"


def _bisa_ditulis(folder):
    try:
        with tempfile.TemporaryFile(dir=folder):
            return True
    except OSError:
        return False


def lokasi_database():
    """Path database yang permanen, baik mode .py maupun .exe.

    Pada .exe --onefile, __file__ menunjuk ke folder sementara _MEIxxxx yang
    dihapus saat aplikasi ditutup. Karena itu dipakai folder tempat .exe berada.
    Jika folder itu tidak bisa ditulis, pakai %LOCALAPPDATA%\\AmpahCoin.
    """
    if getattr(sys, "frozen", False):
        folder = os.path.dirname(os.path.abspath(sys.executable))
        if not _bisa_ditulis(folder):
            dasar = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
            folder = os.path.join(dasar, "AmpahCoin")
            os.makedirs(folder, exist_ok=True)
    else:
        folder = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(folder, NAMA_DATABASE)


class Database:
    def __init__(self, path=None):
        self.path = path or lokasi_database()
        self._buat_tabel()

    def _jalankan(self, sql, parameter=()):
        """Menjalankan satu query. Commit otomatis, rollback jika gagal."""
        with closing(sqlite3.connect(self.path)) as koneksi:
            with koneksi:
                kursor = koneksi.execute(sql, parameter)
                return kursor.fetchall(), kursor.lastrowid, kursor.rowcount

    def _buat_tabel(self):
        self._jalankan(
            """CREATE TABLE IF NOT EXISTS setoran (
                   id    INTEGER PRIMARY KEY AUTOINCREMENT,
                   nama  TEXT NOT NULL,
                   jenis TEXT NOT NULL CHECK (jenis IN ('Organik', 'Anorganik')),
                   berat REAL NOT NULL CHECK (berat > 0)
               )""")

    # ----- CRUD -----
    def tambah(self, setoran):
        _, id_baru, _ = self._jalankan(
            "INSERT INTO setoran (nama, jenis, berat) VALUES (?, ?, ?)",
            (setoran.nama, setoran.JENIS, setoran.berat))
        setoran.id = id_baru
        return setoran

    def ambil_semua(self):
        """Mengembalikan list of objects (SampahOrganik / SampahAnorganik)."""
        baris, _, _ = self._jalankan(
            "SELECT id, nama, jenis, berat FROM setoran ORDER BY id")
        return [buat_setoran(jenis, nama, berat, id_setoran)
                for id_setoran, nama, jenis, berat in baris]

    def ubah(self, setoran):
        _, _, jumlah = self._jalankan(
            "UPDATE setoran SET nama = ?, jenis = ?, berat = ? WHERE id = ?",
            (setoran.nama, setoran.JENIS, setoran.berat, setoran.id))
        if jumlah == 0:
            raise ValidasiSetoranError("Data yang diubah sudah tidak ada!")

    def hapus(self, id_setoran):
        _, _, jumlah = self._jalankan(
            "DELETE FROM setoran WHERE id = ?", (id_setoran,))
        if jumlah == 0:
            raise ValidasiSetoranError("Data yang dihapus sudah tidak ada!")

    # ----- Ringkasan -----
    def total_setoran(self):
        baris, _, _ = self._jalankan("SELECT COUNT(*) FROM setoran")
        return baris[0][0]

    def total_poin(self):
        # Polymorphism: setiap objek menghitung poin dengan caranya sendiri
        return round(sum(s.hitung_poin() for s in self.ambil_semua()), 2)

    # ----- Export -----
    def export_excel(self, path):
        """Menulis semua data ke file .xlsx, mengembalikan jumlah baris."""
        try:
            from openpyxl import Workbook
            from openpyxl.styles import Alignment, Font, PatternFill
        except ImportError as galat:
            raise ExportDataError(
                "Library openpyxl belum terpasang (pip install openpyxl).") from galat

        try:
            data = self.ambil_semua()
            if not data:
                raise ExportDataError("Belum ada data untuk diexport.")

            buku = Workbook()
            lembar = buku.active
            lembar.title = "Riwayat Setoran"
            lembar.append(["ID", "Nama Nasabah", "Jenis", "Berat (kg)",
                           "Nilai (Rp)", "Poin"])
            for s in data:
                lembar.append([s.id, s.nama, s.JENIS, s.berat,
                               s.hitung_nilai(), s.hitung_poin()])
                # Nama yang diawali "=" tetap teks, bukan rumus Excel
                lembar.cell(lembar.max_row, 2).data_type = "s"

            akhir = lembar.max_row
            lembar.append(["", "TOTAL", f"{len(data)} transaksi",
                           f"=SUM(D2:D{akhir})", f"=SUM(E2:E{akhir})",
                           f"=SUM(F2:F{akhir})"])

            for sel in lembar[1]:
                sel.font = Font(bold=True, color="FFFFFF")
                sel.fill = PatternFill("solid", fgColor="2A6A48")
                sel.alignment = Alignment(horizontal="center")
            for sel in lembar[lembar.max_row]:
                sel.font = Font(bold=True)
                sel.fill = PatternFill("solid", fgColor="E8F3EC")
            for baris in lembar.iter_rows(min_row=2):
                baris[3].number_format = "0.00"
                baris[4].number_format = '"Rp"#,##0'
                baris[5].number_format = "0.00"
            for kolom, lebar in zip("ABCDEF", (8, 32, 16, 13, 16, 10)):
                lembar.column_dimensions[kolom].width = lebar
            lembar.freeze_panes = "A2"
            buku.save(path)
        except ExportDataError:
            raise
        except PermissionError as galat:
            raise ExportDataError(
                "File sedang dibuka di Excel atau folder tidak bisa ditulis.") from galat
        except Exception as galat:
            raise ExportDataError(f"Export gagal: {galat}") from galat
        return len(data)
