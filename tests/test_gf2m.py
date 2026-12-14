"""
[GRUP 1] Problem 1 (GF(2^m)) kabul testleri iskeleti.

Grup 1 implementasyonu tamamlandığında `@unittest.skip` satırını kaldırıp
`python -m unittest tests/test_gf2m.py` ile doğrulayın.
"""

import unittest

from src.contracts import GFElemanBilgi
from src.gf2m import GF2m, indirgenemez_mi, polinom_ayristir


@unittest.skip("Grup 1 implementasyonu tamamlandığında bu satırı kaldırın.")
class TestGF2m(unittest.TestCase):
    def test_polinom_ve_indirgenemezlik(self) -> None:
        self.assertEqual(polinom_ayristir("x^4 + x + 1"), 0b10011)
        self.assertEqual(polinom_ayristir("10011"), 0b10011)
        self.assertTrue(indirgenemez_mi("x^4 + x + 1"))
        self.assertFalse(indirgenemez_mi("x^4 + 1"))

    def test_gf2_4_elemanlar_ve_aritmetik(self) -> None:
        gf = GF2m("x^4 + x + 1")
        self.assertEqual(gf.m, 4)
        self.assertEqual(gf.boyut, 16)
        self.assertEqual(set(gf.elemanlar("polinom")), set(range(16)))
        self.assertEqual(set(gf.elemanlar("kuvvet")), set(range(16)))

        tablo = gf.eleman_tablosu()
        self.assertEqual(len(tablo), 16)
        self.assertIsInstance(tablo[0], GFElemanBilgi)

        self.assertEqual(gf.ters(0), 0)
        for a in range(1, 16):
            self.assertEqual(gf.carp(a, gf.ters(a)), 1)

    def test_aes_gf2_8_standart_degerler(self) -> None:
        aes = GF2m("x^8 + x^4 + x^3 + x + 1")
        self.assertEqual(aes.boyut, 256)
        self.assertEqual(aes.carp(0x57, 0x83), 0xC1)
        self.assertEqual(aes.ters(0x53), 0xCA)


if __name__ == "__main__":
    unittest.main()
