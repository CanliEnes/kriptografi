"""
[YÖNETİCİ] Ortak kontratların ve 3 gruplu uçtan uca akışın doğrulama testi.

Bu testler, gruplar henüz implementasyonlarını bitirmemişken bile
`src/contracts.py` soyutlamalarının birbiriyle uyumlu çalıştığını doğrular.
"""

import unittest

from src.contracts import (
    AnalizSonuc,
    GFElemanBilgi,
    KriptanalizBase,
    SBoxSonuc,
    SKutusuUreticiBase,
    SonluCisimBase,
    UygulamaArayuzuBase,
)


class _SahteGF2(SonluCisimBase):
    """Test amaçlı en küçük GF(2^1) mock cismi."""

    def __init__(self, polinom: str | int, kontrol: bool = True) -> None:
        self.polinom = 0b11
        self.m = 1
        self.boyut = 2
        self.uretec = 1
        self.ilkel_mi = True

    def elemanlar(self, sira: str = "polinom") -> list[int]:
        return [0, 1]

    def eleman_tablosu(self, sira: str = "polinom") -> list[GFElemanBilgi]:
        return [
            GFElemanBilgi(0, "0", "0x0", "0", None, "-", 0),
            GFElemanBilgi(1, "1", "0x1", "1", 0, "α^0", 1),
        ]

    def topla(self, a: int, b: int) -> int:
        return (a ^ b) & 1

    def carp(self, a: int, b: int) -> int:
        return (a & b) & 1

    def us(self, taban: int, us: int) -> int:
        return 1 if us == 0 else (taban & 1)

    def ters(self, a: int) -> int:
        return a & 1


class _SahteSBox(SKutusuUreticiBase):
    def olustur(self, cisim: SonluCisimBase, ifade: str) -> SBoxSonuc:
        tablo = [cisim.topla(x, 1) for x in cisim.elemanlar()]
        return SBoxSonuc(tablo=tablo, m=cisim.m, ifade=ifade, birebir=True)


class _SahteAnaliz(KriptanalizBase):
    def ddt_olustur(self, s_kutusu: list[int]) -> list[list[int]]:
        return [[2, 0], [0, 2]]

    def lat_olustur(self, s_kutusu: list[int]) -> list[list[int]]:
        return [[1, 0], [0, -1]]

    def analiz_et(self, s_kutusu: list[int]) -> AnalizSonuc:
        return AnalizSonuc(
            ddt=self.ddt_olustur(s_kutusu),
            lat=self.lat_olustur(s_kutusu),
            max_ddt=2,
            max_lat=1,
            dogrusalsizlik=0,
        )


class _SahteUI(UygulamaArayuzuBase):
    def __init__(self, cisim_sinifi, sbox_uretici, analizci) -> None:
        super().__init__(cisim_sinifi, sbox_uretici, analizci)
        self.son_sonuc = None

    def calistir(self) -> None:
        cisim = self.cisim_sinifi("x + 1")
        sbox = self.sbox_uretici.olustur(cisim, "x + 1")
        analiz = self.analizci.analiz_et(sbox.tablo)
        self.son_sonuc = (cisim.eleman_tablosu(), sbox, analiz)


class TestKontratlar(unittest.TestCase):
    def test_uctan_uca_kontrat_akisi(self) -> None:
        ui = _SahteUI(
            cisim_sinifi=_SahteGF2,
            sbox_uretici=_SahteSBox(),
            analizci=_SahteAnaliz(),
        )
        ui.calistir()

        elemanlar, sbox, analiz = ui.son_sonuc
        self.assertEqual(len(elemanlar), 2)
        self.assertIsInstance(elemanlar[0], GFElemanBilgi)
        self.assertEqual(sbox.tablo, [1, 0])
        self.assertTrue(sbox.birebir)
        self.assertEqual(analiz.max_ddt, 2)
        self.assertEqual(analiz.dogrusalsizlik, 0)


if __name__ == "__main__":
    unittest.main()
