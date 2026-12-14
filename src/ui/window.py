"""[GRUP 3 — Problem 4] GF(2^m), S-Kutusu, DDT ve LAT için beyaz temalı Tkinter arayüzü."""

import tkinter as tk
from tkinter import ttk
from typing import Type

from src.contracts import (
    AnalizSonuc, GFElemanBilgi, KriptanalizBase, SBoxSonuc,
    SKutusuUreticiBase, SonluCisimBase, UygulamaArayuzuBase,
)

BASLIK = "Kriptografi Laboratuvarı — GF(2^m), S-Kutusu, DDT & LAT"
R = {
    "bg": "#FFFFFF", "kart": "#F8FAFC", "kenar": "#E2E8F0", "metin": "#0F172A",
    "ikincil": "#64748B", "mavi": "#2563EB", "mavi_h": "#1D4ED8", "beyaz": "#FFFFFF",
    "basari": "#16A34A", "basari_bg": "#F0FDF4", "hata": "#DC2626", "hata_bg": "#FEF2F2",
}
F_UI, F_KALIN, F_BAS = ("Segoe UI", 10), ("Segoe UI", 10, "bold"), ("Segoe UI", 13, "bold")
F_KUCUK, F_DEG, F_KOD = ("Segoe UI", 9), ("Segoe UI", 12, "bold"), ("Consolas", 10)
ORNEKLER = (
    ("GF(2^4) • x^-1", "x^4 + x + 1", "x^-1"),
    ("GF(2^4) • x^7", "x^4 + x + 1", "x^7"),
    ("GF(2^3) • x^-1", "x^3 + x + 1", "x^-1"),
    ("AES GF(2^8) • x^-1", "x^8 + x^4 + x^3 + x + 1", "x^-1"),
)
DDT_FORMUL = "DDT[Δx][Δy] = #{ x ∈ [0, N−1] | S(x) ⊕ S(x ⊕ Δx) = Δy }"
LAT_FORMUL = "LAT[a][b] = #{ x ∈ [0, N−1] | ⟨a, x⟩ = ⟨b, S(x)⟩ } − N/2"
GF_BASLIK = ["Ondalık", "İkili", "Hex", "Kuvvet", "Ters", "Polinom"]
SBOX_BASLIK = ["x", "x (İkili)", "x (Hex)", "S(x)", "S(x) (İkili)", "S(x) (Hex)"]
KART_BASLIK = ("Cisim & Boyut", "Birebir (Evet/Hayır)", "Max DDT (δ)", "Max |LAT| & Doğrusalsızlık")
MAKS_M = 10  # DDT/LAT n×n büyür: m = 10'da ~3 sn, m = 16'da arayüz donar
SEMA_SINIR = 32  # Bundan büyük S-kutularında tüm eşleme çizgileri okunmaz hale gelir
CIZGI = "#CBD5E1"


def _tablo_doldur(
    agac: ttk.Treeview, basliklar: list[str], satirlar: list[tuple], gen: int | None = None
) -> None:
    """Verilen Treeview bileşenini zebra satırlarla tek noktadan doldurur."""
    sutunlar = [f"c{i}" for i in range(len(basliklar))]
    agac.delete(*agac.get_children())
    agac.configure(columns=sutunlar)
    for i, (kod, baslik) in enumerate(zip(sutunlar, basliklar)):
        agac.heading(kod, text=baslik)
        w = (72 if i == 0 else gen) if gen else 110
        agac.column(kod, width=w, minwidth=36, anchor=tk.CENTER, stretch=(gen is None))
    for i, satir in enumerate(satirlar):
        agac.insert("", tk.END, tags=("cift" if i % 2 == 0 else "tek",), values=satir)


def _kutu(ust: tk.Misc, bg: str = R["bg"], kenar: str = R["kenar"], px: int = 10, py: int = 8):
    return tk.Frame(ust, bg=bg, highlightbackground=kenar, highlightthickness=1, padx=px, pady=py)


# =============================================================================
# SİMÜLASYON: her hesabın adım adım dökümü (pencereden bağımsız, test edilebilir)
# Bir adım = (tablo satırı, açıklama cümlesi, satır etiketi)
# =============================================================================

SIM_MODLAR = {
    "GF çarpma  (a · b)": "carp",
    "GF ters alma  (a⁻¹)": "ters",
    "DDT hücresi  DDT[Δx][Δy]": "ddt",
    "LAT hücresi  LAT[a][b]": "lat",
}
SIM_PARAM = {"carp": ("a =", "b ="), "ters": ("a =", ""), "ddt": ("Δx =", "Δy ="),
             "lat": ("a =", "b =")}
SIM_FORMUL = {
    "carp": "a · b mod P(x): b'nin her biti 1 ise o anki a sonuca XOR'lanır; a her adımda x ile "
            "çarpılır (sola kaydırılır), m. bit taşarsa P(x) ile XOR'lanarak indirgenir.",
    "ters": "Fermat: sıfırdan farklı her a için a^(2^m − 1) = 1, yani a⁻¹ = a^(2^m − 2). "
            "Bu üs kare-al-çarp yöntemiyle hesaplanır (0'ın tersi AES kuralıyla 0).",
    "ddt": DDT_FORMUL + "   →   her x için çıkış farkı hesaplanır, Δy'ye eşitse sayılır.",
    "lat": LAT_FORMUL + "   →   <u,v> = (u AND v)'deki 1'lerin paritesi.",
}
SIM_HIZ = {"Yavaş": 900, "Normal": 350, "Hızlı": 80, "Çok hızlı": 10}
Adim = tuple[tuple, str, str]


def _ik(deger: int, hane: int) -> str:
    return format(deger, f"0{hane}b")


def _parite(deger: int) -> int:
    return bin(deger).count("1") & 1


def _carp_adimlari(cisim: SonluCisimBase, a: int, b: int) -> tuple[list[str], list[Adim]]:
    """a · b çarpımını kaydır-ve-XOR adımlarıyla döker, sonucu cisim.carp ile doğrular."""
    m, p = cisim.m, cisim.polinom
    adimlar: list[Adim] = [(
        ("Başla", "-", _ik(a, m), "sonuç = 0", _ik(0, m)),
        f"a = {_ik(a, m)}, b = {_ik(b, m)}. Sonuç 0'dan başlar; b'nin bitleri sağdan (b0) okunur.",
        "",
    )]
    sonuc, ak = 0, a
    for i in range(m):
        if b >> i & 1:
            sonuc ^= ak
            adimlar.append(((f"b{i}", "1", _ik(ak, m), "sonuç ⊕= a", _ik(sonuc, m)),
                            f"b{i} = 1 → o anki a sonuca XOR'lanır: sonuç = {_ik(sonuc, m)}",
                            "ekle"))
        else:
            adimlar.append(((f"b{i}", "0", _ik(ak, m), "eklenmez", _ik(sonuc, m)),
                            f"b{i} = 0 → bu adımda sonuca bir şey eklenmez", ""))
        if i == m - 1:
            break
        ak <<= 1
        if ak >> m & 1:
            tasan, ak = ak, ak ^ p
            adimlar.append((("a · x", "", f"{_ik(tasan, m + 1)} → {_ik(ak, m)}",
                             f"taşma → ⊕ P(x) = {_ik(p, m + 1)}", _ik(sonuc, m)),
                            f"a sola kaydırıldı (x ile çarpıldı), {m}. bit taştı; P(x) ile "
                            f"XOR'lanınca a = {_ik(ak, m)}", "tasma"))
        else:
            adimlar.append((("a · x", "", _ik(ak, m), "sola kaydır", _ik(sonuc, m)),
                            f"a sola kaydırıldı (x ile çarpıldı), taşma yok: a = {_ik(ak, m)}", ""))
    dogru = cisim.carp(a, b)
    kontrol = "✓ cisim.carp() ile aynı" if sonuc == dogru else f"✗ cisim.carp() = {dogru}"
    adimlar.append((("Sonuç", "", "", kontrol, _ik(sonuc, m)),
                    f"{a} · {b} = {sonuc}  (0x{sonuc:X} = {_ik(sonuc, m)})   {kontrol}", "sonuc"))
    return ["Adım", "b'nin biti", "a (o anki)", "İşlem", "Sonuç"], adimlar


