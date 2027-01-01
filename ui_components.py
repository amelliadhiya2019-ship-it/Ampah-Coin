"""Komponen GUI kustom (sudut membulat, ikon vektor, animasi .after).

Semua digambar di tk.Canvas sehingga tidak butuh library tambahan.
"""

import time
import tkinter as tk
import tkinter.font as tkfont

# ----- Warna (mengikuti desain Google Stitch) -----
CANVAS = "#F4F6F8"
PUTIH = "#FFFFFF"
GARIS = "#DCE2E0"
ZEBRA = "#F8FAF9"
HIJAU = "#4E8D68"
HIJAU_TUA = "#2A6A48"
HIJAU_TEKAN = "#21553A"
MINT = "#E8F3EC"
MINT_GARIS = "#CBE2D4"
MINT_FLASH = "#C5E6D1"
TINTA = "#1F2924"
SAGE = "#64706A"
MERAH = "#C94A4A"
MERAH_TUA = "#AA3436"
MERAH_TINT = "#FDECEC"
MERAH_GARIS = "#F3C4C4"

# Diisi oleh siapkan_tema() setelah jendela Tk dibuat
SKALA = 1.0
FONT = "DejaVu Sans"
FONT_MONO = "DejaVu Sans Mono"


def siapkan_tema(root):
    """Menentukan font dan skala layar (aman untuk DPI 100% sampai 200%)."""
    global SKALA, FONT, FONT_MONO
    dpi = root.winfo_fpixels("1i") / 96
    muat = min(root.winfo_screenwidth() / 1280,
               (root.winfo_screenheight() - 80) / 690)
    SKALA = max(0.75, min(dpi, muat))
    tersedia = set(tkfont.families(root))
    FONT = next((f for f in ("Segoe UI", "Inter", "DejaVu Sans") if f in tersedia),
                "TkDefaultFont")
    FONT_MONO = next((f for f in ("Consolas", "DejaVu Sans Mono") if f in tersedia),
                     "TkFixedFont")


def px(nilai):
    return int(round(nilai * SKALA))


def font(ukuran, tebal=False, mono=False):
    # Ukuran negatif = satuan piksel, agar konsisten dengan px()
    return (FONT_MONO if mono else FONT, -px(ukuran), "bold" if tebal else "normal")


