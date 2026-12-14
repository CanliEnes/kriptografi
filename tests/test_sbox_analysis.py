"""
[GRUP 2] Problem 2 (S-Kutusu) ve Problem 3 (DDT & LAT) kabul testleri iskeleti.

Grup 2 implementasyonu tamamlandığında `@unittest.skip` satırını kaldırıp
`python -m unittest tests/test_sbox_analysis.py` ile doğrulayın.
"""

import unittest

from src.sbox import Kriptanaliz, SKutusuUretici


@unittest.skip("Grup 2 implementasyonu tamamlandığında bu satırı kaldırın.")
class TestSBoxVeAnaliz(unittest.TestCase):
    def test_ddt_ve_lat_bilinen_sbox(self) -> None:
        # GF(2^4), P(x) = x^4 + x + 1 altında f(x) = x^-1 S-kutusu
        ornek_sbox = [0, 1, 9, 14, 13, 11, 7, 6, 15, 2, 12, 5, 10, 4, 3, 8]
        analiz = Kriptanaliz().analiz_et(ornek_sbox)

        self.assertEqual(len(analiz.ddt), 16)
        self.assertEqual(len(analiz.lat), 16)
        self.assertEqual(analiz.ddt[0][0], 16)
        self.assertEqual(analiz.lat[0][0], 8)
        self.assertEqual(analiz.max_ddt, 4)
        self.assertEqual(analiz.max_lat, 4)
        self.assertEqual(analiz.dogrusalsizlik, 4)

    def test_sbox_uretici_ornek(self) -> None:
        # Not: Grup 1 merge edilmeden önce mock SonluCisimBase ile de test edilebilir.
        self.assertIsNotNone(SKutusuUretici())


if __name__ == "__main__":
    unittest.main()