def _ters_adimlari(cisim: SonluCisimBase, a: int) -> tuple[list[str], list[Adim]]:
    """a⁻¹ = a^(2^m − 2) üssünü kare-al-çarp adımlarıyla döker."""
    m, e = cisim.m, cisim.boyut - 2
    adimlar: list[Adim] = [(
        ("Başla", f"e = {e} = {_ik(e, m)}", f"0x{a:X} (a^1)", "sonuç = 1", "0x1"),
        f"a⁻¹ = a^(2^{m} − 2) = a^{e}. Üssün bitleri sağdan okunur; bit 1 ise taban sonuca "
        "çarpılır, her adımda tabanın karesi alınır.", "",
    )]
    sonuc, taban, i, kalan = 1, a, 0, e
    while kalan:
        if kalan & 1:
            sonuc = cisim.carp(sonuc, taban)
            adimlar.append(((f"bit {i}", "1", f"0x{taban:X} (a^{2 ** i})", "sonuç ·= taban",
                             f"0x{sonuc:X}"),
                            f"Üssün {i}. biti 1 → sonuç = sonuç · a^{2 ** i} = 0x{sonuc:X}", "ekle"))
        else:
            adimlar.append(((f"bit {i}", "0", f"0x{taban:X} (a^{2 ** i})", "atla", f"0x{sonuc:X}"),
                            f"Üssün {i}. biti 0 → sonuç değişmez", ""))
        kalan >>= 1
        if kalan:
            taban = cisim.carp(taban, taban)
            adimlar.append((("kare", "", f"0x{taban:X} (a^{2 ** (i + 1)})", "taban = taban²",
                             f"0x{sonuc:X}"),
                            f"Tabanın karesi alındı: a^{2 ** (i + 1)} = 0x{taban:X}", ""))
        i += 1
    if a == 0:
        metin = "0'ın çarpımsal tersi yoktur; AES kuralı gereği ters(0) = 0 kabul edilir."
    else:
        carpim = cisim.carp(a, sonuc)
        ayni = "✓" if sonuc == cisim.ters(a) and carpim == 1 else "✗"
        metin = (f"a⁻¹ = 0x{sonuc:X}.  Kontrol: 0x{a:X} · 0x{sonuc:X} = {carpim}   "
                 f"{ayni} cisim.ters() ile aynı")
    adimlar.append((("Sonuç", "", "", "a · a⁻¹ = 1 ?", f"0x{sonuc:X}"), metin, "sonuc"))
    return ["Adım", "Üs biti", "Taban", "İşlem", "Sonuç"], adimlar


def _ddt_adimlari(s: list[int], dx: int, dy: int, beklenen: int) -> tuple[list[str], list[Adim]]:
    """DDT[dx][dy] hücresini x = 0 .. N−1 üzerinden tek tek sayar."""
    n, sayac = len(s), 0
    adimlar: list[Adim] = [(
        ("-",) * 7,
        f"Her x için S(x) ⊕ S(x ⊕ 0x{dx:X}) hesaplanır; sonuç Δy = 0x{dy:X} ise sayaç artar.", "",
    )]
    for x in range(n):
        x2 = x ^ dx
        fark = s[x] ^ s[x2]
        esit = fark == dy
        sayac += esit
        adimlar.append((
            (f"0x{x:X}", f"0x{x2:X}", f"0x{s[x]:X}", f"0x{s[x2]:X}", f"0x{fark:X}",
             "✓" if esit else "", sayac),
            f"x = 0x{x:X}:  S(0x{x:X}) ⊕ S(0x{x2:X}) = 0x{s[x]:X} ⊕ 0x{s[x2]:X} = 0x{fark:X}"
            + (f"  = Δy → sayaç {sayac}" if esit else "  ≠ Δy"),
            "eslesti" if esit else "",
        ))
    kontrol = "✓ tablodaki değerle aynı" if sayac == beklenen else f"✗ tabloda {beklenen}"
    adimlar.append((("", "", "", "", "", "Toplam", sayac),
                    f"DDT[0x{dx:X}][0x{dy:X}] = {sayac}   →   olasılık {sayac}/{n}   {kontrol}",
                    "sonuc"))
    return ["x", "x ⊕ Δx", "S(x)", "S(x ⊕ Δx)", "Fark", "= Δy ?", "Sayaç"], adimlar


def _lat_adimlari(s: list[int], m: int, a: int, b: int, beklenen: int
                  ) -> tuple[list[str], list[Adim]]:
    """LAT[a][b] hücresini parite eşleşmelerini sayarak döker."""
    n, sayac = len(s), 0
    adimlar: list[Adim] = [(
        ("-",) * 8,
        f"Her x için <a,x> ve <b,S(x)> pariteleri karşılaştırılır (a = {_ik(a, m)}, "
        f"b = {_ik(b, m)}); eşitlerin sayısından N/2 = {n // 2} çıkarılır.", "",
    )]
    for x in range(n):
        pa, pb = _parite(a & x), _parite(b & s[x])
        esit = pa == pb
        sayac += esit
        adimlar.append((
            (f"0x{x:X}", _ik(x, m), pa, f"0x{s[x]:X}", _ik(s[x], m), pb, "✓" if esit else "",
             sayac),
            f"x = {_ik(x, m)}: a AND x = {_ik(a & x, m)} → parite {pa};   "
            f"b AND S(x) = {_ik(b & s[x], m)} → parite {pb}"
            + (f"   eşit → sayaç {sayac}" if esit else "   farklı"),
            "eslesti" if esit else "",
        ))
    sonuc = sayac - n // 2
    kontrol = "✓ tablodaki değerle aynı" if sonuc == beklenen else f"✗ tabloda {beklenen}"
    adimlar.append((("", "", "", "", "", "", "Toplam", sayac),
                    f"LAT[0x{a:X}][0x{b:X}] = {sayac} − {n // 2} = {sonuc}   {kontrol}", "sonuc"))
    return ["x", "x (ikili)", "<a,x>", "S(x)", "S(x) (ikili)", "<b,S(x)>", "Eşit?",
            "Sayaç"], adimlar


