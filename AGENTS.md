# AGENTS.md — Bilgi İşleme ve Kriptografi Ortak Çalışma Rehberi

Bu belge, projede çalışan **tüm ekip üyeleri ve yapay zekâ kodlama ajanları** için tek kaynak (source of truth) niteliğindedir. Çakışmasız, paralel ve hızlı geliştirme için aşağıdaki mimari ve kurallara uyulur.

---

## 1. Proje Kapsamı (4 Problem)

1. **Problem 1:** Girilen indirgenemez polinom altında $GF(2^m)$ sonlu cisminin elemanlarını üretmek.
2. **Problem 2:** Kullanıcının girdiği haritalama fonksiyonuna göre S-kutusu (S-Box) oluşturmak.
3. **Problem 3:** Oluşturulan S-kutusunun **DDT** (Fark Dağılım Tablosu) ve **LAT** (Doğrusal Yaklaşım Tablosu) tablolarını hesaplamak.
4. **Problem 4:** Tüm bu fonksiyonları tek bir kullanıcı arayüzü (UI) üzerinde çalışacak şekilde tasarlamak.

---

## 2. 3 Grup İş Bölümü ve Dosya Sahipliği

Her grup yalnızca **kendi sorumlu olduğu dosyalarda** değişiklik yapar. Bu sayede 3 grup aynı anda paralel çalışabilir ve merge çakışması (conflict) yaşanmaz.

| Grup | Sorumlu Olduğu Problemler | Branch Adı | Sahip Olduğu Dosyalar | Uyguladığı Kontrat (`contracts.py`) |
| :--- | :--- | :--- | :--- | :--- |
| **Grup 1** | Problem 1 — $GF(2^m)$ Eleman Üretimi & Cisim Aritmetiği | `feat/grup1-gf2m` | `gf2m.py`, `tests/test_gf2m.py` | `SonluCisimBase` (`GF2m`) |
| **Grup 2** | Problem 2 & 3 — S-Kutusu + DDT / LAT Analizi | `feat/grup2-sbox-analiz` | `sbox.py`, `analiz.py`, `tests/test_sbox_analiz.py` | `SKutusuUreticiBase`, `KriptanalizBase` |
| **Grup 3** | Problem 4 — Kullanıcı Arayüzü & Entegrasyon | `feat/grup3-ui` | `ui.py`, `app.py`, `tests/test_ui.py` | `UygulamaArayuzuBase` |

### Hedef Klasör Yapısı

```text
kriptografi/
├── AGENTS.md                 # Ortak çalışma rehberi (bu dosya)
├── contracts.py              # Ortak ABC arayüzleri ve veri modelleri (SABİT SÖZLEŞME)
├── gf2m.py                   # [Grup 1] GF2m(polinom) sınıfı ve polinom yardımcıları
├── sbox.py                   # [Grup 2] Haritalama fonksiyonundan S-kutusu üretici
├── analiz.py                 # [Grup 2] DDT ve LAT hesaplayıcı
├── ui.py                     # [Grup 3] Tkinter (veya seçilen) kullanıcı arayüzü
├── app.py                    # [Grup 3] Uygulama giriş noktası (tüm grupları bağlar)
└── tests/
    ├── test_gf2m.py          # [Grup 1]
    ├── test_sbox_analiz.py   # [Grup 2]
    └── test_ui.py            # [Grup 3]
```

---

## 3. Soyutlama (Abstraction) ve Bağımlılık Kuralları

Modüller arası veri akışı tek yönlüdür ve `contracts.py` üzerinden yürür:

```text
Grup 1 (GF2m) ──► Grup 2 (SKutusuUretici, Kriptanaliz) ──► Grup 3 (UI / app.py)
       └────────────────────── contracts.py ──────────────────────┘
```

1. **`contracts.py` değiştirilmez:** Grup branch'lerinde `contracts.py` dosyasına dokunmayın. Bir imza değişikliği gerekirse ekipçe anlaşıp önce `main` üzerinde ayrı bir PR ile güncelleyin.
2. **Bağımlılık yönü:**
   - **Grup 1 (`gf2m.py`):** Yalnızca `contracts.py` ve Python standart kütüphanesini kullanır. Diğer grupların dosyalarını import **etmez**.
   - **Grup 2 (`sbox.py`, `analiz.py`):** `contracts.py` üzerinden `SonluCisimBase` tipine bağımlı yazılır. Grup 1 merge edilene kadar basit bir mock/sahte cisimle kendi testlerini çalıştırabilir.
   - **Grup 3 (`ui.py`, `app.py`):** Arayüz sınıflarını `contracts.py` kontratlarına göre tasarlar (bağımlılık enjeksiyonu: `cisim_sinifi`, `sbox_uretici`, `analizci`). Diğer gruplar bitmeden sahte (mock) verilerle UI'ı tamamen çalışır hale getirebilir; `main`'de birleşince gerçek sınıfları `app.py` içinde bağlar.
3. **Sıfır dış bağımlılık (tercih):** Python 3.10+ standart kütüphanesi (`tkinter`, `dataclasses`, `abc`, `re`, `unittest`) ile her makinede `pip install` gerektirmeden çalışması hedeflenir.

---

## 4. Matematiksel Standartlar (Tüm Gruplar İçin Ortak)

Uyumsuzluk yaşamamak için 3 grup da aşağıdaki kuralları kabul eder:

- **Eleman temsili:** $GF(2^m)$ elemanları `0 .. 2^m - 1` arası `int` (bit maskesi) olarak taşınır. Örnek: $x^3 + x + 1 \leftrightarrow \texttt{0b1011} = 11$.
- **Çarpımsal ters ($0^{-1}$):** AES/kriptografi standardına göre $0$'ın tersi $0$ kabul edilir (`ters(0) == 0`).
- **Polinom girişi:** `"x^4 + x + 1"`, `"10011"`, `"0x13"` veya `int` kabul edilir; indirgenemez olmayan polinom reddedilir (`ValueError`).
- **Haritalama sözdizimi (Grup 2):** Kullanıcı üs için `^` yazabilmelidir (ör. `x^-1`, `x^3 + x + 1`, `2*x^-1 + 1`).
- **DDT tanımı (Grup 2):**
  $$\text{DDT}[\Delta x][\Delta y] = \#\{x \in [0, N-1] \mid S(x) \oplus S(x \oplus \Delta x) = \Delta y\}$$
- **LAT tanımı (Grup 2, sapma/bias formu):**
  $$\text{LAT}[a][b] = \#\{x \in [0, N-1] \mid \langle a, x \rangle = \langle b, S(x) \rangle\} - \frac{N}{2}$$

---

## 5. Git ve Ajan Çalışma Kuralları

1. **`main` dalına doğrudan geliştirme commit'i atmayın.** Her grup kendi dalında (`feat/grup1-gf2m`, `feat/grup2-sbox-analiz`, `feat/grup3-ui`) çalışır.
2. **Başka grubun dosyasına dokunmayın.** Kendi dosyanız dışında bir şey gerekiyorsa önce ekip arkadaşınıza haber verin.
3. **Kısa, okunabilir, Türkçe yorumlu kod yazın.** Fonksiyon ve sınıf isimleri açık, docstring'li ve tip etiketli (type hints) olmalıdır.
4. **Test zorunluluğu:** PR açmadan önce kendi testleriniz geçmelidir:
   ```bash
   python -m unittest discover -s tests
   ```
5. **Birleştirme sırası (önerilen):**
   1. `feat/grup1-gf2m` → `main`
   2. `feat/grup2-sbox-analiz` → `main`
   3. `feat/grup3-ui` → `main` (son entegrasyon `app.py`)
