"""
Ortak Soyutlama (Abstraction) ve Veri Kontratları.

Tüm 3 grup (Grup 1: GF(2^m), Grup 2: S-Kutusu & LAT/DDT, Grup 3: Arayüz)
birbirinden bağımsız paralel geliştirebilsin diye ortak arayüzler ve veri
modelleri burada tanımlanır.

KURAL:
  Bu dosyadaki imzalar sabit sözleşmedir. Grup branch'lerinde izinsiz
  değiştirilmez; değişiklik gerekiyorsa ortak kararla ayrı bir PR açılır.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass


# =============================================================================
# ORTAK VERİ MODELLERİ (DTO / Dataclasses)
# =============================================================================

@dataclass(frozen=True)
class GFElemanBilgi:
    """GF(2^m) içindeki tek bir elemanın tüm gösterimleri."""
    ondalik: int                # Örn: 11
    ikili: str                  # Örn: "1011"
    hex: str                    # Örn: "0xB"
    polinom: str                # Örn: "x^3 + x + 1"
    kuvvet_indeksi: int | None  # α^k için k; 0 elemanı için None
    kuvvet: str                 # Örn: "α^7"; 0 elemanı için "-"
    ters: int                   # Çarpımsal tersi (0 için 0)


@dataclass(frozen=True)
class SBoxSonuc:
    """Kullanıcı haritalamasından üretilen S-kutusu ve temel özeti."""
    tablo: list[int]            # S[x] değerleri (uzunluk = 2^m)
    m: int                      # Bit uzunluğu
    ifade: str                  # Kullanıcının girdiği haritalama (ör. "x^-1")
    birebir: bool               # Permütasyon (bijective) mu?


@dataclass(frozen=True)
class AnalizSonuc:
    """S-kutusunun DDT ve LAT tabloları ile kriptografik özet metrikleri."""
    ddt: list[list[int]]        # N x N Fark Dağılım Tablosu
    lat: list[list[int]]        # N x N Doğrusal Yaklaşım Tablosu (sapma/bias formu)
    max_ddt: int                # Diferansiyel tekdüzelik (dx != 0 için max DDT)
    max_lat: int                # Maksimum doğrusal sapma ((a,b)!=(0,0) için max |LAT|)
    dogrusalsizlik: int         # N/2 - max_lat


# =============================================================================
# GRUP 1 KONTRATI: GF(2^m) SONLU CİSİM (Problem 1)
# =============================================================================

class SonluCisimBase(ABC):
    """
    Grup 1 (`gf2m.py` -> `GF2m`) tarafından uygulanır.
    Girilen indirgenemez polinom altında GF(2^m) elemanlarını ve cisim
    aritmetiğini sağlar.
    """

    polinom: int
    m: int
    boyut: int
    uretec: int
    ilkel_mi: bool

    @abstractmethod
    def elemanlar(self, sira: str = "polinom") -> list[int]:
        """
        GF(2^m) elemanlarını tamsayı (bit maskesi) listesi olarak döndürür.
        sira='polinom' -> [0, 1, ..., 2^m - 1]
        sira='kuvvet'  -> [0, α^0, α^1, ..., α^(2^m - 2)]
        """

    @abstractmethod
    def eleman_tablosu(self, sira: str = "polinom") -> list[GFElemanBilgi]:
        """Arayüz ve raporlama için tüm elemanların detaylı tablosunu döndürür."""

    @abstractmethod
    def topla(self, a: int, b: int) -> int:
        """GF(2^m) toplama (XOR)."""

    @abstractmethod
    def carp(self, a: int, b: int) -> int:
        """GF(2^m) çarpma: (a * b) mod P(x)."""

    @abstractmethod
    def us(self, taban: int, us: int) -> int:
        """GF(2^m) üs alma (negatif üsler çarpımsal ters üzerinden hesaplanır)."""

    @abstractmethod
    def ters(self, a: int) -> int:
        """GF(2^m) çarpımsal tersi (0'ın tersi 0 kabul edilir)."""


# =============================================================================
# GRUP 2 KONTRATI: S-KUTUSU VE LAT/DDT (Problem 2 & Problem 3)
# =============================================================================

class SKutusuUreticiBase(ABC):
    """
    Grup 2 (`sbox.py` -> `SKutusuUretici`) tarafından uygulanır.
    Kullanıcının girdiği haritalama fonksiyonuna göre S-kutusu üretir.
    """

    @abstractmethod
    def olustur(self, cisim: SonluCisimBase, ifade: str) -> SBoxSonuc:
        """Verilen GF(2^m) cismi ve haritalama ifadesiyle S-kutusu oluşturur."""


class KriptanalizBase(ABC):
    """
    Grup 2 (`analiz.py` -> `Kriptanaliz`) tarafından uygulanır.
    S-kutusunun DDT ve LAT tablolarını hesaplar.
    """

    @abstractmethod
    def ddt_olustur(self, s_kutusu: list[int]) -> list[list[int]]:
        """DDT[dx][dy] = #{ x : S(x) XOR S(x XOR dx) == dy }"""

    @abstractmethod
    def lat_olustur(self, s_kutusu: list[int]) -> list[list[int]]:
        """LAT[a][b] = #{ x : <a, x> == <b, S(x)> } - N/2"""

    @abstractmethod
    def analiz_et(self, s_kutusu: list[int]) -> AnalizSonuc:
        """DDT, LAT ve güvenlik metriklerini tek seferde hesaplayıp döndürür."""


# =============================================================================
# GRUP 3 KONTRATI: ARAYÜZ VE ENTEGRASYON (Problem 4)
# =============================================================================

class UygulamaArayuzuBase(ABC):
    """
    Grup 3 (`ui.py`) tarafından uygulanır.
    1., 2. ve 3. problemlerin çıktılarını tek bir kullanıcı arayüzünde sunar.
    """

    @abstractmethod
    def calistir(self) -> None:
        """Uygulama arayüzünü başlatır."""
