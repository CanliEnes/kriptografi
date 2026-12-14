"""
Proje Giriş Noktası (Composition Root).

Tüm grupların implementasyonlarını tek yerde bağlar ve uygulamayı başlatır.
Çalıştırmak için:
    python app.py
"""

from src.gf2m import GF2m
from src.sbox import Kriptanaliz, SKutusuUretici
from src.ui import UygulamaArayuzu


def main() -> None:
    arayuz = UygulamaArayuzu(
        cisim_sinifi=GF2m,
        sbox_uretici=SKutusuUretici(),
        analizci=Kriptanaliz(),
    )
    arayuz.calistir()


if __name__ == "__main__":
    main()
