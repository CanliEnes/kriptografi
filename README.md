# Bilgi İşleme ve Kriptografi — GF(2^m), S-Kutusu, DDT & LAT Projesi

Bu repodaki 4 parçalı kriptografi uygulaması **3 grup** tarafından paralel geliştirilir. Ortak bir kontrat katmanı sayesinde parçalar birleştiğinde **tek bir proje** gibi çalışır ve görünür.

## Problemler ve Gruplar
| # | Problem | Grup | Branch |
|---|---|---|---|
| P1 | Girilen indirgenemez polinom altında $GF(2^m)$ sonlu cisminin elemanlarını üretmek | **Grup 1** | `feat/grup1-gf2m` |
| P2 | Kullanıcının girdiği haritalama fonksiyonuna göre S-kutusu oluşturmak | **Grup 2** | `feat/grup2-sbox-analiz` |
| P3 | S-kutusunun **DDT** ve **LAT** tablolarını oluşturmak | **Grup 2** | `feat/grup2-sbox-analiz` |
| P4 | Tüm fonksiyonları tek bir kullanıcı arayüzünde çalıştırmak | **Grup 3** | `feat/grup3-ui` |

## Kurallar (özet)
- **Yalnızca Python standart kütüphanesi.** Hazır kriptografi veya matematik kütüphanesi ve yapıştırılmış hazır tablo kullanılmaz.
- **Gereksiz satır yok.** Ölü kod, `print`, tekrar eden yardımcı fonksiyon ve kontrat dışı public isim eklenmez.
- **Herkes kendi dosyasında.** Ortak adlar ve stil kuralları **[AGENTS.md](AGENTS.md)**'de, sınıf imzaları **[src/contracts.py](src/contracts.py)**'de.

Yapay zekâ kullanan üyeler, kendi grubunun görev kartını [AGENTS.md](AGENTS.md)'nin 9. bölümünden alır.

## Çalıştırma
Gereksinim: **Python 3.10+**. Harici paket gerekmez. Windows'ta `python` yerine `py` de yazılabilir.

```bash
# Testleri çalıştır
python -m unittest discover -s tests -v

# Tüm gruplar birleştikten sonra uygulamayı başlat
python app.py
```
