"""Custom exception aplikasi Ampah Coin."""


class ValidasiSetoranError(Exception):
    """Data setoran melanggar aturan bisnis (nama kosong, berat salah, dll)."""

    def __init__(self, pesan, field=None):
        super().__init__(pesan)
        self.field = field  # "nama", "berat", "jenis", atau None


class ExportDataError(Exception):
    """Export ke Excel gagal (tidak ada data, file terkunci, dll)."""
