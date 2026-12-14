"""
[GRUP 2 — Problem 3] S-kutusunun DDT ve LAT tablolarını oluşturma.

Sorumluluklar:
  1. DDT: DDT[dx][dy] = #{ x in [0, N-1] : S(x) XOR S(x XOR dx) == dy }
  2. LAT: LAT[a][b] = #{ x in [0, N-1] : <a, x> == <b, S(x)> } - N/2
  3. Özet metrikler: max_ddt (diferansiyel tekdüzelik), max_lat, dogrusalsizlik.
"""

from src.contracts import AnalizSonuc, KriptanalizBase


class Kriptanaliz(KriptanalizBase):
    """Problem 3 implementasyonu: KriptanalizBase kontratını uygular."""

    def ddt_olustur(self, s_kutusu: list[int]) -> list[list[int]]:
        # TODO (Grup 2): N x N DDT matrisini hesapla.
        raise NotImplementedError("Grup 2 tarafından implemente edilecek.")

    def lat_olustur(self, s_kutusu: list[int]) -> list[list[int]]:
        # TODO (Grup 2): N x N LAT matrisini (sapma/bias formu) hesapla.
        raise NotImplementedError("Grup 2 tarafından implemente edilecek.")

    def analiz_et(self, s_kutusu: list[int]) -> AnalizSonuc:
        # TODO (Grup 2): ddt_olustur + lat_olustur + özet metrikleri döndür.
        raise NotImplementedError("Grup 2 tarafından implemente edilecek.")
