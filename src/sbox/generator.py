"""
[GRUP 2 — Problem 2] Kullanıcının girdiği haritalama fonksiyonuna göre S-kutusu üretimi.

Sorumluluklar:
  1. Verilen `SonluCisimBase` örneği üzerinde kullanıcının haritalama ifadesini
     (ör. 'x^-1', 'x^3', 'x^3 + x + 1', '2*x^-1 + 1') her x ∈ GF(2^m) için hesaplamak.
  2. Oluşan S-kutusunun birebir (permütasyon) olup olmadığını kontrol edip
     `SBoxSonuc` döndürmek.

Desteklenen ifade dili (tüm işlemler GF(2^m) içinde yapılır):
  - Değişken      : x
  - Sabitler      : ondalık (11), onaltılık (0xB), ikili (0b1011); bit maskesi olarak
                    GF(2^m) elemanıdır, 2^m'den küçük olmalıdır.
                    a / α : cismin üreteci (cisim.uretec)
  - Toplama       : +  ve  -  (GF(2^m)'de ikisi de XOR'dur)
  - Çarpma        : *  veya yan yana yazım (2x, 3(x+1))
  - Üs            : ^  veya  ** ; tam sayı, negatif olabilir (x^-1, x^(-3)).
                    Negatif üs çarpımsal ters üzerinden hesaplanır (ters(0) == 0).
  - Fonksiyonlar  : ters(...) / inv(...)  -> çarpımsal ters
  - Parantez      : ( ... )
"""

from __future__ import annotations

import re
from typing import Callable

from src.contracts import SBoxSonuc, SKutusuUreticiBase, SonluCisimBase

# Bir x değeri alıp GF(2^m) elemanı döndüren derlenmiş ifade
_Ifade = Callable[[int], int]

_TOKEN_DESENI = re.compile(
    r"""
    \s*(?:
        (?P<sayi>0[xX][0-9a-fA-F]+|0[bB][01]+|\d+)
      | (?P<isim>[A-Za-zα_][A-Za-z0-9_]*)
      | (?P<op>\*\*|[+\-*^()])
    )
    """,
    re.VERBOSE,
)

_FONKSIYONLAR = {"ters", "inv"}


def _tokenlere_ayir(ifade: str) -> list[tuple[str, str]]:
    tokenler: list[tuple[str, str]] = []
    konum = 0
    metin = ifade.rstrip()
    while konum < len(metin):
        eslesme = _TOKEN_DESENI.match(metin, konum)
        if not eslesme or eslesme.end() == konum:
            raise ValueError(
                f"İfadede geçersiz karakter: {metin[konum:].strip()[:1]!r} (konum {konum + 1})"
            )
        tur = eslesme.lastgroup
        deger = eslesme.group(tur)
        if tur == "op" and deger == "**":
            deger = "^"
        tokenler.append((tur, deger))
        konum = eslesme.end()
    return tokenler


