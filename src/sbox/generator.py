"""
[GRUP 2 — Problem 2] Kullanıcının girdiği haritalama fonksiyonuna göre S-kutusu üretimi.

Sorumluluklar:
  1. Verilen `SonluCisimBase` örneği üzerinde kullanıcının haritalama ifadesini
     (ör. 'x^-1', 'x^3', 'x^3 + x + 1', '2*x^-1 + 1') her x ∈ GF(2^m) için hesaplamak.
  2. Oluşan S-kutusunun birebir (permütasyon) olup olmadığını kontrol edip
     `SBoxSonuc` döndürmek.
"""

from src.contracts import SBoxSonuc, SKutusuUreticiBase, SonluCisimBase


class SKutusuUretici(SKutusuUreticiBase):
    """Problem 2 implementasyonu: SKutusuUreticiBase kontratını uygular."""

    def olustur(self, cisim: SonluCisimBase, ifade: str) -> SBoxSonuc:
        # TODO (Grup 2): cisim.elemanlar() üzerinde ifade'yi değerlendir ve SBoxSonuc döndür.
        raise NotImplementedError("Grup 2 tarafından implemente edilecek.")
