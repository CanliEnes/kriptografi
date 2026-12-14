"""
[GRUP 1 — Problem 1] Girilen indirgenemez polinom altında GF(2^m) eleman üretimi.

Sorumluluklar:
  1. Polinom girişini ("x^4 + x + 1", "10011", "0x13", int) bit maskesine çevirme.
  2. Polinomun GF(2)[x] üzerinde indirgenemez olduğunu doğrulama.
  3. GF(2^m) sonlu cisminin 2^m elemanını (hem polinom/bit hem α^k sırasıyla) üretme.
  4. Grup 2'nin S-kutusu üretimi için temel cisim aritmetiğini (topla, carp, us, ters) sağlama.
"""

from src.contracts import GFElemanBilgi, SonluCisimBase


def polinom_ayristir(polinom: str | int) -> int:
    """Polinom metnini ('x^4 + x + 1', '10011', '0x13') veya tamsayıyı bit maskesine çevirir."""
    raise NotImplementedError("Grup 1 tarafından implemente edilecek.")


def polinom_metne_cevir(deger: int) -> str:
    """Bit maskesini okunabilir polinom metnine çevirir (ör. 0b1011 -> 'x^3 + x + 1')."""
    raise NotImplementedError("Grup 1 tarafından implemente edilecek.")


def indirgenemez_mi(polinom: str | int) -> bool:
    """Polinomun GF(2)[x] üzerinde indirgenemez olup olmadığını kontrol eder."""
    raise NotImplementedError("Grup 1 tarafından implemente edilecek.")


class GF2m(SonluCisimBase):
    """Problem 1 implementasyonu: SonluCisimBase kontratını uygular."""

    def __init__(self, polinom: str | int, kontrol: bool = True) -> None:
        # TODO (Grup 1): polinom, m, boyut, uretec, ilkel_mi alanlarını hesapla
        # ve kontrol=True iken indirgenemez değilse ValueError fırlat.
        raise NotImplementedError("Grup 1 tarafından implemente edilecek.")

    def elemanlar(self, sira: str = "polinom") -> list[int]:
        raise NotImplementedError("Grup 1 tarafından implemente edilecek.")

    def eleman_tablosu(self, sira: str = "polinom") -> list[GFElemanBilgi]:
        raise NotImplementedError("Grup 1 tarafından implemente edilecek.")

    def topla(self, a: int, b: int) -> int:
        raise NotImplementedError("Grup 1 tarafından implemente edilecek.")

    def carp(self, a: int, b: int) -> int:
        raise NotImplementedError("Grup 1 tarafından implemente edilecek.")

    def us(self, taban: int, us: int) -> int:
        raise NotImplementedError("Grup 1 tarafından implemente edilecek.")

    def ters(self, a: int) -> int:
        raise NotImplementedError("Grup 1 tarafından implemente edilecek.")
