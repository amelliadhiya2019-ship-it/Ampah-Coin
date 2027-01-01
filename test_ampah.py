"""Unit test model dan database:  python -m unittest -v"""

import os
import tempfile
import unittest

from database import Database
from exceptions import ExportDataError, ValidasiSetoranError
from models import SampahAnorganik, SampahOrganik, SetoranSampah, buat_setoran


class TestModel(unittest.TestCase):
    def test_kelas_abstrak_tidak_bisa_dibuat(self):
        with self.assertRaises(TypeError):
            SetoranSampah("Budi", 1)

    def test_polymorphism(self):
        organik, anorganik = SampahOrganik("A", 4), SampahAnorganik("B", "2,5")
        self.assertEqual((organik.hitung_nilai(), organik.hitung_poin()), (8000, 8))
        self.assertEqual((anorganik.hitung_nilai(), anorganik.hitung_poin()),
                         (12500, 12.5))

    def test_validasi(self):
        for nama, berat in (("", 1), ("   ", 1), ("A", "abc"), ("A", ""),
                            ("A", 0), ("A", -2), ("A", "nan"), ("A", "inf"),
                            ("A", 0.001), ("A", 20000)):
            with self.subTest(nama=nama, berat=berat):
                with self.assertRaises(ValidasiSetoranError):
                    SampahOrganik(nama, berat)

    def test_setter_menjaga_nilai_lama(self):
        s = SampahOrganik("A", 2)
        with self.assertRaises(ValidasiSetoranError):
            s.berat = -1
        self.assertEqual(s.berat, 2)

    def test_dunder(self):
        s = SampahAnorganik("Budi", 2.5, 1)
        self.assertIn("Rp12.500", str(s))
        self.assertEqual(repr(s), "SampahAnorganik(nama='Budi', berat=2.5, id_setoran=1)")


class TestDatabase(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.db = Database(os.path.join(self.folder.name, "uji.db"))

    def tearDown(self):
        self.folder.cleanup()

    def test_crud_dan_ringkasan(self):
        a = self.db.tambah(buat_setoran("Organik", "A", 4))
        b = self.db.tambah(buat_setoran("Anorganik", "B", 2))
        self.assertEqual(self.db.total_setoran(), 2)
        self.assertEqual(self.db.total_poin(), 18)
        self.db.ubah(buat_setoran("Anorganik", "A2", 1, a.id))
        self.assertIsInstance(self.db.ambil_semua()[0], SampahAnorganik)
        self.db.hapus(b.id)
        self.assertEqual([s.nama for s in self.db.ambil_semua()], ["A2"])
        with self.assertRaises(ValidasiSetoranError):
            self.db.hapus(b.id)

    def test_export(self):
        from openpyxl import load_workbook
        path = os.path.join(self.folder.name, "hasil.xlsx")
        with self.assertRaises(ExportDataError):
            self.db.export_excel(path)
        self.db.tambah(buat_setoran("Organik", "=1+1", 3))
        self.assertEqual(self.db.export_excel(path), 1)
        sel = load_workbook(path).active["B2"]
        self.assertEqual((sel.value, sel.data_type), ("=1+1", "s"))
        with self.assertRaises(ExportDataError):
            self.db.export_excel(os.path.join(self.folder.name, "x", "y.xlsx"))


if __name__ == "__main__":
    unittest.main()
