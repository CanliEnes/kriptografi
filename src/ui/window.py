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
        bilgi = tk.StringVar(s, value="Farenizi bir hücrenin üstüne getirin: değeri burada "
                                      "gösterilir. Koyu renk = büyük değer.")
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
        tuval.bind("<Motion>", lambda e: self._isi_goster(tur, e))
        tablo_kutu = tk.Frame(govde, bg=R["bg"])
        agac = self._agac_olustur(tablo_kutu)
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

    def _isi_goster(self, tur: str, olay: tk.Event) -> None:
        """Farenin altındaki hücrenin konumunu ve değerini yazar."""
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
        u["bilgi"].set(f"{ad}[0x{i:X}][0x{j:X}] = {matris[i][j]}")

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
        self._son_analiz: AnalizSonuc | None = None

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
