"""
[GRUP 2] Problem 2 (S-Kutusu) ve Problem 3 (DDT & LAT) kabul testleri.

Grup 1 (`src.gf2m`) import edilmez; testler `SonluCisimBase` kontratını
uygulayan küçük bir sahte (mock) GF(2^m) cismiyle çalışır.

Çalıştırma:
    python -m unittest tests/test_sbox_analysis.py -v
"""

import unittest

from src.contracts import AnalizSonuc, GFElemanBilgi, SBoxSonuc, SonluCisimBase
from src.sbox import Kriptanaliz, SKutusuUretici


class _SahteGF(SonluCisimBase):
    """Testler için basit GF(2^m): indirgenemezlik kontrolü yapmaz."""

    def __init__(self, polinom: str | int, kontrol: bool = True) -> None:
        self.polinom = int(polinom)
        self.m = self.polinom.bit_length() - 1
        self.boyut = 1 << self.m
        self.uretec = 0b10
        self.ilkel_mi = True

    def elemanlar(self, sira: str = "polinom") -> list[int]:
        return list(range(self.boyut))

    def eleman_tablosu(self, sira: str = "polinom") -> list[GFElemanBilgi]:
        return []

    def topla(self, a: int, b: int) -> int:
        return a ^ b

    def carp(self, a: int, b: int) -> int:
        sonuc = 0
        while b:
            if b & 1:
                sonuc ^= a
            b >>= 1
            a <<= 1
            if a & self.boyut:
                a ^= self.polinom
        return sonuc

    def us(self, taban: int, us: int) -> int:
        if us < 0:
            taban, us = self.ters(taban), -us
        sonuc = 1
        for _ in range(us):
            sonuc = self.carp(sonuc, taban)
        return sonuc

    def ters(self, a: int) -> int:
        if a == 0:
            return 0
        return next(b for b in range(1, self.boyut) if self.carp(a, b) == 1)


GF16 = _SahteGF(0b10011)       # x^4 + x + 1
GF256 = _SahteGF(0x11B)        # AES polinomu x^8 + x^4 + x^3 + x + 1
TERS_SBOX_GF16 = [0, 1, 9, 14, 13, 11, 7, 6, 15, 2, 12, 5, 10, 4, 3, 8]


def _ddt_kaba(s: list[int]) -> list[list[int]]:
    n = len(s)
    return [[sum(1 for x in range(n) if s[x] ^ s[x ^ dx] == dy) for dy in range(n)] for dx in range(n)]


