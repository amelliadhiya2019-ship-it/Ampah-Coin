"""Ampah Coin - Sistem Pencatatan Setoran Bank Sampah (GUI Tkinter)."""

import os
import sqlite3
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import ui_components as ui
from database import Database
from exceptions import ExportDataError, ValidasiSetoranError
from models import (JENIS_SAMPAH, buat_setoran, format_angka, format_rupiah)


def lokasi_aset(nama):
    """Aset ikut dibungkus di dalam .exe (diekstrak ke sys._MEIPASS)."""
    dasar = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(dasar, "assets", nama)


class AplikasiGUI(tk.Tk):
    def __init__(self, database=None):
        super().__init__()
        self.title("Ampah Coin - Bank Sampah")
        self.configure(bg=ui.CANVAS)
        ui.siapkan_tema(self)
        self.db = database or Database()
        self.id_terpilih = None
        self.data = {}             # dictionary of objects: {id: SetoranSampah}
        self._ringkasan = None
        self._estimasi = ("Rp0", "0 Poin")

        self.var_nama = tk.StringVar()
        self.var_jenis = tk.StringVar(value="Anorganik")
        self.var_berat = tk.StringVar()

        self._pasang_ikon()
        self._atur_gaya_ttk()
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        self._buat_header()
        utama = tk.Frame(self, bg=ui.CANVAS)
        utama.grid(row=1, column=0, sticky="nsew", padx=ui.px(24),
                   pady=(0, ui.px(12)))
        utama.grid_rowconfigure(0, weight=1)
        utama.grid_columnconfigure(0, weight=36, uniform="kolom")
        utama.grid_columnconfigure(1, weight=64, uniform="kolom")
        self._buat_form(utama)
        self._buat_tabel(utama)

        for variabel in (self.var_nama, self.var_jenis, self.var_berat):
            variabel.trace_add("write", self._saat_form_berubah)
        self.bind("<Return>", lambda e: self.aksi_ubah() if self.id_terpilih
                  else self.aksi_tambah())
        self.bind("<Escape>", lambda e: self.aksi_bersihkan())

        self._pilih_jenis("Anorganik")
        self.muat_data()
        self._atur_ukuran()

    # ================= Tampilan =================
    def _pasang_ikon(self):
        try:
            if sys.platform == "win32":
                self.iconbitmap(default=lokasi_aset("ampah_coin.ico"))
            else:
                self._ikon = tk.PhotoImage(file=lokasi_aset("ampah_coin.png"))
                self.iconphoto(True, self._ikon)
        except tk.TclError:
            pass  # ikon tidak wajib agar aplikasi tetap jalan

    def _atur_ukuran(self):
        # Ukur kartu dari yang paling dalam (pill) ke luar (header)
        for kartu in (self.pill_setoran, self.pill_poin, self.header,
                      self.kotak_estimasi, self.petunjuk):
            self.update_idletasks()
            kartu.ukur()
        self.update_idletasks()
        tinggi_min = (self.header.winfo_reqheight()
                      + self.kartu_form.isi.winfo_reqheight() + ui.px(16 * 2 + 36))
        lebar = min(ui.px(1280), self.winfo_screenwidth())
        tinggi = min(max(ui.px(720), tinggi_min), self.winfo_screenheight() - 60)
        x = max(0, (self.winfo_screenwidth() - lebar) // 2)
        y = max(0, (self.winfo_screenheight() - tinggi) // 3)
        self.geometry(f"{lebar}x{tinggi}+{x}+{y}")
        self.minsize(min(ui.px(1080), lebar), min(tinggi_min, tinggi))

    def _atur_gaya_ttk(self):
        gaya = ttk.Style(self)
        gaya.theme_use("clam")
        gaya.configure("Ampah.Treeview", background=ui.PUTIH, borderwidth=0,
                       fieldbackground=ui.PUTIH, foreground=ui.TINTA,
                       rowheight=ui.px(38), font=ui.font(12))
        gaya.layout("Ampah.Treeview",
                    [("Treeview.treearea", {"sticky": "nswe"})])
        gaya.configure("Ampah.Treeview.Heading", background=ui.CANVAS,
                       foreground=ui.SAGE, font=ui.font(12, tebal=True),
                       relief="flat", padding=(ui.px(10), ui.px(10)))
        gaya.map("Ampah.Treeview.Heading", background=[("active", ui.MINT)])
        gaya.map("Ampah.Treeview", background=[("selected", ui.MINT_GARIS)],
                 foreground=[("selected", ui.TINTA)])
        gaya.configure("Ampah.TCombobox", padding=(ui.px(10), ui.px(7)),
                       fieldbackground=ui.PUTIH, background=ui.PUTIH,
                       bordercolor=ui.GARIS, lightcolor=ui.PUTIH,
                       darkcolor=ui.PUTIH, arrowcolor=ui.SAGE,
                       arrowsize=ui.px(14))
        gaya.map("Ampah.TCombobox",
                 fieldbackground=[("readonly", ui.PUTIH)],
                 selectbackground=[("readonly", ui.PUTIH)],
                 selectforeground=[("readonly", ui.TINTA)],
                 bordercolor=[("focus", ui.HIJAU)])
        gaya.configure("Ampah.Vertical.TScrollbar", background=ui.MINT_GARIS,
                       troughcolor=ui.CANVAS, bordercolor=ui.CANVAS,
                       arrowcolor=ui.HIJAU_TUA)
        self.option_add("*TCombobox*Listbox.font", ui.font(13))
        self.option_add("*TCombobox*Listbox.selectBackground", ui.MINT)
        self.option_add("*TCombobox*Listbox.selectForeground", ui.TINTA)

    def _label(self, induk, teks="", ukuran=12, warna=ui.SAGE, tebal=False):
        return tk.Label(induk, text=teks, bg=induk["bg"], fg=warna,
                        font=ui.font(ukuran, tebal), bd=0, padx=0, pady=0)

    def _buat_header(self):
        self.header = ui.Kartu(self, ui.CANVAS, pad=12)
        self.header.grid(row=0, column=0, sticky="ew", padx=ui.px(24),
                         pady=(ui.px(12), ui.px(12)))
        isi = self.header.isi
        logo = tk.Canvas(isi, width=ui.px(48), height=ui.px(48), bg=ui.PUTIH,
                         highlightthickness=0)
        ui.kotak_bulat(logo, 1, 1, ui.px(48) - 2, ui.px(48) - 2, ui.px(12),
                       fill=ui.MINT, outline=ui.MINT_GARIS)
        ui.ikon_logo(logo, ui.px(7), ui.px(7), 34)
        logo.pack(side="left", padx=(ui.px(8), ui.px(12)))

        judul = tk.Frame(isi, bg=ui.PUTIH)
        judul.pack(side="left")
        self._label(judul, "Ampah Coin", 22, ui.TINTA, True).pack(anchor="w")
        self._label(judul, "Sistem Pencatatan Setoran Bank Sampah").pack(anchor="w")

        self.pill_poin, self.lbl_total_poin = self._buat_pill(
            isi, ui.ikon_poin, "Total Poin")
        self.pill_setoran, self.lbl_total_setoran = self._buat_pill(
            isi, ui.ikon_dokumen, "Total Setoran")

    def _buat_pill(self, induk, ikon, judul):
        pill = ui.KartuFlash(induk, ui.PUTIH, isi=ui.MINT, garis=ui.MINT_GARIS,
                             radius=28, pad=8, pas_lebar=True)
        pill.pack(side="right", padx=(ui.px(12), 0))
        ui.kanvas_ikon(pill.isi, ikon, 24, ui.MINT).pack(side="left",
                                                        padx=ui.px(8))
        teks = tk.Frame(pill.isi, bg=ui.MINT)
        teks.pack(side="left", padx=(0, ui.px(10)))
        self._label(teks, judul, 11, tebal=True).pack(anchor="w")
        nilai = self._label(teks, "0", 14, ui.HIJAU_TUA, True)
        nilai.pack(anchor="w")
        return pill, nilai

    def _buat_form(self, induk):
        self.kartu_form = ui.Kartu(induk, ui.CANVAS, penuh=True)
        self.kartu_form.grid(row=0, column=0, sticky="nsew", padx=(0, ui.px(8)))
        isi = self.kartu_form.isi
        isi.grid_columnconfigure(0, weight=1, uniform="f")
        isi.grid_columnconfigure(1, weight=1, uniform="f")
        jarak = ui.px(9)

        kepala = tk.Frame(isi, bg=ui.PUTIH)
        kepala.grid(row=0, column=0, columnspan=2, sticky="ew")
        self._label(kepala, "Form Input Setoran", 16, ui.TINTA, True).pack(anchor="w")
        self._label(kepala, "Pilih kategori sampah dan isi data setoran").pack(anchor="w")
        self.lbl_mode = tk.Label(kepala, text="Mode Ubah", bg=ui.MINT,
                                 fg=ui.HIJAU_TUA, font=ui.font(11, True),
                                 padx=ui.px(8), pady=ui.px(3))
        tk.Frame(isi, bg=ui.GARIS, height=1).grid(
            row=1, column=0, columnspan=2, sticky="ew", pady=(ui.px(6), jarak))

        self.kartu_kategori = {}
        for kolom, (jenis, ket, ikon) in enumerate((
                ("Organik", "Daun & sisa", ui.ikon_organik),
                ("Anorganik", "Botol, kaleng, dus", ui.ikon_anorganik))):
            kartu = ui.KartuKategori(isi, jenis, ket, ikon,
                                     lambda j=jenis: self._pilih_jenis(j))
            kartu.grid(row=2, column=kolom, sticky="ew",
                       padx=(0, ui.px(4)) if kolom == 0 else (ui.px(4), 0))
            self.kartu_kategori[jenis] = kartu

        self._label(isi, "Nama Nasabah", 13, ui.TINTA, True).grid(
            row=3, column=0, columnspan=2, sticky="w", pady=(jarak, ui.px(3)))
        self.isian_nama = ui.Isian(isi, self.var_nama, "Contoh: Budi Santoso")
        self.isian_nama.grid(row=4, column=0, columnspan=2, sticky="ew")

        self._label(isi, "Jenis Sampah", 13, ui.TINTA, True).grid(
            row=5, column=0, sticky="w", pady=(jarak, ui.px(3)))
        self._label(isi, "Berat (kg)", 13, ui.TINTA, True).grid(
            row=5, column=1, sticky="w", pady=(jarak, ui.px(3)), padx=(ui.px(6), 0))
        self.combo_jenis = ttk.Combobox(
            isi, textvariable=self.var_jenis, values=sorted(JENIS_SAMPAH),
            state="readonly", style="Ampah.TCombobox", font=ui.font(13), width=8)
        self.combo_jenis.grid(row=6, column=0, sticky="ew", padx=(0, ui.px(6)))
        self.combo_jenis.bind("<<ComboboxSelected>>",
                              lambda e: self.combo_jenis.selection_clear())
        self.isian_berat = ui.Isian(isi, self.var_berat, "0.0", mono=True)
        self.isian_berat.grid(row=6, column=1, sticky="ew", padx=(ui.px(6), 0))

        self._buat_estimasi(isi).grid(row=7, column=0, columnspan=2,
                                      sticky="ew", pady=(jarak, 0))
        self.banner = ui.Banner(isi)
        self.banner.grid(row=8, column=0, columnspan=2, sticky="ew",
                         pady=(ui.px(6), 0))

        isi.grid_rowconfigure(9, weight=1)
        bawah = tk.Frame(isi, bg=ui.PUTIH)
        bawah.grid(row=10, column=0, columnspan=2, sticky="ew")
        tk.Frame(bawah, bg=ui.GARIS, height=1).grid(
            row=0, column=0, columnspan=3, sticky="ew", pady=(ui.px(6), ui.px(8)))
        for kolom, (teks, perintah, gaya) in enumerate((
                ("Tambah", self.aksi_tambah, "utama"),
                ("Ubah", self.aksi_ubah, "biasa"),
                ("Hapus", self.aksi_hapus, "bahaya"))):
            bawah.grid_columnconfigure(kolom, weight=1, uniform="t")
            ui.Tombol(bawah, teks, perintah, gaya).grid(
                row=1, column=kolom, sticky="ew",
                padx=(0 if kolom == 0 else ui.px(4), 0 if kolom == 2 else ui.px(4)))
        ui.Tombol(bawah, "Bersihkan", self.aksi_bersihkan, "halus", tinggi=32,
                  ukuran_font=12).grid(row=2, column=0, columnspan=3,
                                       sticky="ew", pady=(ui.px(8), 0))

    def _buat_estimasi(self, induk):
        self.kotak_estimasi = ui.KartuFlash(induk, ui.PUTIH, isi=ui.MINT,
                                            garis=ui.MINT_GARIS, pad=10)
        isi = self.kotak_estimasi.isi
        isi.grid_columnconfigure(0, weight=1, uniform="e")
        isi.grid_columnconfigure(1, weight=1, uniform="e")
        judul = tk.Frame(isi, bg=ui.MINT)
        judul.grid(row=0, column=0, columnspan=2, sticky="ew")
        ui.kanvas_ikon(judul, ui.ikon_daun, 18, ui.MINT).pack(side="left")
        self._label(judul, "Estimasi Otomatis", 14, ui.HIJAU_TUA, True).pack(
            side="left", padx=ui.px(6))
        ui.kanvas_ikon(judul, ui.ikon_rp, 20, ui.MINT).pack(side="right")
        self._label(isi, "Estimasi Nilai (Rp)").grid(row=1, column=0, sticky="w",
                                                     pady=(ui.px(5), 0))
        self._label(isi, "Estimasi Poin").grid(row=1, column=1, sticky="w",
                                               pady=(ui.px(5), 0))
        self.lbl_est_nilai = self._label(isi, "Rp0", 16, ui.HIJAU_TUA, True)
        self.lbl_est_nilai.grid(row=2, column=0, sticky="w")
        self.lbl_est_poin = self._label(isi, "0 Poin", 16, ui.HIJAU_TUA, True)
        self.lbl_est_poin.grid(row=2, column=1, sticky="w")
        self._label(isi, "Organik: Rp2.000 & 2 poin/kg  |  "
                         "Anorganik: Rp5.000 & 5 poin/kg", 11).grid(
            row=3, column=0, columnspan=2, sticky="w", pady=(ui.px(6), 0))
        return self.kotak_estimasi

    def _buat_tabel(self, induk):
        kartu = ui.Kartu(induk, ui.CANVAS, penuh=True)
        kartu.grid(row=0, column=1, sticky="nsew", padx=(ui.px(8), 0))
        isi = kartu.isi
        isi.grid_columnconfigure(0, weight=1)
        isi.grid_rowconfigure(2, weight=1)

        kepala = tk.Frame(isi, bg=ui.PUTIH)
        kepala.grid(row=0, column=0, sticky="ew")
        judul = tk.Frame(kepala, bg=ui.PUTIH)
        judul.pack(side="left")
        self._label(judul, "Tabel Riwayat Setoran", 16, ui.TINTA, True).pack(anchor="w")
        self._label(judul, "Daftar catatan setoran sampah").pack(anchor="w")
        ui.Tombol(kepala, "Export Excel (.xlsx)", self.aksi_export, lebar=160,
                  tinggi=30, ukuran_font=12).pack(side="right")
        self.lbl_jumlah = self._label(kepala, "0 data tersimpan")
        self.lbl_jumlah.pack(side="right", padx=ui.px(12))
        tk.Frame(isi, bg=ui.GARIS, height=1).grid(row=1, column=0, sticky="ew",
                                                  pady=(ui.px(6), ui.px(9)))

        bingkai = tk.Frame(isi, bg=ui.GARIS, padx=1, pady=1)
        bingkai.grid(row=2, column=0, sticky="nsew")
        bingkai.grid_columnconfigure(0, weight=1)
        bingkai.grid_rowconfigure(0, weight=1)
        kolom = ("id", "nama", "jenis", "berat", "nilai", "poin")
        self.tabel = ttk.Treeview(bingkai, columns=kolom, show="headings",
                                  style="Ampah.Treeview", selectmode="browse",
                                  height=5)
        for nama, judul_kolom, lebar, rata in (
                ("id", "ID", 46, "w"), ("nama", "Nama Nasabah", 170, "w"),
                ("jenis", "Jenis", 115, "w"), ("berat", "Berat (kg)", 90, "e"),
                ("nilai", "Nilai (Rp)", 110, "e"), ("poin", "Poin", 70, "e")):
            self.tabel.heading(nama, text=judul_kolom, anchor=rata)
            self.tabel.column(nama, width=ui.px(lebar), minwidth=ui.px(40),
                              anchor=rata, stretch=nama != "id")
        self.tabel.tag_configure("ganjil", background=ui.PUTIH)
        self.tabel.tag_configure("genap", background=ui.ZEBRA)
        self.tabel.grid(row=0, column=0, sticky="nsew")
        gulir = ttk.Scrollbar(bingkai, orient="vertical", command=self.tabel.yview,
                              style="Ampah.Vertical.TScrollbar")
        gulir.grid(row=0, column=1, sticky="ns")

        def atur_gulir(awal, akhir):
            # Scrollbar hanya muncul bila data melebihi tinggi tabel
            if float(awal) <= 0 and float(akhir) >= 1:
                gulir.grid_remove()
            else:
                gulir.grid()
            gulir.set(awal, akhir)

        self.tabel.configure(yscrollcommand=atur_gulir)
        self.tabel.bind("<<TreeviewSelect>>", self._saat_baris_dipilih)

        petunjuk = self.petunjuk = ui.Kartu(isi, ui.PUTIH, isi=ui.CANVAS, garis=ui.CANVAS, pad=10)
        petunjuk.grid(row=3, column=0, sticky="ew", pady=(ui.px(10), 0))
        ui.kanvas_ikon(petunjuk.isi, ui.ikon_tempat_sampah, 30, ui.CANVAS).pack(
            side="left", padx=(ui.px(2), ui.px(12)))
        teks = tk.Frame(petunjuk.isi, bg=ui.CANVAS)
        teks.pack(side="left")
        self._label(teks, "Petunjuk Pengelolaan Data", 12, ui.TINTA, True).pack(anchor="w")
        self._label(teks, "Klik salah satu baris untuk memuat data ke form "
                          "(Ubah / Hapus).").pack(anchor="w")

    # ================= Logika form =================
    def _pilih_jenis(self, jenis):
        self.var_jenis.set(jenis)
        for nama, kartu in self.kartu_kategori.items():
            kartu.pilih(nama == jenis)

    def _saat_form_berubah(self, *_):
        if self.banner.jenis == "error":
            self.banner.sembunyikan()
        jenis = self.var_jenis.get()
        for nama, kartu in self.kartu_kategori.items():
            kartu.pilih(nama == jenis)
        self._perbarui_estimasi()

    def _perbarui_estimasi(self):
        try:
            # Nama sementara: estimasi hanya butuh jenis dan berat
            contoh = buat_setoran(self.var_jenis.get(), "Estimasi",
                                  self.var_berat.get())
        except ValidasiSetoranError:
            hasil = ("Rp0", "0 Poin")
        else:
            poin = format_angka(contoh.hitung_poin()).removesuffix(".0")
            hasil = (format_rupiah(contoh.hitung_nilai()), f"{poin} Poin")
        if hasil != self._estimasi:
            self._estimasi = hasil
            self.lbl_est_nilai.configure(text=hasil[0])
            self.lbl_est_poin.configure(text=hasil[1])
            self.kotak_estimasi.flash()

    def _baca_form(self, id_setoran=None):
        return buat_setoran(self.var_jenis.get(), self.var_nama.get(),
                            self.var_berat.get(), id_setoran)

    def _kosongkan_form(self):
        self.id_terpilih = None
        self.lbl_mode.place_forget()
        self.tabel.selection_set(())
        self.var_nama.set("")
        self.var_berat.set("")

    def _saat_baris_dipilih(self, _=None):
        pilihan = self.tabel.selection()
        if not pilihan:
            return
        setoran = self.data[int(pilihan[0])]
        self.id_terpilih = setoran.id
        self.var_nama.set(setoran.nama)
        self.var_berat.set(format_angka(setoran.berat))
        self._pilih_jenis(setoran.JENIS)
        self.banner.sembunyikan()
        self.lbl_mode.place(relx=1.0, y=0, anchor="ne")

    def _tampilkan_error(self, galat):
        self.banner.tampilkan(str(galat))
        field = getattr(galat, "field", None)
        if field == "nama":
            self.isian_nama.sorot_error()
        elif field == "berat":
            self.isian_berat.sorot_error()

    def report_callback_exception(self, jenis, galat, jejak):
        """Jaring pengaman: error tak terduga tampil di banner, bukan crash."""
        if sys.stderr:
            super().report_callback_exception(jenis, galat, jejak)
        self.banner.tampilkan(f"Terjadi kesalahan: {galat}")

    # ================= CRUD =================
    def muat_data(self):
        """Read: ambil list of objects dari database lalu isi tabel."""
        try:
            daftar = self.db.ambil_semua()
        except (sqlite3.Error, ValidasiSetoranError) as galat:
            self.banner.tampilkan(f"Gagal membaca database: {galat}")
        else:
            self.data = {s.id: s for s in daftar}
            self.tabel.delete(*self.tabel.get_children())
            for urutan, s in enumerate(daftar):
                simbol = "● " if s.JENIS == "Anorganik" else "○ "
                self.tabel.insert(
                    "", "end", iid=str(s.id),
                    tags=("genap" if urutan % 2 else "ganjil",),
                    values=(s.id, s.nama, simbol + s.JENIS, format_angka(s.berat),
                            format_rupiah(s.hitung_nilai()),
                            format_angka(s.hitung_poin())))
            self._perbarui_ringkasan(daftar)
        finally:
            self.tabel.selection_set(())

    def _perbarui_ringkasan(self, daftar):
        jumlah = len(daftar)
        poin = round(sum(s.hitung_poin() for s in daftar), 2)
        self.lbl_total_setoran.configure(text=f"{jumlah} Transaksi")
        self.lbl_total_poin.configure(text=f"{format_angka(poin)} Poin")
        self.lbl_jumlah.configure(text=f"{jumlah} data tersimpan")
        if self._ringkasan is not None and self._ringkasan != (jumlah, poin):
            self.pill_setoran.flash()
            self.pill_poin.flash()
        self._ringkasan = (jumlah, poin)

    def aksi_tambah(self):
        try:
            self.configure(cursor="watch")
            setoran = self.db.tambah(self._baca_form())
        except ValidasiSetoranError as galat:
            self._tampilkan_error(galat)
        except sqlite3.Error as galat:
            self._tampilkan_error(f"Gagal menyimpan: {galat}")
        else:
            self._kosongkan_form()
            self.muat_data()
            self.tabel.see(str(setoran.id))
            self.banner.tampilkan(f"Setoran {setoran.nama} berhasil ditambahkan.",
                                  "sukses")
        finally:
            self.configure(cursor="")

    def aksi_ubah(self):
        try:
            self.configure(cursor="watch")
            if self.id_terpilih is None:
                raise ValidasiSetoranError("Klik dulu baris tabel yang akan diubah!")
            setoran = self._baca_form(self.id_terpilih)
            self.db.ubah(setoran)
        except ValidasiSetoranError as galat:
            self._tampilkan_error(galat)
        except sqlite3.Error as galat:
            self._tampilkan_error(f"Gagal mengubah: {galat}")
        else:
            self._kosongkan_form()
            self.muat_data()
            self.tabel.see(str(setoran.id))
            self.banner.tampilkan(f"Data ID {setoran.id} berhasil diubah.", "sukses")
        finally:
            self.configure(cursor="")

    def aksi_hapus(self):
        try:
            if self.id_terpilih is None:
                raise ValidasiSetoranError("Klik dulu baris tabel yang akan dihapus!")
            setoran = self.data[self.id_terpilih]
            if not messagebox.askyesno(
                    "Hapus setoran", f"Hapus data ini?\n\n{setoran}", parent=self):
                return
            self.db.hapus(setoran.id)
        except ValidasiSetoranError as galat:
            self._tampilkan_error(galat)
        except sqlite3.Error as galat:
            self._tampilkan_error(f"Gagal menghapus: {galat}")
        else:
            self._kosongkan_form()
            self.muat_data()
            self.banner.tampilkan(f"Data {setoran.nama} berhasil dihapus.", "sukses")
        finally:
            self.configure(cursor="")

    def aksi_bersihkan(self):
        self._kosongkan_form()
        self._pilih_jenis("Anorganik")
        self.banner.sembunyikan()
        self.isian_nama.entry.focus_set()

    def aksi_export(self):
        path = filedialog.asksaveasfilename(
            parent=self, title="Simpan riwayat setoran",
            defaultextension=".xlsx", initialfile="riwayat_setoran.xlsx",
            filetypes=[("Excel Workbook", "*.xlsx")])
        if not path:
            return  # pengguna menekan Batal
        try:
            self.configure(cursor="watch")
            self.update_idletasks()
            jumlah = self.db.export_excel(path)
        except ExportDataError as galat:
            self._tampilkan_error(galat)
        else:
            self.banner.tampilkan(
                f"{jumlah} data diexport ke {os.path.basename(path)}", "sukses")
        finally:
            self.configure(cursor="")


def main():
    if sys.platform == "win32":
        try:  # teks tajam di layar DPI tinggi + ikon taskbar sendiri
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
                "AmpahCoin.BankSampah")
        except (AttributeError, OSError):
            pass
    try:
        aplikasi = AplikasiGUI()
    except (sqlite3.Error, OSError) as galat:
        akar = tk.Tk()
        akar.withdraw()
        messagebox.showerror("Ampah Coin", f"Database tidak bisa dibuka:\n{galat}")
        akar.destroy()
    else:
        aplikasi.mainloop()


if __name__ == "__main__":
    main()
