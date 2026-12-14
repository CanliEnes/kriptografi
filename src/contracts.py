"""
Ortak Soyutlama (Abstraction) ve Veri Kontratları.

Bu dosya projenin mimari omurgasıdır. 3 grup birbirini beklemeden paralel
geliştirme yapabilsin diye ortak veri modelleri (`dataclass`) ve soyut arayüzler
(`ABC`) burada tanımlanır.

KURAL:
  Grup branch'lerinde bu dosyaya dokunulmaz. İmza değişikliği gerekiyorsa
  proje yöneticisi onayıyla `main` üzerinde ayrı bir PR ile güncellenir.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Type


# =============================================================================
# ORTAK VERİ MODELLERİ (DTO / Dataclasses)
# =============================================================================

@dataclass(frozen=True)
class GFElemanBilgi:
    """GF(2^m) sonlu cismindeki tek bir elemanın tüm gösterimleri."""
    ondalik: int                # Örn: 11
    ikili: str                  # Örn: "1011"
    hex: str                    # Örn: "0xB"
    polinom: str                # Örn: "x^3 + x + 1"
    kuvvet_indeksi: int | None  # α^k için k; 0 elemanı için None
    kuvvet: str                 # Örn: "α^7"; 0 elemanı için "-"
    ters: int                   # Çarpımsal tersi (0 için 0)


@dataclass(frozen=True)
class SBoxSonuc:
    """Kullanıcının haritalama fonksiyonundan üretilen S-kutusu sonucu."""
    tablo: list[int]            # S[x] çıktı listesi (uzunluk = 2^m)
    m: int                      # Bit uzunluğu
    ifade: str                  # Kullanıcının girdiği haritalama (ör. "x^-1")
    birebir: bool               # Permütasyon (bijective) mu?


@dataclass(frozen=True)
class AnalizSonuc:
    """S-kutusunun DDT ve LAT tabloları ile kriptografik güvenlik özeti."""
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
    Grup 1 (`src/gf2m/field.py` -> `GF2m`) tarafından uygulanır.

    Beklenen kurucu imza:
        GF2m(polinom: str | int, kontrol: bool = True)
    """

    polinom: int
    m: int
    boyut: int
    uretec: int
    ilkel_mi: bool

    @abstractmethod
    def __init__(self, polinom: str | int, kontrol: bool = True) -> None:
        """
        Girilen indirgenemez polinom altında GF(2^m) cismini başlatır.
        kontrol=True iken indirgenemez olmayan polinom için ValueError fırlatmalıdır.
        """

    @abstractmethod
    def elemanlar(self, sira: str = "polinom") -> list[int]:
        """
        GF(2^m) elemanlarını tamsayı (bit maskesi) listesi olarak döndürür.
          - sira="polinom" -> [0, 1, ..., 2^m - 1]
          - sira="kuvvet"  -> [0, α^0, α^1, ..., α^(2^m - 2)]
        """

    @abstractmethod
    def eleman_tablosu(self, sira: str = "polinom") -> list[GFElemanBilgi]:
        """Arayüz ve raporlama için tüm elemanların detaylı bilgisini döndürür."""

    @abstractmethod
    def topla(self, a: int, b: int) -> int:
        """GF(2^m) toplama/çıkarma işlemi (XOR)."""

    @abstractmethod
    def carp(self, a: int, b: int) -> int:
        """GF(2^m) çarpma işlemi: (a * b) mod P(x)."""

    @abstractmethod
    def us(self, taban: int, us: int) -> int:
        """GF(2^m) üs alma (negatif üsler çarpımsal ters üzerinden hesaplanır)."""

    @abstractmethod
    def ters(self, a: int) -> int:
        """GF(2^m) çarpımsal tersi (AES standardı: ters(0) == 0)."""


# =============================================================================
# GRUP 2 KONTRATI: S-KUTUSU VE LAT/DDT (Problem 2 & Problem 3)
# =============================================================================

class SKutusuUreticiBase(ABC):
    """
    Grup 2 (`src/sbox/generator.py` -> `SKutusuUretici`) tarafından uygulanır.
    Kullanıcının girdiği haritalama fonksiyonuna göre S-kutusu oluşturur.
    """

    @abstractmethod
    def olustur(self, cisim: SonluCisimBase, ifade: str) -> SBoxSonuc:
        """
        Verilen GF(2^m) cismi ve haritalama ifadesiyle S-kutusu oluşturur.
        Örnek ifadeler: 'x^-1', 'x^3', 'x^3 + x + 1', '2*x^-1 + 1'
        """


class KriptanalizBase(ABC):
    """
    Grup 2 (`src/sbox/analysis.py` -> `Kriptanaliz`) tarafından uygulanır.
    S-kutusunun DDT ve LAT tablolarını hesaplar.
    """

    @abstractmethod
    def ddt_olustur(self, s_kutusu: list[int]) -> list[list[int]]:
        """DDT[dx][dy] = #{ x in [0, N-1] : S(x) XOR S(x XOR dx) == dy }"""

    @abstractmethod
    def lat_olustur(self, s_kutusu: list[int]) -> list[list[int]]:
        """LAT[a][b] = #{ x in [0, N-1] : <a, x> == <b, S(x)> } - N/2"""

    @abstractmethod
    def analiz_et(self, s_kutusu: list[int]) -> AnalizSonuc:
        """DDT, LAT ve özet metrikleri (max_ddt, max_lat, dogrusalsizlik) döndürür."""


# =============================================================================
# GRUP 3 KONTRATI: ARAYÜZ VE ENTEGRASYON (Problem 4)
# =============================================================================

class UygulamaArayuzuBase(ABC):
    """
    Grup 3 (`src/ui/window.py` -> `UygulamaArayuzu`) tarafından uygulanır.

    Bağımlılık Enjeksiyonu (DI) sayesinde Grup 3, diğer gruplar bitmeden
    sahte (mock) sınıflarla arayüzünü geliştirip test edebilir.
    """

    def __init__(
        self,
        cisim_sinifi: Type[SonluCisimBase],
        sbox_uretici: SKutusuUreticiBase,
        analizci: KriptanalizBase,
    ) -> None:
        self.cisim_sinifi = cisim_sinifi
        self.sbox_uretici = sbox_uretici
        self.analizci = analizci

    @abstractmethod
    def calistir(self) -> None:
        """Kullanıcı arayüzünü başlatır."""