def _lat_kaba(s: list[int]) -> list[list[int]]:
    n = len(s)
    par = lambda v: bin(v).count("1") & 1
    return [
        [sum(1 for x in range(n) if par(a & x) == par(b & s[x])) - n // 2 for b in range(n)]
        for a in range(n)
    ]


class TestSBoxVeAnaliz(unittest.TestCase):
    """İskeletteki asıl kabul testleri (proje yöneticisi tarafından verilen)."""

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
        self.assertIsNotNone(SKutusuUretici())


class TestSKutusuUretici(unittest.TestCase):
    def setUp(self) -> None:
        self.uretici = SKutusuUretici()

    def test_ters_fonksiyonu_bilinen_tablo(self) -> None:
        sonuc = self.uretici.olustur(GF16, "x^-1")
        self.assertIsInstance(sonuc, SBoxSonuc)
        self.assertEqual(sonuc.tablo, TERS_SBOX_GF16)
        self.assertEqual(sonuc.m, 4)
        self.assertEqual(sonuc.ifade, "x^-1")
        self.assertTrue(sonuc.birebir)

    def test_esdeger_yazimlar(self) -> None:
        for ifade in ["x^-1", "x^(-1)", "x**-1", "ters(x)", "inv(x)", "X ^ -1", "x^14"]:
            with self.subTest(ifade=ifade):
                self.assertEqual(self.uretici.olustur(GF16, ifade).tablo, TERS_SBOX_GF16)

    def test_polinom_ifadesi(self) -> None:
        # x^3 + x + 1 her x için elle hesaplanan değerle eşleşmeli
        sonuc = self.uretici.olustur(GF16, "x^3 + x + 1")
        beklenen = [GF16.carp(GF16.carp(x, x), x) ^ x ^ 1 for x in range(16)]
        self.assertEqual(sonuc.tablo, beklenen)

    def test_katsayili_ifade_ve_yan_yana_carpim(self) -> None:
        beklenen = [GF16.carp(2, GF16.ters(x)) ^ 1 for x in range(16)]
        for ifade in ["2*x^-1 + 1", "2x^-1 + 1", "0x2 * ters(x) + 0b1", "ters(x)*2 - 1", "a*x^-1 + 1"]:
            with self.subTest(ifade=ifade):
                self.assertEqual(self.uretici.olustur(GF16, ifade).tablo, beklenen)

    def test_parantez_ve_ic_ice_fonksiyon(self) -> None:
        sonuc = self.uretici.olustur(GF16, "ters(x + 1)^2")
        beklenen = [GF16.carp(GF16.ters(x ^ 1), GF16.ters(x ^ 1)) for x in range(16)]
        self.assertEqual(sonuc.tablo, beklenen)

    def test_birebir_olmayan(self) -> None:
        sonuc = self.uretici.olustur(GF16, "x^3")  # gcd(3, 15) = 3 -> permütasyon değil
        self.assertFalse(sonuc.birebir)
        self.assertEqual(self.uretici.olustur(GF16, "x^2").birebir, True)  # Frobenius
        self.assertFalse(self.uretici.olustur(GF16, "5").birebir)

    def test_sifir_ussu_ve_sifirin_tersi(self) -> None:
        self.assertEqual(self.uretici.olustur(GF16, "x^0").tablo, [1] * 16)
        self.assertEqual(self.uretici.olustur(GF16, "x^-1").tablo[0], 0)

    def test_hatali_ifadeler_valueerror(self) -> None:
        hatalilar = ["", "   ", "x +", "x ^ y", "y", "x^1.5", "(x + 1", "x)", "16", "x $ 2",
                     "sin(x)", "x^", "0x", "0x + 1", "0b", "0b12", "2 3", "x^2^3"]
        for ifade in hatalilar:
            with self.subTest(ifade=ifade):
                with self.assertRaisesRegex(ValueError, r"^Geçersiz ifade: "):
                    self.uretici.olustur(GF16, ifade)

    def test_parantezli_us_zinciri(self) -> None:
        self.assertEqual(self.uretici.olustur(GF16, "(x^2)^3").tablo,
                         self.uretici.olustur(GF16, "x^6").tablo)


class TestKriptanaliz(unittest.TestCase):
    def setUp(self) -> None:
        self.analizci = Kriptanaliz()

    def test_kaba_kuvvet_ile_ayni(self) -> None:
        ornekler = [
            TERS_SBOX_GF16,
            list(range(16)),
            [0xC, 5, 6, 0xB, 9, 0, 0xA, 0xD, 3, 0xE, 0xF, 8, 4, 7, 1, 2],  # PRESENT S-kutusu
            [3, 3, 0, 1, 7, 7, 2, 2],  # birebir olmayan
        ]
        for s in ornekler:
            with self.subTest(s=s):
                self.assertEqual(self.analizci.ddt_olustur(s), _ddt_kaba(s))
                self.assertEqual(self.analizci.lat_olustur(s), _lat_kaba(s))

    def test_present_sbox_metrikleri(self) -> None:
        present = [0xC, 5, 6, 0xB, 9, 0, 0xA, 0xD, 3, 0xE, 0xF, 8, 4, 7, 1, 2]
        analiz = self.analizci.analiz_et(present)
        self.assertIsInstance(analiz, AnalizSonuc)
        self.assertEqual(analiz.max_ddt, 4)
        self.assertEqual(analiz.max_lat, 4)
        self.assertEqual(analiz.dogrusalsizlik, 4)

    def test_birim_sbox_dogrusal(self) -> None:
        analiz = self.analizci.analiz_et(list(range(8)))
        self.assertEqual(analiz.max_ddt, 8)
        self.assertEqual(analiz.max_lat, 4)
        self.assertEqual(analiz.dogrusalsizlik, 0)

    def test_ddt_satir_toplami_ve_lat_sutun0(self) -> None:
        ddt = self.analizci.ddt_olustur(TERS_SBOX_GF16)
        lat = self.analizci.lat_olustur(TERS_SBOX_GF16)
        for satir in ddt:
            self.assertEqual(sum(satir), 16)
        self.assertEqual([lat[a][0] for a in range(16)], [8] + [0] * 15)

    def test_gf256_ters_aes_ozellikleri(self) -> None:
        # GF(2^8) üzerinde ters alma (AES S-kutusunun çekirdeği):
        # diferansiyel tekdüzelik 4, max |LAT| 16, doğrusalsızlık 112
        sbox = SKutusuUretici().olustur(GF256, "x^-1")
        self.assertTrue(sbox.birebir)
        self.assertEqual(sbox.tablo[0x53], 0xCA)  # FIPS-197 örneği
        analiz = self.analizci.analiz_et(sbox.tablo)
        self.assertEqual(analiz.max_ddt, 4)
        self.assertEqual(analiz.max_lat, 16)
        self.assertEqual(analiz.dogrusalsizlik, 112)

    def test_gecersiz_sbox(self) -> None:
        for s in [[], [0, 1, 2], [0, 4, 1, 2], [0, -1]]:
            with self.subTest(s=s):
                with self.assertRaises(ValueError):
                    self.analizci.analiz_et(s)


if __name__ == "__main__":
    unittest.main()