def _karistir(r1: str, r2: str, t: float) -> str:
    """İki hex rengi t oranında karıştırır (ısı haritası için)."""
    a = [int(r1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(r2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02X}" for x, y in zip(a, b))


def _isi_rengi(deger: int, enbuyuk: int, isaretli: bool) -> tuple[str, bool]:
    """Hücre rengi ve yazının beyaz olup olmayacağı (pozitif mavi, negatif kırmızı)."""
    t = min(1.0, abs(deger) / enbuyuk) if enbuyuk else 0.0
    hedef = R["hata"] if isaretli and deger < 0 else R["mavi_h"]
    return _karistir(R["bg"], hedef, t * 0.9), t > 0.55


class UygulamaArayuzu(UygulamaArayuzuBase):
    """Problem 4 implementasyonu: UygulamaArayuzuBase kontratını uygular."""

    def __init__(
        self,
        cisim_sinifi: Type[SonluCisimBase],
        sbox_uretici: SKutusuUreticiBase,
        analizci: KriptanalizBase,
    ) -> None:
        super().__init__(cisim_sinifi, sbox_uretici, analizci)
        self._son_cisim: SonluCisimBase | None = None

    def _hesapla(
        self, polinom: str, ifade: str, sira: str = "polinom"
    ) -> tuple[SonluCisimBase, list[GFElemanBilgi], SBoxSonuc, AnalizSonuc]:
        """Pencere açmadan tüm hesaplama zincirini çalıştırır."""
        # Boş/hatalı girdi kontrolü Grup 1 ve 2'de; burada yalnızca tablo boyutu sınırlanır.
        cisim = self.cisim_sinifi(polinom)
        if cisim.m > MAKS_M:
            raise ValueError(f"Tablolar en fazla GF(2^{MAKS_M}) için gösterilir: '{polinom.strip()}'")
        return (
            cisim,
            cisim.eleman_tablosu(sira=sira),
            (sb := self.sbox_uretici.olustur(cisim, ifade)),
            self.analizci.analiz_et(sb.tablo),
        )

    def _stilleri_kur(self, kok: tk.Tk) -> None:
        s = ttk.Style(kok)
        if "clam" in s.theme_names():
            s.theme_use("clam")
        bg, kart, kenar, metin = R["bg"], R["kart"], R["kenar"], R["metin"]
        s.configure(".", background=bg, foreground=metin, font=F_UI)
        s.configure("Birincil.TButton", background=R["mavi"], foreground=R["beyaz"],
                    borderwidth=0, padding=(16, 7), font=F_KALIN)
        s.configure("Ornek.TButton", background=bg, foreground=metin, bordercolor=kenar,
                    padding=(10, 4), font=F_KUCUK)
        s.configure("TNotebook", background=bg, borderwidth=0)
        s.configure("TNotebook.Tab", background=kart, foreground=R["ikincil"], padding=(14, 7),
                    bordercolor=kenar, font=F_UI)
        s.configure("Treeview", background=bg, fieldbackground=bg, foreground=metin,
                    bordercolor=kenar, rowheight=26, font=F_KOD)
        s.configure("Treeview.Heading", background=kart, foreground=metin, padding=(6, 5),
                    bordercolor=kenar, relief=tk.FLAT, font=F_KALIN)
        s.configure("TRadiobutton", background=bg, foreground=metin, font=F_UI)
        s.configure("TEntry", fieldbackground=bg, foreground=metin, bordercolor=kenar,
                    padding=(6, 5), font=F_KOD)
        s.map("Birincil.TButton", background=[("active", R["mavi_h"]), ("pressed", R["mavi_h"])])
        s.map("Ornek.TButton", background=[("active", kenar)])
        s.map("TNotebook.Tab", background=[("selected", bg)], foreground=[("selected", metin)])

    def _agac_olustur(self, ebeveyn: tk.Frame) -> ttk.Treeview:
        kutu = _kutu(ebeveyn, px=0, py=0)
        kutu.pack(fill=tk.BOTH, expand=True)
        kutu.rowconfigure(0, weight=1)
        kutu.columnconfigure(0, weight=1)
        agac = ttk.Treeview(kutu, show="headings")
        agac.tag_configure("cift", background=R["bg"], foreground=R["metin"])
        agac.tag_configure("tek", background=R["kart"], foreground=R["metin"])
        dy = ttk.Scrollbar(kutu, orient=tk.VERTICAL, command=agac.yview)
        dx = ttk.Scrollbar(kutu, orient=tk.HORIZONTAL, command=agac.xview)
        agac.configure(yscrollcommand=dy.set, xscrollcommand=dx.set)
        agac.grid(row=0, column=0, sticky=tk.NSEW)
        dy.grid(row=0, column=1, sticky=tk.NS)
        dx.grid(row=1, column=0, sticky=tk.EW)
        return agac

    def _matris_sekmesi(self, defter: ttk.Notebook, ad: str, formul: str) -> ttk.Treeview:
        tur = "ddt" if "DDT" in ad else "lat"
        s = tk.Frame(defter, bg=R["bg"], padx=8, pady=8)
        defter.add(s, text=ad)
        tk.Label(s, text=formul, bg=R["bg"], fg=R["ikincil"], font=F_UI).pack(anchor=tk.W)
        bar = tk.Frame(s, bg=R["bg"])
        bar.pack(fill=tk.X, pady=(4, 8))
        gorunum = tk.StringVar(s, value="isi")
        govde = tk.Frame(s, bg=R["bg"])
        for metin, val in (("Isı haritası", "isi"), ("Tablo", "tablo")):
            ttk.Radiobutton(bar, text=metin, variable=gorunum, value=val,
                            command=lambda: self._gorunum_degisti(tur)).pack(side=tk.LEFT,
                                                                             padx=(0, 12))
        bilgi = tk.StringVar(s, value="Bir hücreye tıklayın: o hücrenin nasıl hesaplandığı "
                                      "6. Simülasyon sekmesinde adım adım açılır.")
        tk.Label(bar, textvariable=bilgi, bg=R["bg"], fg=R["mavi"], font=F_KUCUK).pack(side=tk.LEFT)
        govde.pack(fill=tk.BOTH, expand=True)
        isi_kutu = _kutu(govde, px=0, py=0)
        tuval = tk.Canvas(isi_kutu, bg=R["bg"], highlightthickness=0)
        dy = ttk.Scrollbar(isi_kutu, orient=tk.VERTICAL, command=tuval.yview)
        dx = ttk.Scrollbar(isi_kutu, orient=tk.HORIZONTAL, command=tuval.xview)
        tuval.configure(yscrollcommand=dy.set, xscrollcommand=dx.set)
        dy.pack(side=tk.RIGHT, fill=tk.Y)
        dx.pack(side=tk.BOTTOM, fill=tk.X)
        tuval.pack(fill=tk.BOTH, expand=True)
        tuval.bind("<Button-1>", lambda e: self._isi_tikla(tur, e, False))
        tuval.bind("<Motion>", lambda e: self._isi_tikla(tur, e, True))
        tablo_kutu = tk.Frame(govde, bg=R["bg"])
        agac = self._agac_olustur(tablo_kutu)
        agac.bind("<ButtonRelease-1>", lambda e: self._tablo_tikla(tur, agac, e))
        if not hasattr(self, "_matris_ui"):
            self._matris_ui: dict[str, dict] = {}
        self._matris_ui[tur] = {"gorunum": gorunum, "isi": isi_kutu, "tablo": tablo_kutu,
                                "tuval": tuval, "bilgi": bilgi, "hucre": 0, "ust": 0}
        isi_kutu.pack(fill=tk.BOTH, expand=True)
        return agac

    def _gorunum_degisti(self, tur: str) -> None:
        u = self._matris_ui[tur]
        acik, kapali = ("isi", "tablo") if u["gorunum"].get() == "isi" else ("tablo", "isi")
        u[kapali].pack_forget()
        u[acik].pack(fill=tk.BOTH, expand=True)

    def _isi_ciz(self, tur: str) -> None:
        """DDT veya LAT matrisini renkli hücrelerle çizer (değer büyüdükçe koyulaşır)."""
        u = self._matris_ui[tur]
        t = u["tuval"]
        t.delete("all")
        analiz = getattr(self, "_son_analiz", None)
        if analiz is None:
            return
        matris = analiz.ddt if tur == "ddt" else analiz.lat
        n = len(matris)
        enbuyuk = analiz.max_ddt if tur == "ddt" else analiz.max_lat
        hucre = max(3, min(36, 640 // n))
        ust = 34 if n <= 64 else 6
        u["hucre"], u["ust"] = hucre, ust
        yaz = n <= 32
        for i in range(n):
            if yaz:
                t.create_text(ust - 6, ust + i * hucre + hucre / 2, text=f"{i:X}", anchor=tk.E,
                              font=F_KUCUK, fill=R["ikincil"])
                t.create_text(ust + i * hucre + hucre / 2, ust - 10, text=f"{i:X}",
                              font=F_KUCUK, fill=R["ikincil"])
            for j in range(n):
                v = matris[i][j]
                renk, beyaz = _isi_rengi(v, enbuyuk, tur == "lat")
                x0, y0 = ust + j * hucre, ust + i * hucre
                t.create_rectangle(x0, y0, x0 + hucre, y0 + hucre, fill=renk,
                                   outline=R["kenar"] if yaz else "")
                if yaz and v:
                    t.create_text(x0 + hucre / 2, y0 + hucre / 2, text=str(v), font=F_KUCUK,
                                  fill=R["beyaz"] if beyaz else R["metin"])
        if yaz:
            t.create_text(6, 10, anchor=tk.W, font=F_KUCUK, fill=R["ikincil"],
                          text="satır: Δx" if tur == "ddt" else "satır: a, sütun: b")
        t.configure(scrollregion=(0, 0, ust + n * hucre + 10, ust + n * hucre + 10))

    def _isi_tikla(self, tur: str, olay: tk.Event, sadece_goster: bool) -> None:
        u = self._matris_ui[tur]
        analiz = getattr(self, "_son_analiz", None)
        if analiz is None or not u["hucre"]:
            return
        t = u["tuval"]
        j = int((t.canvasx(olay.x) - u["ust"]) // u["hucre"])
        i = int((t.canvasy(olay.y) - u["ust"]) // u["hucre"])
        matris = analiz.ddt if tur == "ddt" else analiz.lat
        if not (0 <= i < len(matris) and 0 <= j < len(matris)):
            return
        ad = "DDT" if tur == "ddt" else "LAT"
        u["bilgi"].set(f"{ad}[0x{i:X}][0x{j:X}] = {matris[i][j]}   (tıkla → adım adım simülasyon)")
        if not sadece_goster:
            self._sim_ac(tur, i, j)

    def _tablo_tikla(self, tur: str, agac: ttk.Treeview, olay: tk.Event) -> None:
        if agac.identify_region(olay.x, olay.y) != "cell":
            return
        satir, sutun = agac.identify_row(olay.y), int(agac.identify_column(olay.x)[1:]) - 2
        if satir and sutun >= 0:
            self._sim_ac(tur, agac.index(satir), sutun)

    # --- 6. Simülasyon sekmesi ------------------------------------------------
    def _sim_sekmesi(self, kok: tk.Tk, defter: ttk.Notebook) -> None:
        """Seçilen hesabı (çarpma, ters, DDT/LAT hücresi) adım adım oynatan sekmeyi kurar."""
        self._sim_adimlar: list[Adim] = []
        self._sim_k, self._sim_oynuyor, self._sim_n = 0, False, 0
        self._sim_mod_var = tk.StringVar(kok, value=next(iter(SIM_MODLAR)))
        self._sim_p1, self._sim_p2 = tk.StringVar(kok), tk.StringVar(kok)
        self._sim_hiz = tk.StringVar(kok, value="Normal")
        self._sim_aciklama, self._sim_ilerleme = tk.StringVar(kok), tk.StringVar(kok)
        self._sim_formul = tk.StringVar(kok)
        s = tk.Frame(defter, bg=R["bg"], padx=8, pady=8)
        defter.add(s, text="6. Simülasyon")

        ust = _kutu(s, bg=R["kart"], px=10, py=8)
        ust.pack(fill=tk.X, pady=(0, 6))
        tk.Label(ust, text="Simülasyon:", bg=R["kart"], font=F_KALIN).pack(side=tk.LEFT)
        mod = ttk.Combobox(ust, textvariable=self._sim_mod_var, values=list(SIM_MODLAR),
                           state="readonly", width=26, font=F_UI)
        mod.pack(side=tk.LEFT, padx=(6, 12))
        mod.bind("<<ComboboxSelected>>", lambda _e: self._sim_varsayilan())
        self._sim_etiket = []
        for var in (self._sim_p1, self._sim_p2):
            et = tk.Label(ust, bg=R["kart"], font=F_KALIN)
            et.pack(side=tk.LEFT)
            e = ttk.Entry(ust, textvariable=var, width=8, font=F_KOD)
            e.pack(side=tk.LEFT, padx=(4, 10))
            e.bind("<Return>", lambda _e: self._sim_baslat())
            self._sim_etiket.append((et, e))
        ttk.Button(ust, text="Başlat", style="Birincil.TButton", command=self._sim_baslat).pack(
            side=tk.LEFT, padx=(0, 10))
        tk.Label(ust, text="Hız:", bg=R["kart"], fg=R["ikincil"], font=F_KUCUK).pack(side=tk.LEFT)
        ttk.Combobox(ust, textvariable=self._sim_hiz, values=list(SIM_HIZ), state="readonly",
                     width=9, font=F_KUCUK).pack(side=tk.LEFT, padx=(4, 0))

        kontrol = tk.Frame(s, bg=R["bg"])
        kontrol.pack(fill=tk.X, pady=(0, 6))
        for metin, komut in (("⏮ Baştan", self._sim_bastan), ("◀ Geri", self._sim_geri),
                             ("İleri ▶", self._sim_ileri)):
            ttk.Button(kontrol, text=metin, style="Ornek.TButton", command=komut).pack(
                side=tk.LEFT, padx=(0, 6))
        self._sim_oynat_btn = ttk.Button(kontrol, text="▶ Oynat", style="Ornek.TButton",
                                         command=self._sim_oynat)
        self._sim_oynat_btn.pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(kontrol, text="Sona ⏭", style="Ornek.TButton", command=self._sim_sona).pack(
            side=tk.LEFT, padx=(0, 12))
        tk.Label(kontrol, textvariable=self._sim_ilerleme, bg=R["bg"], fg=R["ikincil"],
                 font=F_KUCUK).pack(side=tk.LEFT)

        tk.Label(s, textvariable=self._sim_formul, bg=R["bg"], fg=R["ikincil"], font=F_KUCUK,
                 anchor=tk.W, justify=tk.LEFT, wraplength=1040).pack(fill=tk.X)
        self._sim_aciklama_lbl = tk.Label(
            s, textvariable=self._sim_aciklama, bg=R["basari_bg"], fg=R["metin"], font=F_DEG,
            anchor=tk.W, justify=tk.LEFT, wraplength=1040, padx=10, pady=8,
            highlightbackground=R["basari"], highlightthickness=1)
        self._sim_aciklama_lbl.pack(fill=tk.X, pady=(6, 8))
        self._sim_tuval = tk.Canvas(s, bg=R["bg"], height=190, highlightthickness=1,
                                    highlightbackground=R["kenar"])
        self._sim_tuval.pack(fill=tk.X, pady=(0, 8))
        self._sim_tuval.bind("<Configure>", lambda _e: self._sim_grafik())
        self._sim_agac = self._agac_olustur(s)
        for etiket, bg, fg in (("ekle", R["basari_bg"], R["metin"]),
                               ("eslesti", R["basari_bg"], R["metin"]),
                               ("tasma", R["hata_bg"], R["metin"]),
                               ("sonuc", "#EFF6FF", R["mavi_h"]),
                               ("simdiki", R["mavi"], R["beyaz"])):
            self._sim_agac.tag_configure(etiket, background=bg, foreground=fg)
        self._sim_varsayilan()

    def _sim_ac(self, mod: str, p1: int, p2: int) -> None:
        """Başka sekmeden (DDT/LAT hücresi) simülasyonu doğrudan açar."""
        self._sim_mod_var.set(next(k for k, v in SIM_MODLAR.items() if v == mod))
        self._sim_param_goster()
        self._sim_p1.set(f"0x{p1:X}")
        self._sim_p2.set(f"0x{p2:X}")
        self._defter.select(len(self._defter.tabs()) - 1)
        self._sim_baslat()

    def _sim_param_goster(self) -> None:
        mod = SIM_MODLAR[self._sim_mod_var.get()]
        for (et, e), metin in zip(self._sim_etiket, SIM_PARAM[mod]):
            et.configure(text=metin)
            e.configure(state="normal" if metin else "disabled")
        self._sim_formul.set(SIM_FORMUL[mod])

    def _sim_varsayilan(self) -> None:
        """Seçilen mod için anlamlı başlangıç değerleri koyar ve simülasyonu hazırlar."""
        self._sim_param_goster()
        cisim, analiz = self._son_cisim, getattr(self, "_son_analiz", None)
        if cisim is None or analiz is None:
            self._sim_temizle("Önce üstten geçerli bir polinom ve fonksiyon hesaplayın.")
            return
        mod, n = SIM_MODLAR[self._sim_mod_var.get()], cisim.boyut
        if mod == "carp":
            p1, p2 = (0x57, 0x83) if n == 256 else (n * 7 // 16, n * 11 // 16)
        elif mod == "ters":
            p1, p2 = (0x53 if n == 256 else 2), 0
        else:
            matris = analiz.ddt if mod == "ddt" else analiz.lat
            hedef = analiz.max_ddt if mod == "ddt" else analiz.max_lat
            p1, p2 = next(((i, j) for i in range(n) for j in range(n)
                           if (i or j) and abs(matris[i][j]) == hedef), (1, 1))
        self._sim_p1.set(f"0x{p1:X}")
        self._sim_p2.set(f"0x{p2:X}")
        self._sim_baslat()

    def _sim_temizle(self, mesaj: str) -> None:
        self._sim_durdur()
        self._sim_adimlar, self._sim_k = [], 0
        self._sim_agac.delete(*self._sim_agac.get_children())
        self._sim_aciklama.set(mesaj)
        self._sim_ilerleme.set("")

    def _sim_baslat(self) -> None:
        cisim, analiz, sbox = self._son_cisim, getattr(self, "_son_analiz", None), self._son_sbox
        if cisim is None or analiz is None or sbox is None:
            self._sim_temizle("Önce üstten geçerli bir polinom ve fonksiyon hesaplayın.")
            return
        mod, n = SIM_MODLAR[self._sim_mod_var.get()], cisim.boyut
        try:
            p1 = int(self._sim_p1.get().strip(), 0)
            p2 = int(self._sim_p2.get().strip() or "0", 0) if mod != "ters" else 0
            if not (0 <= p1 < n and 0 <= p2 < n):
                raise ValueError
        except ValueError:
            self._sim_temizle(f"Değerler 0 .. {n - 1} (0x{n - 1:X}) aralığında bir sayı olmalı "
                              "(ör. 5, 0xB, 0b101).")
            return
        if mod == "carp":
            basliklar, adimlar = _carp_adimlari(cisim, p1, p2)
        elif mod == "ters":
            basliklar, adimlar = _ters_adimlari(cisim, p1)
        elif mod == "ddt":
            basliklar, adimlar = _ddt_adimlari(sbox.tablo, p1, p2, analiz.ddt[p1][p2])
        else:
            basliklar, adimlar = _lat_adimlari(sbox.tablo, cisim.m, p1, p2, analiz.lat[p1][p2])
        self._sim_durdur()
        _tablo_doldur(self._sim_agac, basliklar, [])
        self._sim_adimlar, self._sim_k = adimlar, 0
        self._sim_ileri()

    def _sim_etiket_ver(self, k: int, simdiki: bool) -> None:
        ogeler = self._sim_agac.get_children()
        if 0 <= k < len(ogeler):
            etiket = self._sim_adimlar[k][2]
            self._sim_agac.item(ogeler[k], tags=("simdiki",) if simdiki else
                                ((etiket,) if etiket else ("cift" if k % 2 == 0 else "tek",)))

    def _sim_yazi(self) -> None:
        k, toplam = self._sim_k, len(self._sim_adimlar)
        self._sim_ilerleme.set(f"Adım {k} / {toplam}")
        if k:
            self._sim_aciklama.set(self._sim_adimlar[k - 1][1])
        bitti = k == toplam
        self._sim_aciklama_lbl.configure(
            bg=R["basari_bg"] if bitti else "#EFF6FF",
            highlightbackground=R["basari"] if bitti else R["mavi"])
        self._sim_grafik()

    def _bitler_ciz(self, x: int, y: int, deger: int, m: int, baslik: str,
                    vurgu: int | None = None, kare: int = 30) -> None:
        """Bir değeri soldan sağa m bitlik kareler olarak çizer (1 = mavi)."""
        t = self._sim_tuval
        t.create_text(x - 12, y + kare / 2, text=baslik, anchor=tk.E, font=F_KALIN,
                      fill=R["metin"])
        for i in range(m):
            bit = m - 1 - i
            bir = deger >> bit & 1
            x0 = x + i * (kare + 4)
            t.create_rectangle(x0, y, x0 + kare, y + kare, fill=R["mavi"] if bir else R["bg"],
                               outline=R["hata"] if bit == vurgu else R["mavi"],
                               width=3 if bit == vurgu else 1)
            t.create_text(x0 + kare / 2, y + kare / 2, text=str(bir), font=F_KALIN,
                          fill=R["beyaz"] if bir else R["mavi"])
        t.create_text(x + m * (kare + 4) + 8, y + kare / 2, text=f"= 0x{deger:X} ({deger})",
                      anchor=tk.W, font=F_KOD, fill=R["ikincil"])

    def _sim_grafik(self) -> None:
        """Simülasyonun o anki adımını grafik olarak çizer."""
        t = self._sim_tuval
        t.delete("all")
        k, adimlar, cisim, sbox = self._sim_k, self._sim_adimlar, self._son_cisim, self._son_sbox
        if not adimlar or cisim is None or sbox is None:
            return
        mod, m, n = SIM_MODLAR[self._sim_mod_var.get()], cisim.m, cisim.boyut
        w = max(t.winfo_width(), 900)
        satir = adimlar[k - 1][0] if k else adimlar[0][0]
        try:
            p1, p2 = int(self._sim_p1.get(), 0), int(self._sim_p2.get() or "0", 0)
        except ValueError:
            return
        if mod == "carp":
            ak = int(str(satir[2]).split("→")[-1].strip() or "0", 2) if satir[2] else p1
            sonuc = int(str(satir[4]), 2)
            bit = int(satir[0][1:]) if str(satir[0]).startswith("b") else None
            self._bitler_ciz(200, 14, ak, m, "a (o anki)")
            self._bitler_ciz(200, 64, p2, m, "b", vurgu=bit)
            self._bitler_ciz(200, 124, sonuc, m, "Sonuç", kare=34)
            t.create_text(200, 106, anchor=tk.W, font=F_KUCUK, fill=R["hata"],
                          text="kırmızı çerçeve: b'nin şu an okunan biti")
            return
        if mod == "ters":
            e = n - 2
            bit = int(satir[0].split()[1]) if str(satir[0]).startswith("bit") else None
            self._bitler_ciz(200, 14, e, m, f"Üs e = {e}", vurgu=bit)
            taban = int(str(satir[2]).split()[0], 16) if satir[2] else 0
            sonuc = int(str(satir[4]), 16)
            self._bitler_ciz(200, 70, taban, m, "Taban")
            self._bitler_ciz(200, 126, sonuc, m, "Sonuç", kare=34)
            return
        # DDT / LAT: her x bir kare; işlenen x'ler yeşil (eşleşti) ya da gri, şu anki mavi
        islenen = max(0, k - 1)
        sayac = sum(1 for a in adimlar[1:k] if a[2] == "eslesti")
        sutun = min(n, 64)
        kare = max(6, min(26, (w - 260) // sutun - 2))
        for x in range(n):
            r, c = divmod(x, sutun)
            x0, y0 = 20 + c * (kare + 2), 14 + r * (kare + 2)
            if x < islenen:
                renk = R["basari"] if adimlar[x + 1][2] == "eslesti" else "#CBD5E1"
            else:
                renk = R["bg"]
            if x == islenen - 1 and k <= n:
                renk = R["mavi"]
            t.create_rectangle(x0, y0, x0 + kare, y0 + kare, fill=renk, outline=R["kenar"])
            if kare >= 20:
                t.create_text(x0 + kare / 2, y0 + kare / 2, text=f"{x:X}", font=F_KUCUK,
                              fill=R["beyaz"] if renk in (R["basari"], R["mavi"]) else R["ikincil"])
        # sayaç çubuğu
        y_bar, x_bar, uzun = 150, 20, w - 60
        t.create_rectangle(x_bar, y_bar, x_bar + uzun, y_bar + 22, fill=R["kart"],
                           outline=R["kenar"])
        t.create_rectangle(x_bar, y_bar, x_bar + uzun * sayac / n, y_bar + 22,
                           fill=R["basari"], outline="")
        t.create_text(x_bar + 8, y_bar + 11, anchor=tk.W, font=F_KALIN, fill=R["metin"],
                      text=f"Sayaç: {sayac} / {n} x işlendi: {islenen}")
        if mod == "lat":
            orta = x_bar + uzun / 2
            t.create_line(orta, y_bar - 6, orta, y_bar + 28, fill=R["hata"], width=2)
            t.create_text(orta + 6, y_bar - 6, anchor=tk.W, font=F_KUCUK, fill=R["hata"],
                          text=f"N/2 = {n // 2}  (sapma = sayaç − N/2 = {sayac - n // 2})")
        t.create_text(w - 30, 14, anchor=tk.NE, font=F_KUCUK, fill=R["ikincil"],
                      text="yeşil: eşleşti   gri: eşleşmedi   mavi: şu anki x")

    def _sim_ileri(self) -> None:
        if self._sim_k >= len(self._sim_adimlar):
            self._sim_durdur()
            return
        self._sim_etiket_ver(self._sim_k - 1, False)
        satir = self._sim_adimlar[self._sim_k][0]
        oge = self._sim_agac.insert("", tk.END, values=satir, tags=("simdiki",))
        self._sim_agac.see(oge)
        self._sim_k += 1
        self._sim_yazi()

    def _sim_geri(self) -> None:
        self._sim_durdur()
        if self._sim_k <= 1:
            return
        self._sim_agac.delete(self._sim_agac.get_children()[-1])
        self._sim_k -= 1
        self._sim_etiket_ver(self._sim_k - 1, True)
        self._sim_yazi()

    def _sim_bastan(self) -> None:
        self._sim_durdur()
        self._sim_agac.delete(*self._sim_agac.get_children())
        self._sim_k = 0
        self._sim_ileri()

    def _sim_sona(self) -> None:
        self._sim_durdur()
        self._sim_etiket_ver(self._sim_k - 1, False)
        for k in range(self._sim_k, len(self._sim_adimlar)):
            satir, _, etiket = self._sim_adimlar[k]
            self._sim_agac.insert("", tk.END, values=satir, tags=(
                (etiket,) if etiket else ("cift" if k % 2 == 0 else "tek",)))
        self._sim_k = len(self._sim_adimlar)
        self._sim_etiket_ver(self._sim_k - 1, True)
        if self._sim_k:
            self._sim_agac.see(self._sim_agac.get_children()[-1])
        self._sim_yazi()

    def _sim_oynat(self) -> None:
        if self._sim_oynuyor:
            self._sim_durdur()
            return
        if self._sim_k >= len(self._sim_adimlar):
            self._sim_bastan()
        self._sim_oynuyor = True
        self._sim_oynat_btn.configure(text="⏸ Durdur")
        self._sim_tik()

    def _sim_tik(self) -> None:
        if not self._sim_oynuyor:
            return
        self._sim_ileri()
        if self._sim_oynuyor:
            self._kok.after(SIM_HIZ[self._sim_hiz.get()], self._sim_tik)

    def _sim_durdur(self) -> None:
        self._sim_oynuyor = False
        if hasattr(self, "_sim_oynat_btn"):
            self._sim_oynat_btn.configure(text="▶ Oynat")

    def _arayuz_kur(self, kok: tk.Tk) -> None:
        self._kok = kok
        kok.title(BASLIK)
        kok.geometry("1120x760")
        kok.minsize(860, 600)
        kok.configure(bg=R["bg"])
        self._stilleri_kur(kok)

        self._polinom_var = tk.StringVar(kok, value=ORNEKLER[0][1])
        self._ifade_var = tk.StringVar(kok, value=ORNEKLER[0][2])
        self._sira_var = tk.StringVar(kok, value="polinom")
        self._uyari_var, self._dizi_var = tk.StringVar(kok), tk.StringVar(kok)
        self._kart_vars = [tk.StringVar(kok, value="-") for _ in range(4)]

        ana = tk.Frame(kok, bg=R["bg"], padx=16, pady=12)
        ana.pack(fill=tk.BOTH, expand=True)

        self._uyari_serit = _kutu(ana, bg=R["hata_bg"], kenar=R["hata"], px=10, py=6)
        tk.Label(self._uyari_serit, textvariable=self._uyari_var, bg=R["hata_bg"],
                 fg=R["hata"], font=F_UI, anchor=tk.W).pack(fill=tk.X)

        self._ust_kart = _kutu(ana, bg=R["kart"], px=14, py=12)
        self._ust_kart.pack(fill=tk.X, pady=(0, 10))
        tk.Label(self._ust_kart, text=BASLIK, bg=R["kart"], fg=R["metin"], font=F_BAS).pack(
            anchor=tk.W, pady=(0, 8)
        )
        satir = tk.Frame(self._ust_kart, bg=R["kart"])
        satir.pack(fill=tk.X)
        satir.columnconfigure(1, weight=3)
        satir.columnconfigure(3, weight=2)
        for i, (et, var) in enumerate(
            (("Polinom P(x):", self._polinom_var), ("Haritalama f(x):", self._ifade_var))
        ):
            tk.Label(satir, text=et, bg=R["kart"], fg=R["metin"], font=F_UI).grid(
                row=0, column=i * 2, sticky=tk.W, padx=(0, 8)
            )
            e = ttk.Entry(satir, textvariable=var)
            e.grid(row=0, column=i * 2 + 1, sticky=tk.EW, padx=(0, 14))
            e.bind("<Return>", lambda _e: self._guncelle())
        ttk.Button(satir, text="Hesapla", style="Birincil.TButton", command=self._guncelle).grid(
            row=0, column=4, sticky=tk.E
        )

        ornekler = tk.Frame(self._ust_kart, bg=R["kart"])
        ornekler.pack(fill=tk.X, pady=(10, 0))
        tk.Label(ornekler, text="Hızlı Örnekler:", bg=R["kart"], fg=R["ikincil"],
                 font=F_KUCUK).pack(side=tk.LEFT, padx=(0, 8))
        for ad, p, f in ORNEKLER:
            btn = ttk.Button(ornekler, text=ad, style="Ornek.TButton",
                             command=lambda p=p, f=f: self._ornek_yukle(p, f))
            btn.pack(side=tk.LEFT, padx=(0, 6))

        cubuk = tk.Frame(ana, bg=R["bg"])
        cubuk.pack(fill=tk.X, pady=(0, 10))
        self._kart_widget: list[tuple[tk.Frame, tk.Label, tk.Label]] = []
        for i, baslik in enumerate(KART_BASLIK):
            cubuk.columnconfigure(i, weight=1, uniform="kart")
            k = _kutu(cubuk, px=12, py=8)
            k.grid(row=0, column=i, sticky=tk.EW, padx=(0, 8 if i < 3 else 0))
            b = tk.Label(k, text=baslik, bg=R["bg"], fg=R["ikincil"], font=F_KUCUK)
            b.pack(anchor=tk.W)
            d = tk.Label(k, textvariable=self._kart_vars[i], bg=R["bg"], fg=R["metin"], font=F_DEG)
            d.pack(anchor=tk.W, pady=(2, 0))
            self._kart_widget.append((k, b, d))

        defter = ttk.Notebook(ana)
        defter.pack(fill=tk.BOTH, expand=True)

        s1 = tk.Frame(defter, bg=R["bg"], padx=8, pady=8)
        defter.add(s1, text="1. GF(2^m)")
        sira_bar = tk.Frame(s1, bg=R["bg"])
        sira_bar.pack(fill=tk.X, pady=(0, 8))
        for metin, val in (("Polinom Sırası", "polinom"), ("Kuvvet Sırası (α^k)", "kuvvet")):
            ttk.Radiobutton(sira_bar, text=metin, variable=self._sira_var, value=val,
                            command=self._sira_degisti).pack(side=tk.LEFT, padx=(0, 14))
        self._gf_agac = self._agac_olustur(s1)

        s2 = tk.Frame(defter, bg=R["bg"], padx=8, pady=8)
        defter.add(s2, text="2. S-Kutusu")
        dizi_bar = _kutu(s2, bg=R["kart"], px=10, py=8)
        dizi_bar.pack(fill=tk.X, pady=(0, 8))
        ust_d = tk.Frame(dizi_bar, bg=R["kart"])
        ust_d.pack(fill=tk.X, pady=(0, 4))
        tk.Label(ust_d, text="S-Kutusu Dizisi:", bg=R["kart"], fg=R["ikincil"], font=F_KUCUK).pack(
            side=tk.LEFT
        )
        ttk.Button(ust_d, text="Kopyala", style="Ornek.TButton", command=self._kopyala).pack(
            side=tk.RIGHT
        )
        ttk.Entry(dizi_bar, textvariable=self._dizi_var, state="readonly", font=F_KOD).pack(
            fill=tk.X
        )
        self._sbox_agac = self._agac_olustur(s2)

        self._ddt_agac = self._matris_sekmesi(defter, "3. DDT", DDT_FORMUL)
        self._lat_agac = self._matris_sekmesi(defter, "4. LAT", LAT_FORMUL)
        self._sema_sekmesi(kok, defter)
        self._defter = defter
        self._son_analiz: AnalizSonuc | None = None
        self._sim_sekmesi(kok, defter)

    def _sema_sekmesi(self, kok: tk.Tk, defter: ttk.Notebook) -> None:
        """S-kutusunu giriş → kutu → çıkış şeklinde çizen sekmeyi kurar."""
        self._son_sbox: SBoxSonuc | None = None
        self._son_bilgi: dict[int, GFElemanBilgi] = {}
        self._secili_var = tk.IntVar(kok, value=2)
        s = tk.Frame(defter, bg=R["bg"], padx=8, pady=8)
        defter.add(s, text="5. S-Kutusu Şeması")
        bar = tk.Frame(s, bg=R["bg"])
        bar.pack(fill=tk.X, pady=(0, 8))
        tk.Label(bar, text="Giriş x:", bg=R["bg"], fg=R["metin"], font=F_KALIN).pack(side=tk.LEFT)
        self._secim = ttk.Spinbox(bar, from_=0, to=15, width=6, textvariable=self._secili_var,
                                  command=self._sema_ciz, font=F_KOD)
        self._secim.pack(side=tk.LEFT, padx=(6, 12))
        self._secim.bind("<Return>", lambda _e: self._sema_ciz())
        tk.Label(bar, text="Bir giriş seçin ya da alttaki listeden bir girişe tıklayın; "
                 "o girişin S-kutusundan geçip hangi çıkışa gittiği mavi ile gösterilir.",
                 bg=R["bg"], fg=R["ikincil"], font=F_KUCUK).pack(side=tk.LEFT)
        kutu = _kutu(s, px=0, py=0)
        kutu.pack(fill=tk.BOTH, expand=True)
        self._tuval = tk.Canvas(kutu, bg=R["bg"], highlightthickness=0)
        dy = ttk.Scrollbar(kutu, orient=tk.VERTICAL, command=self._tuval.yview)
        self._tuval.configure(yscrollcommand=dy.set)
        dy.pack(side=tk.RIGHT, fill=tk.Y)
        self._tuval.pack(fill=tk.BOTH, expand=True)
        self._tuval.bind("<Configure>", lambda _e: self._sema_ciz())
        self._tuval.bind("<MouseWheel>",
                         lambda e: self._tuval.yview_scroll(-1 if e.delta > 0 else 1, "units"))

    def _giris_sec(self, x: int) -> None:
        self._secili_var.set(x)
        self._sema_ciz()

    def _sema_ciz(self) -> None:
        """Üstte seçili girişin bit düzeyinde yolunu, altta tüm x → S(x) eşlemesini çizer."""
        t, sb, bilgi = self._tuval, self._son_sbox, self._son_bilgi
        t.delete("all")
        if sb is None:
            return
        n, m, tablo = len(sb.tablo), sb.m, sb.tablo
        try:
            x = int(self._secili_var.get()) % n
        except (tk.TclError, ValueError):
            x = 0
        y = tablo[x]
        w = max(t.winfo_width(), 760)
        orta = w / 2

        # --- 1) Seçili giriş: bitler → S-KUTUSU → bitler
        kare, ara = 24, 8
        yuk = m * kare + (m - 1) * ara
        kx0, kx1 = orta - 130, orta + 130
        ky0 = 48
        ky1 = ky0 + max(yuk, 96)
        bit_y0 = ky0 + (ky1 - ky0 - yuk) / 2
        gx, cx = kx0 - 170, kx1 + 146  # giriş ve çıkış bit karelerinin sol kenarı
        t.create_text(gx + kare / 2, ky0 - 26, text="GİRİŞ  x", font=F_KALIN, fill=R["metin"])
        t.create_text(cx + kare / 2, ky0 - 26, text="ÇIKIŞ  S(x)", font=F_KALIN, fill=R["metin"])
        t.create_rectangle(kx0, ky0, kx1, ky1, fill=R["kart"], outline=R["mavi"], width=2)
        t.create_text(orta, (ky0 + ky1) / 2 - 14, text="S-KUTUSU", font=F_BAS, fill=R["mavi"])
        t.create_text(orta, (ky0 + ky1) / 2 + 12, text=f"S(x) = {sb.ifade}",
                      font=F_KOD, fill=R["metin"])
        for i in range(m):
            bit = m - 1 - i  # en üstte en anlamlı bit
            yy = bit_y0 + i * (kare + ara)
            for sol, deger in ((gx, x), (cx, y)):
                bir = deger >> bit & 1
                t.create_rectangle(sol, yy, sol + kare, yy + kare, outline=R["mavi"],
                                   fill=R["mavi"] if bir else R["bg"])
                t.create_text(sol + kare / 2, yy + kare / 2, text=str(bir), font=F_KALIN,
                              fill=R["beyaz"] if bir else R["mavi"])
            t.create_text(gx - 8, yy + kare / 2, text=f"b{bit}", anchor=tk.E,
                          font=F_KUCUK, fill=R["ikincil"])
            t.create_text(cx + kare + 8, yy + kare / 2, text=f"b{bit}", anchor=tk.W,
                          font=F_KUCUK, fill=R["ikincil"])
            t.create_line(gx + kare, yy + kare / 2, kx0, yy + kare / 2, fill=R["mavi"],
                          width=2, arrow=tk.LAST)
            t.create_line(kx1, yy + kare / 2, cx, yy + kare / 2, fill=R["mavi"],
                          width=2, arrow=tk.LAST)
        alt = ky1 + 22
        t.create_text(gx + kare / 2, alt, text=f"{bilgi[x].hex}  =  {x}", font=F_KOD,
                      fill=R["metin"])
        t.create_text(cx + kare / 2, alt, text=f"{bilgi[y].hex}  =  {y}", font=F_KOD,
                      fill=R["metin"])
        t.create_text(orta, alt + 28, font=F_DEG, fill=R["mavi"],
                      text=f"S({bilgi[x].hex}) = {bilgi[y].hex}     "
                           f"({bilgi[x].ikili}  →  {bilgi[y].ikili})")

        # --- 2) Tüm girişler: x sütunu → kutu → S(x) sütunu
        y0 = alt + 130
        if n > SEMA_SINIR:
            t.create_text(orta, y0 - 30, width=w - 80, font=F_UI, fill=R["ikincil"],
                          text=f"{n} elemanlı S-kutusunda tüm eşleme çizgileri birbirine girer; "
                               f"bu yüzden tam çizim {SEMA_SINIR} elemana kadar gösterilir. "
                               "Yukarıdan istediğiniz girişi seçerek yolunu izleyebilirsiniz.")
            t.configure(scrollregion=t.bbox("all"))
            return
        sat, yari = 28, 56
        lx, rx = orta - 300, orta + 300
        gelen = [0] * n
        for v in tablo:
            gelen[v] += 1
        t.create_text(orta, y0 - 52, font=F_KALIN, fill=R["metin"],
                      text="Tüm girişlerin eşlemesi: her ok bir x değerini S(x) değerine bağlar")
        t.create_text(lx, y0 - 26, text="Giriş x", font=F_KALIN, fill=R["metin"])
        t.create_text(rx, y0 - 26, text="Çıkış S(x)", font=F_KALIN, fill=R["metin"])
        t.create_rectangle(orta - 110, y0 - 14, orta + 110, y0 + (n - 1) * sat + 14,
                           fill=R["kart"], outline=R["kenar"])
        t.create_text(orta, y0 - 26, text="S-KUTUSU", font=F_KALIN, fill=R["mavi"])
        for i in range(n):
            if i != x:
                t.create_line(lx + yari, y0 + i * sat, rx - yari, y0 + tablo[i] * sat,
                              fill=CIZGI, arrow=tk.LAST)
        t.create_line(lx + yari, y0 + x * sat, rx - yari, y0 + y * sat, fill=R["mavi"],
                      width=3, arrow=tk.LAST)
        for i in range(n):
            yy = y0 + i * sat
            etiket = f"{bilgi[i].hex}  {bilgi[i].ikili}"
            secili_g = i == x
            t.create_rectangle(lx - yari, yy - 11, lx + yari, yy + 11, tags=(f"g{i}",),
                               fill=R["mavi"] if secili_g else R["bg"],
                               outline=R["mavi"] if secili_g else R["kenar"])
            t.create_text(lx, yy, text=etiket, font=F_KOD, tags=(f"g{i}",),
                          fill=R["beyaz"] if secili_g else R["metin"])
            t.tag_bind(f"g{i}", "<Button-1>", lambda _e, i=i: self._giris_sec(i))
            t.tag_bind(f"g{i}", "<Enter>", lambda _e: t.configure(cursor="hand2"))
            t.tag_bind(f"g{i}", "<Leave>", lambda _e: t.configure(cursor=""))
            if i == y:
                dolgu, kenar, yazi = R["mavi"], R["mavi"], R["beyaz"]
            elif gelen[i] == 0:
                dolgu, kenar, yazi = R["kart"], R["kenar"], R["ikincil"]
            elif gelen[i] > 1:
                dolgu, kenar, yazi = R["hata_bg"], R["hata"], R["hata"]
            else:
                dolgu, kenar, yazi = R["bg"], R["kenar"], R["metin"]
            t.create_rectangle(rx - yari, yy - 11, rx + yari, yy + 11, fill=dolgu, outline=kenar)
            t.create_text(rx, yy, text=etiket, font=F_KOD, fill=yazi)
        if not sb.birebir:
            t.create_text(orta, y0 + n * sat + 12, font=F_KUCUK, fill=R["hata"],
                          text="Birebir değil: kırmızı çıkışlara birden fazla giriş gidiyor, "
                               "gri çıkışlara hiçbir giriş gitmiyor.")
        t.configure(scrollregion=(0, 0, w, t.bbox("all")[3] + 20))

    def _guncelle(self) -> None:
        try:
            cisim, elemanlar, sbox, analiz = self._hesapla(
                self._polinom_var.get(), self._ifade_var.get(), self._sira_var.get()
            )
        except ValueError as hata:
            self._uyari_var.set(str(hata))
            if not self._uyari_serit.winfo_ismapped():
                self._uyari_serit.pack(fill=tk.X, pady=(0, 8), before=self._ust_kart)
            # Eski sonuçlar ekranda kalırsa yeni girdiye aitmiş gibi okunur; hepsi temizlenir.
            self._son_cisim = None
            self._dizi_var.set("")
            for v in self._kart_vars:
                v.set("-")
            self._kart_boya(R["bg"], R["kenar"], R["metin"])
            for agac in (self._gf_agac, self._sbox_agac, self._ddt_agac, self._lat_agac):
                _tablo_doldur(agac, [], [])
            self._son_sbox, self._son_analiz = None, None
            self._sema_ciz()
            self._isi_ciz("ddt")
            self._isi_ciz("lat")
            self._sim_temizle("Önce üstten geçerli bir polinom ve fonksiyon hesaplayın.")
            return

        if self._uyari_serit.winfo_ismapped():
            self._uyari_serit.pack_forget()
        self._uyari_var.set("")
        self._son_cisim = cisim

        self._kart_vars[0].set(f"GF(2^{cisim.m}) • {cisim.boyut} eleman")
        self._kart_vars[1].set("Evet" if sbox.birebir else "Hayır")
        self._kart_vars[2].set(f"δ = {analiz.max_ddt}")
        self._kart_vars[3].set(f"|LAT| = {analiz.max_lat} • NLM = {analiz.dogrusalsizlik}")
        bg, fg = (R["basari_bg"], R["basari"]) if sbox.birebir else (R["hata_bg"], R["hata"])
        self._kart_boya(bg, fg, fg)

        bilgi = {e.ondalik: e for e in elemanlar}
        self._gf_doldur(elemanlar)
        self._dizi_var.set("[" + ", ".join(bilgi[v].hex for v in sbox.tablo) + "]")
        sbox_satir = [
            (x, bilgi[x].ikili, bilgi[x].hex, sx, bilgi[sx].ikili, bilgi[sx].hex)
            for x, sx in enumerate(sbox.tablo)
        ]
        _tablo_doldur(self._sbox_agac, SBOX_BASLIK, sbox_satir)

        n = len(analiz.ddt)
        hx = [bilgi[j].hex for j in range(n)]
        gen = 52 if n <= 16 else 44
        _tablo_doldur(self._ddt_agac, ["Δx \\ Δy", *hx],
                      [(bilgi[i].hex, *r) for i, r in enumerate(analiz.ddt)], gen)
        _tablo_doldur(self._lat_agac, ["a \\ b", *hx],
                      [(bilgi[i].hex, *r) for i, r in enumerate(analiz.lat)], gen)

        self._son_sbox, self._son_bilgi = sbox, bilgi
        self._secim.configure(to=n - 1)
        self._sema_ciz()
        self._son_analiz = analiz
        self._isi_ciz("ddt")
        self._isi_ciz("lat")
        self._sim_varsayilan()

    def _kart_boya(self, bg: str, kenar: str, fg: str) -> None:
        """Birebir kartını verilen renklere boyar (başarı, hata veya nötr)."""
        k, b, d = self._kart_widget[1]
        k.configure(bg=bg, highlightbackground=kenar)
        b.configure(bg=bg)
        d.configure(bg=bg, fg=fg)

    def _gf_doldur(self, elemanlar: list[GFElemanBilgi]) -> None:
        satirlar = [(e.ondalik, e.ikili, e.hex, e.kuvvet, e.ters, e.polinom) for e in elemanlar]
        _tablo_doldur(self._gf_agac, GF_BASLIK, satirlar)

    def _sira_degisti(self) -> None:
        if self._son_cisim is not None:
            self._gf_doldur(self._son_cisim.eleman_tablosu(sira=self._sira_var.get()))

    def _ornek_yukle(self, polinom: str, ifade: str) -> None:
        self._polinom_var.set(polinom)
        self._ifade_var.set(ifade)
        self._guncelle()

    def _kopyala(self) -> None:
        self._kok.clipboard_clear()
        self._kok.clipboard_append(self._dizi_var.get())

    def calistir(self) -> None:
        """Kullanıcı arayüzünü başlatır ve varsayılan örneği hesaplar."""
        kok = tk.Tk()
        self._arayuz_kur(kok)
        self._guncelle()
        kok.mainloop()