def campur(warna_a, warna_b, t):
    """Warna di antara a dan b (t = 0 sampai 1)."""
    a = [int(warna_a[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(warna_b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * t) for x, y in zip(a, b))


class Animator:
    """Tween ringan berbasis .after(). Satu 'kunci' = satu animasi aktif."""

    def __init__(self, widget):
        self.widget = widget
        self._job = {}

    def jalankan(self, kunci, durasi, langkah, selesai=None):
        self.batal(kunci)
        mulai = time.monotonic()

        def bingkai():
            t = min(1.0, (time.monotonic() - mulai) * 1000 / durasi)
            try:
                langkah(1 - (1 - t) ** 3)  # ease-out
                if t < 1:
                    self._job[kunci] = self.widget.after(16, bingkai)
                else:
                    self._job.pop(kunci, None)
                    if selesai:
                        selesai()
            except tk.TclError:  # widget sudah ditutup
                self._job.pop(kunci, None)

        bingkai()

    def batal(self, kunci):
        job = self._job.pop(kunci, None)
        if job:
            self.widget.after_cancel(job)


def titik_bulat(x1, y1, x2, y2, r):
    """Titik polygon persegi bersudut bulat (dipakai dengan smooth=True)."""
    r = max(0, min(r, (x2 - x1) / 2, (y2 - y1) / 2))
    return [x1 + r, y1, x1 + r, y1, x2 - r, y1, x2 - r, y1, x2, y1,
            x2, y1 + r, x2, y1 + r, x2, y2 - r, x2, y2 - r, x2, y2,
            x2 - r, y2, x2 - r, y2, x1 + r, y2, x1 + r, y2, x1, y2,
            x1, y2 - r, x1, y2 - r, x1, y1 + r, x1, y1 + r, x1, y1]


def kotak_bulat(canvas, x1, y1, x2, y2, r, **opsi):
    return canvas.create_polygon(titik_bulat(x1, y1, x2, y2, r), smooth=True, **opsi)


def ganti_latar(widget, warna):
    widget.configure(bg=warna)
    for anak in widget.winfo_children():
        ganti_latar(anak, warna)


# ================= Ikon vektor (grid 36 x 36) =================
def _ikon(canvas, x, y, ukuran):
    k = px(ukuran) / 36

    def titik(*xy):
        return [(x if i % 2 == 0 else y) + v * k for i, v in enumerate(xy)]

    return titik, k


def _daun(canvas, titik, k, xy, isi):
    canvas.create_polygon(titik(*xy), smooth=True, fill=isi, outline=HIJAU_TUA,
                          width=max(1, 1.3 * k))


def ikon_logo(canvas, x, y, ukuran=34):
    t, k = _ikon(canvas, x, y, ukuran)
    canvas.create_oval(*t(4.5, 6.5, 29.5, 31.5), fill=PUTIH, outline=HIJAU_TUA,
                       width=2 * k)
    canvas.create_oval(*t(7.5, 9.5, 26.5, 28.5), fill=MINT, outline=HIJAU,
                       dash=(2, 2))
    canvas.create_line(*t(17, 25, 17, 14), fill=HIJAU_TUA, width=2 * k)
    _daun(canvas, t, k, (17, 17, 17, 17, 18, 11, 26, 10, 26, 10, 24, 17, 17, 17), HIJAU)
    _daun(canvas, t, k, (17, 20, 17, 20, 15, 14, 9, 14, 9, 14, 11, 20, 17, 20), MINT)
    canvas.create_oval(*t(26, 5, 31, 10), fill=HIJAU, outline="")


def ikon_organik(canvas, x, y, ukuran=34):
    t, k = _ikon(canvas, x, y, ukuran)
    canvas.create_line(*t(18, 29, 18, 15), fill=HIJAU_TUA, width=1.8 * k)
    _daun(canvas, t, k, (18, 18, 18, 18, 19, 10, 29, 10, 29, 10, 27, 19, 18, 18), HIJAU)
    _daun(canvas, t, k, (18, 21, 18, 21, 16, 14, 8, 14, 8, 14, 10, 21, 18, 21), MINT)
    _daun(canvas, t, k, (7, 27, 7, 27, 12, 23, 16, 28, 16, 28, 10, 30, 7, 27), MERAH_TINT)
    _daun(canvas, t, k, (20, 28, 20, 28, 24, 23, 29, 27, 29, 27, 26, 30, 20, 28), MINT)


def ikon_anorganik(canvas, x, y, ukuran=34):
    t, k = _ikon(canvas, x, y, ukuran)
    garis = max(1, 1.3 * k)
    opsi = {"outline": HIJAU_TUA, "width": garis}
    canvas.create_rectangle(*t(19, 17, 31, 28), fill=MINT, **opsi)          # dus
    canvas.create_line(*t(19, 21, 31, 21), fill=HIJAU)
    canvas.create_line(*t(25, 17, 25, 21), fill=HIJAU)
    canvas.create_rectangle(*t(11, 6, 15, 9), fill=HIJAU, **opsi)           # tutup
    canvas.create_polygon(titik_bulat(*t(9, 9, 17, 29), 4 * k), smooth=True,
                          fill=PUTIH, **opsi)                               # botol
    canvas.create_rectangle(*t(9.5, 16, 16.5, 21), fill=MINT, outline=HIJAU)
    canvas.create_rectangle(*t(3, 19, 10, 29), fill=MINT, **opsi)           # kaleng
    canvas.create_line(*t(4.5, 23, 8.5, 23), fill=HIJAU, width=garis)


def ikon_daun(canvas, x, y, ukuran=18):
    t, k = _ikon(canvas, x, y, ukuran)
    _daun(canvas, t, k, (6, 30, 6, 30, 5, 8, 31, 7, 31, 7, 30, 31, 6, 30), HIJAU)
    canvas.create_line(*t(7, 29, 21, 16), fill=PUTIH, width=max(1, 2 * k))


def ikon_dokumen(canvas, x, y, ukuran=24):
    t, k = _ikon(canvas, x, y, ukuran)
    canvas.create_polygon(titik_bulat(*t(6, 4, 30, 32), 6 * k), smooth=True,
                          fill=PUTIH, outline=HIJAU_TUA, width=max(1, 2 * k))
    for baris, ujung in ((13, 24), (18, 24), (23, 19)):
        canvas.create_line(*t(12, baris, ujung, baris), fill=HIJAU,
                           width=max(1, 2 * k))


def ikon_poin(canvas, x, y, ukuran=24):
    t, k = _ikon(canvas, x, y, ukuran)
    canvas.create_oval(*t(4, 4, 32, 32), fill=PUTIH, outline=HIJAU_TUA,
                       width=max(1, 2 * k))
    _daun(canvas, t, k, (13, 23, 13, 23, 12, 13, 24, 12, 24, 12, 23, 23, 13, 23), HIJAU)


def ikon_rp(canvas, x, y, ukuran=20):
    t, k = _ikon(canvas, x, y, ukuran)
    canvas.create_oval(*t(4, 4, 32, 32), fill=PUTIH, outline=HIJAU_TUA,
                       width=max(1, 2 * k))
    canvas.create_text(*t(18, 18), text="Rp", fill=HIJAU_TUA,
                       font=font(8, tebal=True))


def ikon_tempat_sampah(canvas, x, y, ukuran=24):
    t, k = _ikon(canvas, x, y, ukuran)
    garis = max(1, 2 * k)
    canvas.create_line(*t(6, 9, 30, 9), fill=HIJAU_TUA, width=garis)
    canvas.create_line(*t(14, 5, 22, 5), fill=HIJAU_TUA, width=garis)
    canvas.create_polygon(t(9, 9, 11, 32, 25, 32, 27, 9), fill=PUTIH,
                          outline=HIJAU_TUA, width=garis)
    _daun(canvas, t, k, (15, 24, 15, 24, 15, 17, 22, 17, 22, 17, 22, 24, 15, 24), HIJAU)


def kanvas_ikon(induk, gambar, ukuran, latar):
    canvas = tk.Canvas(induk, width=px(ukuran), height=px(ukuran), bg=latar,
                       highlightthickness=0)
    gambar(canvas, 0, 0, ukuran)
    return canvas


# ================= Widget =================
class Kartu(tk.Canvas):
    """Panel bersudut bulat. Letakkan isi di dalam .isi (tk.Frame)."""

    def __init__(self, induk, latar_luar, isi=PUTIH, garis=GARIS, radius=12,
                 pad=16, penuh=False, pas_lebar=False):
        super().__init__(induk, bg=latar_luar, highlightthickness=0,
                         width=10, height=10)
        self.warna_isi, self.warna_garis = isi, garis
        self.radius, self.pad = px(radius), px(pad)
        self.penuh, self.pas_lebar = penuh, pas_lebar
        self.isi = tk.Frame(self, bg=isi)
        self._bentuk = kotak_bulat(self, 0, 0, 10, 10, self.radius,
                                   fill=isi, outline=garis)
        self._jendela = self.create_window(self.pad, self.pad, anchor="nw",
                                           window=self.isi)
        self.bind("<Configure>", self._atur)
        self.isi.bind("<Configure>", self.ukur)

    def ukur(self, _=None):
        """Menyesuaikan ukuran kartu dengan isinya (kecuali kartu 'penuh')."""
        if self.penuh:
            return
        self.configure(height=self.isi.winfo_reqheight() + 2 * self.pad)
        if self.pas_lebar:
            self.configure(width=self.isi.winfo_reqwidth() + 2 * self.pad)

    def _atur(self, _=None):
        lebar, tinggi = self.winfo_width(), self.winfo_height()
        self.coords(self._bentuk,
                    *titik_bulat(1, 1, lebar - 2, tinggi - 2, self.radius))
        if not self.pas_lebar:
            self.itemconfigure(self._jendela, width=max(1, lebar - 2 * self.pad))
        if self.penuh:
            self.itemconfigure(self._jendela, height=max(1, tinggi - 2 * self.pad))

    def warnai(self, isi, garis=None):
        self.itemconfigure(self._bentuk, fill=isi, outline=garis or self.warna_garis)
        ganti_latar(self.isi, isi)


class KartuFlash(Kartu):
    """Kartu yang berkedip lembut saat datanya berubah."""

    def __init__(self, *argumen, **opsi):
        super().__init__(*argumen, **opsi)
        self.animasi = Animator(self)

    def flash(self):
        self.animasi.jalankan("flash", 650, lambda t: self.warnai(
            campur(MINT_FLASH, self.warna_isi, t),
            campur(HIJAU, self.warna_garis, t)))


class Tombol(tk.Canvas):
    """Tombol bulat dengan hover, efek tekan, dan fokus keyboard."""

    GAYA = {
        # isi, hover, tekan, teks, garis
        "utama": (HIJAU_TUA, HIJAU, HIJAU_TEKAN, PUTIH, HIJAU_TUA),
        "biasa": (PUTIH, CANVAS, MINT_GARIS, TINTA, GARIS),
        "bahaya": (PUTIH, MERAH_TINT, MERAH_GARIS, MERAH, GARIS),
        "halus": (CANVAS, MINT, MINT_GARIS, SAGE, GARIS),
    }

    def __init__(self, induk, teks, perintah, gaya="biasa", latar=PUTIH,
                 tinggi=36, lebar=80, ukuran_font=13):
        super().__init__(induk, bg=latar, highlightthickness=0, takefocus=1,
                         width=px(lebar), height=px(tinggi), cursor="hand2")
        self.perintah = perintah
        self.isi, self.hover, self.tekan, self.fg, self.garis = self.GAYA[gaya]
        self.warna = self.isi
        self.animasi = Animator(self)
        self._bentuk = kotak_bulat(self, 0, 0, 10, 10, px(8), fill=self.isi,
                                   outline=self.garis)
        self._teks = self.create_text(0, 0, text=teks, fill=self.fg,
                                      font=font(ukuran_font, tebal=True))
        self._di_dalam = False
        self.bind("<Configure>", self._atur)
        self.bind("<Enter>", self._masuk)
        self.bind("<Leave>", self._keluar)
        self.bind("<ButtonPress-1>", self._ditekan)
        self.bind("<ButtonRelease-1>", self._dilepas)
        self.bind("<Return>", self._tombol_keyboard)
        self.bind("<space>", self._tombol_keyboard)
        self.bind("<FocusIn>", lambda e: self.itemconfigure(
            self._bentuk, outline=HIJAU, width=2))
        self.bind("<FocusOut>", lambda e: self.itemconfigure(
            self._bentuk, outline=self.garis, width=1))

    def _atur(self, _=None):
        lebar, tinggi = self.winfo_width(), self.winfo_height()
        self.coords(self._bentuk, *titik_bulat(1, 1, lebar - 2, tinggi - 2, px(8)))
        self.coords(self._teks, lebar / 2, tinggi / 2)

    def _isi_warna(self, warna):
        self.warna = warna
        self.itemconfigure(self._bentuk, fill=warna)

    def _ke_warna(self, tujuan, durasi=130):
        asal = self.warna
        self.animasi.jalankan("warna", durasi,
                              lambda t: self._isi_warna(campur(asal, tujuan, t)))

    def _masuk(self, _):
        self._di_dalam = True
        self._ke_warna(self.hover)

    def _keluar(self, _):
        self._di_dalam = False
        self._ke_warna(self.isi, 180)

    def _ditekan(self, _):
        self.animasi.batal("warna")
        self._isi_warna(self.tekan)
        self.move(self._teks, 0, px(1))

    def _dilepas(self, _):
        self._atur()
        self._ke_warna(self.hover if self._di_dalam else self.isi)
        if self._di_dalam:
            self.perintah()

    def _tombol_keyboard(self, _):
        self._isi_warna(self.tekan)
        self._ke_warna(self.isi, 200)
        self.perintah()
        return "break"  # agar Enter tidak diproses dua kali oleh jendela


class KartuKategori(tk.Canvas):
    """Kartu pilihan Organik / Anorganik beserta ilustrasinya."""

    def __init__(self, induk, judul, keterangan, ikon, perintah):
        super().__init__(induk, bg=PUTIH, highlightthickness=0, takefocus=1,
                         width=10, height=px(58), cursor="hand2")
        self.terpilih = False
        self._hover = 0.0
        self.animasi = Animator(self)
        self._bentuk = kotak_bulat(self, 0, 0, 10, 10, px(10))
        kotak_bulat(self, px(8), px(8), px(50), px(50), px(6), fill=PUTIH,
                    outline=GARIS)
        ikon(self, px(12), px(12), 34)
        self._judul = self.create_text(px(58), px(20), anchor="w", text=judul,
                                       font=font(13, tebal=True))
        self.create_text(px(58), px(39), anchor="w", text=keterangan, fill=SAGE,
                         font=font(11))
        self.bind("<Configure>", lambda e: self._gambar())
        self.bind("<Enter>", lambda e: self._ke_hover(1.0))
        self.bind("<Leave>", lambda e: self._ke_hover(0.0))
        self.bind("<FocusIn>", lambda e: self._ke_hover(1.0))
        self.bind("<FocusOut>", lambda e: self._ke_hover(0.0))
        for kejadian in ("<Button-1>", "<space>", "<Return>"):
            self.bind(kejadian, lambda e: (perintah(), "break")[1])

    def _ke_hover(self, tujuan):
        asal = self._hover

        def langkah(t):
            self._hover = asal + (tujuan - asal) * t
            self._gambar()

        self.animasi.jalankan("hover", 150, langkah)

    def _gambar(self):
        lebar, tinggi = self.winfo_width(), self.winfo_height()
        isi = MINT if self.terpilih else campur(CANVAS, MINT, self._hover * 0.7)
        garis = HIJAU if self.terpilih else campur(GARIS, HIJAU, self._hover)
        self.coords(self._bentuk, *titik_bulat(1, 1, lebar - 2, tinggi - 2, px(10)))
        self.itemconfigure(self._bentuk, fill=isi, outline=garis)
        self.itemconfigure(self._judul,
                           fill=HIJAU_TUA if self.terpilih else TINTA)

    def pilih(self, ya):
        self.terpilih = ya
        self._gambar()


class Isian(tk.Canvas):
    """Kotak teks bersudut bulat dengan placeholder."""

    def __init__(self, induk, variabel, contoh, mono=False):
        super().__init__(induk, bg=PUTIH, highlightthickness=0, width=10,
                         height=px(36))
        self.variabel = variabel
        self.animasi = Animator(self)
        self._bentuk = kotak_bulat(self, 0, 0, 10, 10, px(8), fill=PUTIH,
                                   outline=GARIS)
        self.entry = tk.Entry(self, textvariable=variabel, relief="flat", bd=0,
                              bg=PUTIH, fg=TINTA, insertbackground=TINTA,
                              highlightthickness=0, font=font(13, mono=mono))
        self._jendela = self.create_window(px(12), px(18), anchor="w",
                                           window=self.entry)
        self._contoh = tk.Label(self.entry, text=contoh, bg=PUTIH, fg="#8A948F",
                                font=font(13, mono=mono), cursor="xterm",
                                padx=0, pady=0, bd=0)
        self._contoh.bind("<Button-1>", lambda e: self.entry.focus_set())
        variabel.trace_add("write", lambda *a: self._placeholder())
        self.bind("<Configure>", self._atur)
        self.bind("<Button-1>", lambda e: self.entry.focus_set())
        self.entry.bind("<FocusIn>", lambda e: self._garis(HIJAU))
        self.entry.bind("<FocusOut>", lambda e: self._garis(GARIS))
        self._placeholder()

    def _atur(self, _=None):
        lebar = self.winfo_width()
        self.coords(self._bentuk, *titik_bulat(1, 1, lebar - 2, px(36) - 2, px(8)))
        self.itemconfigure(self._jendela, width=max(1, lebar - px(24)))

    def _placeholder(self):
        if self.variabel.get():
            self._contoh.place_forget()
        else:
            self._contoh.place(x=px(2), rely=0.5, anchor="w")

    def _garis(self, warna):
        self.animasi.batal("sorot")
        self.itemconfigure(self._bentuk, outline=warna)

    def sorot_error(self):
        """Garis merah lembut pada field yang salah, lalu memudar."""
        self.entry.focus_set()
        self.animasi.jalankan("sorot", 1800, lambda t: self.itemconfigure(
            self._bentuk, outline=campur(MERAH, HIJAU, t ** 4)))


class Banner(tk.Canvas):
    """Pesan inline. Muncul/hilang dengan fade + geser, tanpa menggeser layout."""

    def __init__(self, induk):
        super().__init__(induk, bg=PUTIH, highlightthickness=0, width=10,
                         height=px(36))
        self.animasi = Animator(self)
        self.tingkat = 0.0  # 0 = tersembunyi, 1 = tampil penuh
        self.jenis = "error"
        self.pesan = ""
        self._timer = None
        self.bind("<Configure>", lambda e: self._gambar())

    def _gambar(self):
        self.delete("all")
        if self.tingkat <= 0:
            return
        if self.jenis == "error":
            isi, garis, teks, simbol = MERAH_TINT, MERAH_GARIS, MERAH_TUA, "!"
        else:
            isi, garis, teks, simbol = MINT, MINT_GARIS, HIJAU_TUA, "✓"
        t = self.tingkat
        geser = (1 - t) * px(8)
        lebar, tinggi = self.winfo_width(), px(36)
        warna_teks = campur(PUTIH, teks, t)
        kotak_bulat(self, 1, 1 + geser, lebar - 2, tinggi - 2 + geser, px(8),
                    fill=campur(PUTIH, isi, t), outline=campur(PUTIH, garis, t))
        self.create_oval(px(12), px(10) + geser, px(28), px(26) + geser,
                         outline=warna_teks, width=px(2))
        self.create_text(px(20), px(18) + geser, text=simbol, fill=warna_teks,
                         font=font(11, tebal=True))
        self.create_text(px(36), px(18) + geser, anchor="w", text=self.pesan,
                         fill=warna_teks, font=font(11),
                         width=max(1, lebar - px(44)))

    def _ke(self, tujuan, durasi):
        asal = self.tingkat

        def langkah(t):
            self.tingkat = asal + (tujuan - asal) * t
            self._gambar()

        self.animasi.jalankan("fade", durasi, langkah)

    def tampilkan(self, pesan, jenis="error"):
        if self._timer:
            self.after_cancel(self._timer)
            self._timer = None
        self.pesan, self.jenis, self.tingkat = pesan, jenis, 0.0
        self._ke(1.0, 220)
        if jenis == "sukses":
            self._timer = self.after(3500, self.sembunyikan)

    def sembunyikan(self):
        if self._timer:
            self.after_cancel(self._timer)
            self._timer = None
        if self.tingkat > 0:
            self._ke(0.0, 180)
