# AGENTS.md — Bilgi İşleme ve Kriptografi Ortak Çalışma Rehberi

Bu belge, projede çalışan **tüm ekip üyeleri ve yapay zekâ kodlama ajanları** için tek kaynak (source of truth) niteliğindedir. Proje yöneticisi tarafından belirlenen bu mimari sayesinde **3 grup paralel, çakışmasız ve birbirini beklemeden** geliştirme yapabilir.

---

## 1. Proje Kapsamı (4 Problem)

1. **Problem 1:** Girilen indirgenemez polinom altında $GF(2^m)$ sonlu cisminin elemanlarını üretmek.
2. **Problem 2:** Kullanıcının girdiği haritalama fonksiyonuna göre S-kutusu (S-Box) oluşturmak.
3. **Problem 3:** Oluşturulan S-kutusunun **DDT** (Fark Dağılım Tablosu) ve **LAT** (Doğrusal Yaklaşım Tablosu) tablolarını hesaplamak.
4. **Problem 4:** Tüm bu fonksiyonları tek bir kullanıcı arayüzü (UI) üzerinde çalışacak şekilde tasarlamak.

---

## 2. 3 Grup İş Bölümü ve Dosya Sahipliği

Her grup **yalnızca kendi klasöründeki ve kendi test dosyasındaki** kodları değiştirir.

| Rol / Grup | Sorumlu Olduğu Alan | Branch | Sahip Olduğu Dosyalar | Uyguladığı Kontrat (`src/contracts.py`) |
| :--- | :--- | :--- | :--- | :--- |
| **Yönetici / Mimar** | Proje iskeleti, kontratlar, PR inceleme & merge | `main` | `AGENTS.md`, `README.md`, `src/contracts.py`, `app.py`, `tests/test_contracts.py` | Tüm soyutlamalar |
| **Grup 1** | Problem 1 — $GF(2^m)$ Eleman Üretimi & Aritmetik | `feat/grup1-gf2m` | `src/gf2m/*`, `tests/test_gf2m.py` | `SonluCisimBase` (`GF2m`) |
| **Grup 2** | Problem 2 & 3 — S-Kutusu + DDT / LAT Analizi | `feat/grup2-sbox-analiz` | `src/sbox/*`, `tests/test_sbox_analysis.py` | `SKutusuUreticiBase`, `KriptanalizBase` |
| **Grup 3** | Problem 4 — Kullanıcı Arayüzü (UI) | `feat/grup3-ui` | `src/ui/*`, `tests/test_ui.py` | `UygulamaArayuzuBase` |

### Proje Klasör Yapısı

```text
kriptografi/
├── AGENTS.md                   # Ekip & ajan kuralları + grup görev kartları (bu dosya)
├── README.md                   # Hızlı başlangıç ve çalıştırma rehberi
├── app.py                      # Giriş noktası (tüm grupları DI ile bağlar)
├── src/
│   ├── __init__.py
│   ├── contracts.py            # [SABİT SÖZLEŞME] Ortak dataclass ve ABC arayüzleri
│   ├── gf2m/                   # [GRUP 1]
│   │   ├── __init__.py
│   │   └── field.py            # GF2m(SonluCisimBase)
│   ├── sbox/                   # [GRUP 2]
│   │   ├── __init__.py
│   │   ├── generator.py        # SKutusuUretici(SKutusuUreticiBase)
│   │   └── analysis.py         # Kriptanaliz(KriptanalizBase)
│   └── ui/                     # [GRUP 3]
│       ├── __init__.py
│       └── window.py           # UygulamaArayuzu(UygulamaArayuzuBase)
└── tests/
    ├── test_contracts.py       # [YÖNETİCİ] Kontrat ve mock uçtan uca akış testi
    ├── test_gf2m.py            # [GRUP 1] Kabul testleri
    ├── test_sbox_analysis.py   # [GRUP 2] Kabul testleri
    └── test_ui.py              # [GRUP 3] Arayüz testleri
```

---