class _Ayristirici:
    """
    Özyinelemeli iniş ayrıştırıcısı. İfadeyi bir kez derleyip her x için
    tekrar ayrıştırmadan çağrılabilen bir fonksiyon üretir.

    Dilbilgisi:
        toplam   := terim (('+' | '-') terim)*
        terim    := isaretli (('*')? carpan)*        # yan yana yazım = çarpma
        isaretli := ('+' | '-')* carpan              # GF(2^m)'de -a == a
        carpan   := birincil ('^' tamsayi)*
        tamsayi  := ('+' | '-')? SAYI | '(' ('+' | '-')? SAYI ')'
        birincil := SAYI | 'x' | 'a' | 'α' | FONK '(' toplam ')' | '(' toplam ')'
    """

    def __init__(self, cisim: SonluCisimBase, ifade: str) -> None:
        self.cisim = cisim
        self.tokenler = _tokenlere_ayir(ifade)
        self.i = 0

    # --- yardımcılar -------------------------------------------------------
    def _bak(self) -> tuple[str, str] | None:
        return self.tokenler[self.i] if self.i < len(self.tokenler) else None

    def _al(self) -> tuple[str, str]:
        token = self._bak()
        if token is None:
            raise ValueError("İfade beklenmedik şekilde bitti.")
        self.i += 1
        return token

    def _bekle(self, op: str) -> None:
        token = self._al()
        if token != ("op", op):
            raise ValueError(f"{op!r} bekleniyordu, {token[1]!r} bulundu.")

    def _op_mu(self, *oplar: str) -> bool:
        token = self._bak()
        return token is not None and token[0] == "op" and token[1] in oplar

    # --- GF(2^m) işlemleri -------------------------------------------------
    def _us_al(self, taban: int, us: int) -> int:
        """Kare al ve çarp; negatif üs için önce çarpımsal ters alınır."""
        cisim = self.cisim
        if us < 0:
            taban, us = cisim.ters(taban), -us
        sonuc = 1
        while us:
            if us & 1:
                sonuc = cisim.carp(sonuc, taban)
            taban = cisim.carp(taban, taban)
            us >>= 1
        return sonuc

    def _sabit(self, metin: str) -> int:
        deger = int(metin, 0) if metin[:2].lower() in ("0x", "0b") else int(metin)
        if deger >= self.cisim.boyut:
            raise ValueError(
                f"Sabit {metin} GF(2^{self.cisim.m}) elemanı değil "
                f"(0 .. {self.cisim.boyut - 1} aralığında olmalı)."
            )
        return deger

    # --- dilbilgisi kuralları ------------------------------------------------
    def derle(self) -> _Ifade:
        if not self.tokenler:
            raise ValueError("Haritalama ifadesi boş olamaz.")
        fonk = self._toplam()
        if self._bak() is not None:
            raise ValueError(f"Beklenmeyen ifade parçası: {self._bak()[1]!r}")
        return fonk

    def _toplam(self) -> _Ifade:
        parcalar = [self._terim()]
        while self._op_mu("+", "-"):
            self._al()
            parcalar.append(self._terim())
        if len(parcalar) == 1:
            return parcalar[0]
        topla = self.cisim.topla

        def toplam(x: int) -> int:
            sonuc = 0
            for parca in parcalar:
                sonuc = topla(sonuc, parca(x))
            return sonuc

        return toplam

    def _terim(self) -> _Ifade:
        carpanlar = [self._isaretli()]
        while True:
            if self._op_mu("*"):
                self._al()
                carpanlar.append(self._carpan())
                continue
            token = self._bak()
            # Yan yana yazım: 2x, 3(x+1), x ters(x)
            if token is not None and (token[0] in ("sayi", "isim") or token == ("op", "(")):
                carpanlar.append(self._carpan())
                continue
            break
        if len(carpanlar) == 1:
            return carpanlar[0]
        carp = self.cisim.carp

        def carpim(x: int) -> int:
            sonuc = 1
            for c in carpanlar:
                sonuc = carp(sonuc, c(x))
            return sonuc

        return carpim

    def _isaretli(self) -> _Ifade:
        # Karakteristik 2'de -a == a olduğu için tekli işaretler etkisizdir.
        while self._op_mu("+", "-"):
            self._al()
        return self._carpan()

    def _carpan(self) -> _Ifade:
        taban = self._birincil()
        while self._op_mu("^"):
            self._al()
            us = self._tamsayi()
            onceki = taban

            def us_fonk(x: int, f: _Ifade = onceki, k: int = us) -> int:
                return self._us_al(f(x), k)

            taban = us_fonk
        return taban

    def _tamsayi(self) -> int:
        parantezli = self._op_mu("(")
        if parantezli:
            self._al()
        isaret = 1
        while self._op_mu("+", "-"):
            if self._al()[1] == "-":
                isaret = -isaret
        tur, deger = self._al()
        if tur != "sayi":
            raise ValueError(f"Üs bir tam sayı olmalı, {deger!r} bulundu.")
        if parantezli:
            self._bekle(")")
        return isaret * int(deger, 0) if deger[:2].lower() in ("0x", "0b") else isaret * int(deger)

    def _birincil(self) -> _Ifade:
        tur, deger = self._al()
        if tur == "sayi":
            sabit = self._sabit(deger)
            return lambda x: sabit
        if tur == "isim":
            ad = deger.lower()
            if ad == "x":
                return lambda x: x
            if ad in ("a", "α"):
                uretec = self.cisim.uretec
                return lambda x: uretec
            if ad in _FONKSIYONLAR:
                self._bekle("(")
                ic = self._toplam()
                self._bekle(")")
                ters = self.cisim.ters
                return lambda x: ters(ic(x))
            raise ValueError(
                f"Bilinmeyen isim: {deger!r}. Kullanılabilenler: x, a/α, ters(...), inv(...)."
            )
        if deger == "(":
            ic = self._toplam()
            self._bekle(")")
            return ic
        raise ValueError(f"Beklenmeyen sembol: {deger!r}")


def ifade_derle(cisim: SonluCisimBase, ifade: str) -> _Ifade:
    """Haritalama ifadesini verilen cisim için x -> S(x) fonksiyonuna derler."""
    if not isinstance(ifade, str):
        raise ValueError("Haritalama ifadesi metin olmalı.")
    return _Ayristirici(cisim, ifade).derle()


class SKutusuUretici(SKutusuUreticiBase):
    """Problem 2 implementasyonu: SKutusuUreticiBase kontratını uygular."""

    def olustur(self, cisim: SonluCisimBase, ifade: str) -> SBoxSonuc:
        fonk = ifade_derle(cisim, ifade)
        tablo = [0] * cisim.boyut
        for x in cisim.elemanlar("polinom"):
            tablo[x] = fonk(x)
        birebir = len(set(tablo)) == len(tablo)
        return SBoxSonuc(tablo=tablo, m=cisim.m, ifade=ifade.strip(), birebir=birebir)
