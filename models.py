"""Model data: Abstract Base Class SetoranSampah dan dua subclass-nya."""

import math
from abc import ABC, abstractmethod

from exceptions import ValidasiSetoranError

PANJANG_NAMA_MAKS = 50
BERAT_MAKS = 10_000.0  # kg per satu kali setor, mencegah salah ketik ekstrem


class SetoranSampah(ABC):
    """Kelas induk abstrak. Tidak bisa dibuat objeknya secara langsung."""

    JENIS = ""
    TARIF_PER_KG = 0
    POIN_PER_KG = 0

    def __init__(self, nama, berat, id_setoran=None):
        self.id = id_setoran
        self.nama = nama    # lewat setter, langsung tervalidasi
        self.berat = berat  # lewat setter, langsung tervalidasi

    # ----- Encapsulation: atribut protected + property -----
    @property
    def nama(self):
        return self._nama

    @nama.setter
    def nama(self, nilai):
        teks = " ".join(str(nilai or "").split())
        teks = "".join(huruf for huruf in teks if huruf.isprintable())
        if not teks:
            raise ValidasiSetoranError("Nama nasabah tidak boleh kosong!", "nama")
        if len(teks) > PANJANG_NAMA_MAKS:
            raise ValidasiSetoranError(
                f"Nama nasabah maksimal {PANJANG_NAMA_MAKS} karakter!", "nama")
        self._nama = teks

    @property
    def berat(self):
        return self._berat

    @berat.setter
    def berat(self, nilai):
        try:
            angka = float(str(nilai).strip().replace(",", "."))
        except ValueError:
            raise ValidasiSetoranError(
                "Berat harus berupa angka lebih dari 0!", "berat") from None
        if not math.isfinite(angka) or round(angka, 2) <= 0:
            raise ValidasiSetoranError(
                "Berat harus berupa angka lebih dari 0!", "berat")
        if angka > BERAT_MAKS:
            raise ValidasiSetoranError(
                f"Berat maksimal {BERAT_MAKS:,.0f} kg per setoran!".replace(",", "."),
                "berat")
        self._berat = round(angka, 2)

    # ----- Abstraction: wajib dibuat ulang (override) oleh subclass -----
    @abstractmethod
    def hitung_nilai(self):
        """Nilai rupiah dari setoran."""

    @abstractmethod
    def hitung_poin(self):
        """Poin yang didapat nasabah."""

    # ----- Dunder method -----
    def __str__(self):
        return (f"{self.nama} - {self.JENIS} {format_angka(self.berat)} kg "
                f"({format_rupiah(self.hitung_nilai())}, "
                f"{format_angka(self.hitung_poin())} poin)")

    def __repr__(self):
        return (f"{type(self).__name__}(nama={self.nama!r}, "
                f"berat={self.berat!r}, id_setoran={self.id!r})")


class SampahOrganik(SetoranSampah):
    """Daun dan sisa makanan: Rp2.000/kg dan 2 poin/kg."""

    JENIS = "Organik"
    TARIF_PER_KG = 2000
    POIN_PER_KG = 2

    def __init__(self, nama, berat, id_setoran=None):
        super().__init__(nama, berat, id_setoran)

    def hitung_nilai(self):
        return round(self.berat * self.TARIF_PER_KG)

    def hitung_poin(self):
        return round(self.berat * self.POIN_PER_KG, 2)


class SampahAnorganik(SetoranSampah):
    """Botol, kaleng, kardus: Rp5.000/kg dan 5 poin/kg."""

    JENIS = "Anorganik"
    TARIF_PER_KG = 5000
    POIN_PER_KG = 5

    def __init__(self, nama, berat, id_setoran=None):
        super().__init__(nama, berat, id_setoran)

    def hitung_nilai(self):
        return round(self.berat * self.TARIF_PER_KG)

    def hitung_poin(self):
        return round(self.berat * self.POIN_PER_KG, 2)


# Dictionary of classes: memetakan teks jenis ke class-nya
JENIS_SAMPAH = {kelas.JENIS: kelas for kelas in (SampahOrganik, SampahAnorganik)}


def buat_setoran(jenis, nama, berat, id_setoran=None):
    """Membuat objek subclass yang sesuai dengan jenis sampah."""
    kelas = JENIS_SAMPAH.get(jenis)
    if kelas is None:
        raise ValidasiSetoranError("Pilih jenis sampah: Organik atau Anorganik!", "jenis")
    return kelas(nama, berat, id_setoran)


def format_rupiah(nilai):
    return "Rp" + f"{round(nilai):,}".replace(",", ".")


def format_angka(nilai):
    """2.5 -> '2.5', 4 -> '4.0', 1.25 -> '1.25' (gaya tabel di desain)."""
    teks = f"{nilai:.2f}"
    return teks[:-1] if teks.endswith("0") else teks
