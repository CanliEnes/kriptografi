"""
[GRUP 3 — Problem 4] Tüm fonksiyonları tek arayüz üzerinde çalıştırma.

Sorumluluklar:
  1. Kullanıcıdan indirgenemez polinom ve haritalama fonksiyonu girdilerini almak.
  2. Bağımlılık enjeksiyonuyla gelen `self.cisim_sinifi`, `self.sbox_uretici` ve
     `self.analizci` nesnelerini çağırarak:
       - GF(2^m) eleman tablosunu (`GFElemanBilgi`)
       - S-kutusunu (`SBoxSonuc`)
       - DDT ve LAT tabloları ile özet metrikleri (`AnalizSonuc`)
     okunaklı sekmeler/paneller halinde göstermek.
  3. Hatalı polinom veya ifade girişlerinde kullanıcıya anlaşılır hata mesajı vermek.
"""

from src.contracts import UygulamaArayuzuBase


class UygulamaArayuzu(UygulamaArayuzuBase):
    """Problem 4 implementasyonu: UygulamaArayuzuBase kontratını uygular."""

    def calistir(self) -> None:
        # TODO (Grup 3): Tkinter (veya tercih edilen) arayüzü başlat.
        # Not: self.cisim_sinifi, self.sbox_uretici, self.analizci üzerinden çalış;
        #      src.gf2m veya src.sbox sınıflarını doğrudan import etme!
        raise NotImplementedError("Grup 3 tarafından implemente edilecek.")