## 3. Soyutlama (Abstraction) ve Bağımlılık Kuralları

```text
Grup 1 (src/gf2m) ──► Grup 2 (src/sbox) ──► Grup 3 (src/ui) ◄── app.py
         └────────────── src/contracts.py ──────────────┘
```

1. **`src/contracts.py` değiştirilmez:** Grup branch'lerinde `src/contracts.py` ve `app.py` dosyalarına dokunmayın. Kontratta değişiklik gerekirse proje yöneticisiyle konuşup `main` üzerinde ayrı bir PR ile güncelleyin.
2. **Çapraz bağımlılık yasağı:**
   - **Grup 1 (`src/gf2m/`):** Yalnızca `src.contracts` ve Python standart kütüphanesini kullanır.
   - **Grup 2 (`src/sbox/`):** Yalnızca `src.contracts` (`SonluCisimBase`) tipine bağımlıdır; `src.gf2m` modülünü doğrudan import **etmez**. Grup 1 bitmeden mock cisimle testlerini çalıştırır.
   - **Grup 3 (`src/ui/`):** Yalnızca `src.contracts` üzerinden çalışır (`self.cisim_sinifi`, `self.sbox_uretici`, `self.analizci`). `src.gf2m` veya `src.sbox` import **etmez**. Grup 1 ve 2 bitmeden sahte (mock) sınıflarla arayüzünü geliştirip test edebilir.
3. **Sıfır dış bağımlılık:** Python 3.10+ standart kütüphanesi (`tkinter`, `dataclasses`, `abc`, `re`, `unittest`) kullanılır; ek paket kurulmasına gerek kalmaz.

---

## 4. Matematiksel Standartlar (Ortak Kabul)

- **Eleman temsili:** $GF(2^m)$ elemanları `0 .. 2^m - 1` aralığında `int` (bit maskesi) olarak taşınır. Örn: $x^3 + x + 1 \leftrightarrow \texttt{0b1011} = 11$.
- **Çarpımsal ters ($0^{-1}$):** AES standardına göre `ters(0) == 0`.
- **Polinom formatı (Grup 1):** `"x^4 + x + 1"`, `"10011"`, `"0x13"` ve `int` desteklenir; indirgenemez olmayan polinom `ValueError` fırlatır.
- **Haritalama formatı (Grup 2):** Kullanıcı üs için `^` yazabilmelidir (ör. `x^-1`, `x^3`, `x^3 + x + 1`, `2*x^-1 + 1`, `ters(x) + 3`).
- **DDT tanımı (Grup 2):**
  $$\text{DDT}[\Delta x][\Delta y] = \#\{x \in [0, N-1] \mid S(x) \oplus S(x \oplus \Delta x) = \Delta y\}$$
- **LAT tanımı (Grup 2, sapma/bias formu):**
  $$\text{LAT}[a][b] = \#\{x \in [0, N-1] \mid \langle a, x \rangle = \langle b, S(x) \rangle\} - \frac{N}{2}$$

---

## 5. Git ve Test İş Akışı

1. `main` dalına doğrudan commit atmayın. Önce kendi branch'inizi açın:
   ```bash
   git checkout main && git pull
   git checkout -b feat/grupX-...
   ```
2. Kendi test dosyanızdaki `@unittest.skip` dekoratörünü kaldırın, gerekirse ek testler yazın.
3. PR açmadan önce tüm test paketini çalıştırın:
   ```bash
   python -m unittest discover -s tests -v
   ```
4. Tüm testler yeşil olduğunda branch'inizi pushlayıp `main`'e Pull Request açın.

---

## 6. Gruplar İçin Hazır Görev Kartları (Ajan / Ekip Yönlendirme)

### Grup 1 Görev Kartı (`feat/grup1-gf2m`)
> `AGENTS.md` ve `src/contracts.py` dosyasını oku. Sadece `src/gf2m/field.py` ve `tests/test_gf2m.py` dosyalarında çalış. `SonluCisimBase` kontratını uygulayan `GF2m` sınıfını ve `polinom_ayristir`, `polinom_metne_cevir`, `indirgenemez_mi` fonksiyonlarını tamamla. `tests/test_gf2m.py` içindeki `@unittest.skip` satırını kaldırıp `python -m unittest discover -s tests -v` komutunun tamamen geçtiğini doğrula.

