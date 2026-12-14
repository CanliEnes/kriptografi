# Bilgi İşleme ve Kriptografi — GF(2^m), S-Kutusu, DDT & LAT Projesi

Bu repo, 4 parçalı kriptografi uygulamasının **3 grup tarafından paralel ve çakışmasız** geliştirilmesi için ortak soyutlama (abstraction) mimarisiyle yapılandırılmıştır.

## Problemler
1. Girilen indirgenemez polinom altında $GF(2^m)$ sonlu cisminin elemanlarını üretme (**Grup 1**)
2. Kullanıcının girdiği haritalama fonksiyonuna göre S-kutusu oluşturma (**Grup 2**)
3. S-kutusunun **DDT** ve **LAT** tablolarını hesaplama (**Grup 2**)
4. Tüm fonksiyonları bir kullanıcı arayüzü üzerinde çalıştırma (**Grup 3**)

## Hızlı Başlangıç

Gereksinim: **Python 3.10+** (harici paket kurulumu gerekmez).

```bash
# Testleri çalıştır
python -m unittest discover -s tests -v

# Tüm gruplar birleştikten sonra uygulamayı başlat
python app.py
```

## Ekip İçin Kurallar ve Görev Kartları
Mimari kurallar, dosya sahipliği, matematiksel standartlar ve her grubun hazır görev kartları için **[AGENTS.md](AGENTS.md)** dosyasını okuyun. Ortak sınıf imzaları **[src/contracts.py](src/contracts.py)** dosyasındadır.