### Grup 2 Görev Kartı (`feat/grup2-sbox-analiz`)
> `AGENTS.md` ve `src/contracts.py` dosyasını oku. Sadece `src/sbox/generator.py`, `src/sbox/analysis.py` ve `tests/test_sbox_analysis.py` dosyalarında çalış. `src.gf2m`'yi import etmeden yalnızca `SonluCisimBase` kontratını kullanarak `SKutusuUretici` (Problem 2) ve `Kriptanaliz` (Problem 3: DDT ve LAT) sınıflarını tamamla. `tests/test_sbox_analysis.py` içindeki `@unittest.skip` satırını kaldırıp tüm testlerin geçtiğini doğrula.

### Grup 3 Görev Kartı (`feat/grup3-ui`)
> `AGENTS.md` ve `src/contracts.py` dosyasını oku. Sadece `src/ui/window.py` ve `tests/test_ui.py` dosyalarında çalış. `UygulamaArayuzuBase` kontratını uygulayan Tkinter (`ttk.Style` `clam` teması) tabanlı **sade, temiz beyaz temalı** `UygulamaArayuzu` sınıfını yaz. Yalnızca `self.cisim_sinifi`, `self.sbox_uretici` ve `self.analizci` üzerinden çalış (`src.gf2m` veya `src.sbox` import etme). `tests/test_contracts.py`'deki gibi mock sınıflarla arayüzü bağımsız olarak test et.

#### Grup 3 İçin Beyaz Tema UI Tasarım Rehberi
- **Renk Paleti:**
  - Ana arka plan: `#FFFFFF` | Kart / üst panel yüzeyi: `#F8FAFC` | Kenarlık: `#E2E8F0`
  - Ana metin: `#0F172A` | İkincil / ipucu metni: `#64748B`
  - Birincil buton: `#2563EB` (hover `#1D4ED8`, yazı `#FFFFFF`)
  - Başarı: `#16A34A` (zemin `#F0FDF4`) | Hata: `#DC2626` (zemin `#FEF2F2`)
- **Yazı Tipleri:** Başlık ve kontroller `Segoe UI` (10–13 pt); tablo, ikili/hex ve DDT/LAT matrisleri `Consolas` (10 pt, sabit genişlik).
- **Ekran Düzeni (3 Sade Katman):**
  1. **Üst Kontrol Kartı:** İndirgenemez polinom girişi (`x^4 + x + 1`), haritalama fonksiyonu girişi (`x^-1`), sağda `Hesapla` butonu (`Enter` destekli) ve altta 3–4 hızlı örnek butonu.
  2. **Özet Metrik Çubuğu (4 Mini Beyaz Kart):** `Cisim & Boyut`, `Birebir (Evet/Hayır)`, `Max DDT (δ)`, `Max |LAT| & Doğrusalsızlık`.
  3. **4 Sekmeli Alan (`ttk.Notebook`):**
     - `1. GF(2^m)`: `Polinom Sırası / Kuvvet Sırası (α^k)` seçimi + zebra satırlı tablo (`Ondalık | İkili | Hex | Kuvvet | Ters | Polinom`).
     - `2. S-Kutusu`: Üstte kopyalanabilir dizi kutusu, altta `x → S(x)` tablosu.
     - `3. DDT`: Üstte formül açıklaması + yatay/dikey kaydırmalı monospace matris.
     - `4. LAT`: Üstte formül açıklaması + yatay/dikey kaydırmalı monospace matris.
- **Davranış:** Açılışta varsayılan örnek (`x^4 + x + 1`, `x^-1`) otomatik hesaplı gelsin; hatalı girişlerde uygulama çökmeden üstte ince kırmızı uyarı şeridi gösterilsin.

