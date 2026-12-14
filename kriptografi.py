"""
Bilgi İşleme ve Kriptografi: basit, eğitim amaçlı implementasyonlar.

UYARI: Buradaki kodlar öğrenmek içindir. Gerçek sistemlerde kullanmayın;
`cryptography` gibi denetlenmiş kütüphaneleri tercih edin (padding yok,
yan kanal koruması yok, vs.).

Bölümler
  1. Sayı teorisi : EBOB, genişletilmiş Öklid, modüler ters, hızlı üs alma,
                    Euler phi, Çin kalan teoremi
  2. Asallık      : Eratosthenes eleği, deneme bölmesi, Miller-Rabin, asal üretimi
  3. Klasik       : Sezar (+kaba kuvvet), Vigenère, XOR / tek kullanımlık şerit (OTP)
  4. Açık anahtar : RSA (anahtar, şifreleme, CRT ile çözme, imza, kırma), Diffie-Hellman
  5. Bilgi teorisi: Shannon entropisi, Huffman kodlaması, Base64
  6. Hata kontrol : parite biti, Hamming(7,4), CRC-8, Luhn
  7. Özet (hash)  : djb2, SHA-256 çığ etkisi

Kullanım
  python kriptografi.py          -> tüm demoları çalıştırır
  python kriptografi.py --test   -> sadece testleri çalıştırır
"""

import base64
import hashlib
import heapq
import math
import secrets
import sys
from collections import Counter


# =============================================================================
# 1. SAYI TEORİSİ
# =============================================================================

def ebob(a: int, b: int) -> int:
    """Öklid algoritması: ebob(a, b) = ebob(b, a mod b)."""
    while b:
        a, b = b, a % b
    return abs(a)


def ekok(a: int, b: int) -> int:
    """En küçük ortak kat: a*b / ebob(a, b)."""
    return abs(a * b) // ebob(a, b)


def genisletilmis_oklid(a: int, b: int) -> tuple[int, int, int]:
    """
    Genişletilmiş Öklid algoritması (iteratif).
    a*x + b*y = ebob(a, b) eşitliğini sağlayan (g, x, y) üçlüsünü döndürür.

    Fikir: her adımda kalanı r = eski_r - q*r ile güncellerken, aynı işlemi
    x ve y katsayılarına da uygularız. Böylece her r değeri a*x + b*y olarak
    ifade edilmiş olur; son sıfır olmayan r, EBOB'dur.
    """
    eski_r, r = a, b
    eski_x, x = 1, 0
    eski_y, y = 0, 1
    while r != 0:
        q = eski_r // r
        eski_r, r = r, eski_r - q * r
        eski_x, x = x, eski_x - q * x
        eski_y, y = y, eski_y - q * y
    return eski_r, eski_x, eski_y


def genisletilmis_oklid_ozyinelemeli(a: int, b: int) -> tuple[int, int, int]:
    """
    Aynı algoritmanın özyinelemeli hali.
    ebob(a, b) = ebob(b, a mod b) ve  b*x1 + (a mod b)*y1 = g  ise
    a*y1 + b*(x1 - (a//b)*y1) = g  olur.
    """
    if b == 0:
        return a, 1, 0
    g, x1, y1 = genisletilmis_oklid_ozyinelemeli(b, a % b)
    return g, y1, x1 - (a // b) * y1


def genisletilmis_oklid_tablo(a: int, b: int) -> None:
    """Algoritmayı adım adım tablo halinde yazdırır (ders defteri gibi)."""
    print(f"  {'q':>6} {'r':>8} {'x':>8} {'y':>8}")
    eski_r, r = a, b
    eski_x, x = 1, 0
    eski_y, y = 0, 1
    print(f"  {'-':>6} {eski_r:>8} {eski_x:>8} {eski_y:>8}")
    print(f"  {'-':>6} {r:>8} {x:>8} {y:>8}")
    while r != 0:
        q = eski_r // r
        eski_r, r = r, eski_r - q * r
        eski_x, x = x, eski_x - q * x
        eski_y, y = y, eski_y - q * y
        print(f"  {q:>6} {r:>8} {x:>8} {y:>8}")
    print(f"  => ebob = {eski_r},  {a}*({eski_x}) + {b}*({eski_y}) = {a * eski_x + b * eski_y}")


def moduler_ters(a: int, m: int) -> int:
    """
    a * x ≡ 1 (mod m) olan x'i bulur.
    Genişletilmiş Öklid: a*x + m*y = 1  =>  a*x ≡ 1 (mod m).
    Sadece ebob(a, m) = 1 ise vardır.
    """
    g, x, _ = genisletilmis_oklid(a % m, m)
    if g != 1:
        raise ValueError(f"{a} sayısının mod {m} altında tersi yok (ebob = {g})")
    return x % m


def hizli_us(taban: int, us: int, mod: int) -> int:
    """
    Kare al ve çarp (square-and-multiply) yöntemiyle taban^us mod 'mod'.
    Üssün ikili gösterimindeki her bit için bir kare alma yapılır;
    bit 1 ise sonuç tabanla çarpılır. Karmaşıklık: O(log us).
    (Python'daki pow(taban, us, mod) ile aynı işi yapar.)
    """
    if mod == 1:
        return 0
    sonuc = 1
    taban %= mod
    while us > 0:
        if us & 1:
            sonuc = sonuc * taban % mod
        taban = taban * taban % mod
        us >>= 1
    return sonuc


def asal_carpanlar(n: int) -> dict[int, int]:
    """Deneme bölmesiyle asal çarpanlara ayırma: 360 -> {2: 3, 3: 2, 5: 1}."""
    carpanlar: dict[int, int] = {}
    d = 2
    while d * d <= n:
        while n % d == 0:
            carpanlar[d] = carpanlar.get(d, 0) + 1
            n //= d
        d += 1 if d == 2 else 2
    if n > 1:
        carpanlar[n] = carpanlar.get(n, 0) + 1
    return carpanlar


def euler_phi(n: int) -> int:
    """
    Euler totient: 1..n arasında n ile aralarında asal olan sayıların adedi.
    phi(n) = n * Π (1 - 1/p),  p | n.
    """
    sonuc = n
    for p in asal_carpanlar(n):
        sonuc -= sonuc // p
    return sonuc


def cin_kalan_teoremi(kalanlar: list[int], modlar: list[int]) -> int:
    """
    x ≡ a_i (mod m_i) sistemini çözer (m_i'ler ikişer ikişer aralarında asal).
    x = Σ a_i * M_i * (M_i^-1 mod m_i)   (M = Π m_i, M_i = M / m_i)
    """
    M = 1
    for m in modlar:
        M *= m
    x = 0
    for a, m in zip(kalanlar, modlar):
        Mi = M // m
        x += a * Mi * moduler_ters(Mi, m)
    return x % M


# =============================================================================
# 2. ASALLIK
# =============================================================================

def eratosthenes(n: int) -> list[int]:
    """n'e kadar (dahil) tüm asalları Eratosthenes eleğiyle bulur."""
    if n < 2:
        return []
    asal = [True] * (n + 1)
    asal[0] = asal[1] = False
    for i in range(2, math.isqrt(n) + 1):
        if asal[i]:
            for j in range(i * i, n + 1, i):
                asal[j] = False
    return [i for i, a in enumerate(asal) if a]


def asal_mi_deneme(n: int) -> bool:
    """Kesin ama yavaş: √n'e kadar bölen arar."""
    if n < 2:
        return False
    if n < 4:
        return True
    if n % 2 == 0:
        return False
    for d in range(3, math.isqrt(n) + 1, 2):
        if n % d == 0:
            return False
    return True


KUCUK_ASALLAR = tuple(eratosthenes(100))


def miller_rabin(n: int, tur: int = 40) -> bool:
    """
    Olasılıksal asallık testi.
    n-1 = 2^s * d yazılır. Rastgele a için a^d ≡ 1 veya bir r < s için
    a^(2^r * d) ≡ -1 (mod n) değilse n kesinlikle bileşiktir.
    Asal olmayan bir sayının 'tur' testi geçme olasılığı ≤ 4^(-tur).
    """
    if n < 2:
        return False
    for p in KUCUK_ASALLAR:
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for _ in range(tur):
        a = 2 + secrets.randbelow(n - 3)  # 2 <= a <= n-2
        x = hizli_us(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False  # tanık bulundu: bileşik
    return True


def asal_uret(bit: int) -> int:
    """Tam olarak 'bit' bitlik rastgele bir asal üretir."""
    if bit < 2:
        raise ValueError("bit >= 2 olmalı")
    while True:
        # En üst biti 1 yap (uzunluk garanti), en alt biti 1 yap (tek sayı)
        aday = secrets.randbits(bit) | (1 << (bit - 1)) | 1
        if miller_rabin(aday):
            return aday


def guvenli_asal_uret(bit: int) -> int:
    """p = 2q + 1 biçiminde (q de asal) 'güvenli asal' üretir. Diffie-Hellman için."""
    while True:
        q = asal_uret(bit - 1)
        p = 2 * q + 1
        if miller_rabin(p):
            return p


# =============================================================================
# 3. KLASİK ŞİFRELER
# =============================================================================

TR_ALFABE = "ABCÇDEFGĞHIİJKLMNOÖPRSŞTUÜVYZ"  # 29 harf


def tr_buyuk(metin: str) -> str:
    """Türkçe'ye uygun büyük harfe çevirme (i -> İ, ı -> I)."""
    return metin.replace("i", "İ").replace("ı", "I").upper()


def sezar(metin: str, kaydirma: int, alfabe: str = TR_ALFABE) -> str:
    """Her harfi alfabede 'kaydirma' kadar ileri kaydırır. Çözmek için -kaydirma."""
    metin = tr_buyuk(metin)
    n = len(alfabe)
    return "".join(
        alfabe[(alfabe.index(c) + kaydirma) % n] if c in alfabe else c
        for c in metin
    )


def sezar_kaba_kuvvet(sifreli: str, alfabe: str = TR_ALFABE) -> list[tuple[int, str]]:
    """Anahtar uzayı sadece len(alfabe) olduğu için tüm kaydırmalar denenebilir."""
    return [(k, sezar(sifreli, -k, alfabe)) for k in range(len(alfabe))]


def vigenere(metin: str, anahtar: str, coz: bool = False, alfabe: str = TR_ALFABE) -> str:
    """
    Çok alfabeli Sezar: anahtarın her harfi farklı bir kaydırma miktarıdır.
    Alfabe dışı karakterler (boşluk, noktalama) olduğu gibi kalır ve anahtarı ilerletmez.
    """
    metin, anahtar = tr_buyuk(metin), tr_buyuk(anahtar)
    kaymalar = [alfabe.index(c) for c in anahtar if c in alfabe]
    if not kaymalar:
        raise ValueError("Anahtar en az bir alfabe harfi içermeli")
    isaret = -1 if coz else 1
    n = len(alfabe)
    sonuc, j = [], 0
    for c in metin:
        if c in alfabe:
            k = kaymalar[j % len(kaymalar)]
            sonuc.append(alfabe[(alfabe.index(c) + isaret * k) % n])
            j += 1
        else:
            sonuc.append(c)
    return "".join(sonuc)


def xor_sifrele(veri: bytes, anahtar: bytes) -> bytes:
    """
    Bayt bayt XOR. XOR kendi tersi olduğu için aynı fonksiyon çözer de:
    (m ^ k) ^ k = m.  Anahtar kısaysa tekrarlanır (bu durumda güvensizdir!).
    """
    return bytes(b ^ anahtar[i % len(anahtar)] for i, b in enumerate(veri))


def otp_anahtar(uzunluk: int) -> bytes:
    """
    Tek kullanımlık şerit (One-Time Pad) anahtarı: mesaj kadar uzun, gerçekten
    rastgele ve bir kez kullanılırsa bilgi-teorik olarak kırılamaz (Shannon).
    """
    return secrets.token_bytes(uzunluk)


# =============================================================================
# 4. AÇIK ANAHTARLI KRİPTOGRAFİ
# =============================================================================

def rsa_anahtar_uret(bit: int = 1024, e: int = 65537) -> tuple[dict, dict]:
    """
    RSA anahtar üretimi:
      1) İki büyük asal p, q seç
      2) n = p*q,  phi(n) = (p-1)(q-1)
      3) ebob(e, phi) = 1 olan e seç (genelde 65537)
      4) d = e^-1 mod phi   <-- genişletilmiş Öklid burada devreye girer
    Açık anahtar (n, e), gizli anahtar (n, d).
    """
    while True:
        p = asal_uret(bit // 2)
        q = asal_uret(bit - bit // 2)
        if p == q:
            continue
        phi = (p - 1) * (q - 1)
        if ebob(e, phi) == 1:
            break
    n = p * q
    d = moduler_ters(e, phi)
    acik = {"n": n, "e": e}
    gizli = {
        "n": n, "d": d, "p": p, "q": q,
        # CRT ile hızlı çözme için önceden hesaplanan değerler
        "dp": d % (p - 1), "dq": d % (q - 1), "q_ters": moduler_ters(q, p),
    }
    return acik, gizli


def rsa_sifrele_sayi(m: int, acik: dict) -> int:
    """c = m^e mod n"""
    if not 0 <= m < acik["n"]:
        raise ValueError("Mesaj 0 <= m < n aralığında olmalı")
    return hizli_us(m, acik["e"], acik["n"])


def rsa_coz_sayi(c: int, gizli: dict) -> int:
    """m = c^d mod n"""
    return hizli_us(c, gizli["d"], gizli["n"])


def rsa_coz_crt(c: int, gizli: dict) -> int:
    """
    Çin kalan teoremiyle ~4 kat hızlı çözme:
      m1 = c^dp mod p,  m2 = c^dq mod q
      h  = q_ters * (m1 - m2) mod p
      m  = m2 + h*q
    """
    p, q = gizli["p"], gizli["q"]
    m1 = hizli_us(c, gizli["dp"], p)
    m2 = hizli_us(c, gizli["dq"], q)
    h = gizli["q_ters"] * (m1 - m2) % p
    return m2 + h * q


def metin_to_sayi(metin: str) -> int:
    return int.from_bytes(metin.encode("utf-8"), "big")


def sayi_to_metin(sayi: int) -> str:
    return sayi.to_bytes((sayi.bit_length() + 7) // 8, "big").decode("utf-8")


def rsa_sifrele_metin(metin: str, acik: dict) -> int:
    return rsa_sifrele_sayi(metin_to_sayi(metin), acik)


def rsa_coz_metin(c: int, gizli: dict) -> str:
    return sayi_to_metin(rsa_coz_crt(c, gizli))


def _ozet_sayi(mesaj: str, n: int) -> int:
    return int.from_bytes(hashlib.sha256(mesaj.encode("utf-8")).digest(), "big") % n


def rsa_imzala(mesaj: str, gizli: dict) -> int:
    """İmza: s = H(m)^d mod n  (sadece gizli anahtar sahibi üretebilir)."""
    return hizli_us(_ozet_sayi(mesaj, gizli["n"]), gizli["d"], gizli["n"])


def rsa_dogrula(mesaj: str, imza: int, acik: dict) -> bool:
    """Doğrulama: s^e mod n == H(m)  (herkes açık anahtarla kontrol edebilir)."""
    return hizli_us(imza, acik["e"], acik["n"]) == _ozet_sayi(mesaj, acik["n"])


def rsa_kir(n: int, e: int) -> int:
    """
    n küçükse çarpanlara ayırarak gizli anahtarı bulur. RSA'nın güvenliği
    tamamen 'büyük n'yi çarpanlarına ayırmanın zor olmasına' dayanır.
    """
    carpanlar = asal_carpanlar(n)
    p, q = list(carpanlar)[0], n // list(carpanlar)[0]
    return moduler_ters(e, (p - 1) * (q - 1))


def diffie_hellman_demo(bit: int = 128) -> None:
    """
    Güvensiz kanal üzerinden ortak gizli anahtar oluşturma.
    Herkese açık: p (güvenli asal), g.  Ali gizli a seçer, Ayşe gizli b seçer.
      A = g^a mod p,  B = g^b mod p  (açıkça gönderilir)
      Ortak sır: B^a = A^b = g^(ab) mod p
    Dinleyen A, B, g, p'yi görür ama a'yı bulmak için ayrık logaritma çözmesi gerekir.
    """
    p = guvenli_asal_uret(bit)
    g = 4  # güvenli asalda 4 = 2^2, asal mertebeli (q) alt grubu üretir
    a = 2 + secrets.randbelow(p - 3)
    b = 2 + secrets.randbelow(p - 3)
    A = hizli_us(g, a, p)
    B = hizli_us(g, b, p)
    s_ali = hizli_us(B, a, p)
    s_ayse = hizli_us(A, b, p)
    print(f"  p = {p}")
    print(f"  g = {g}")
    print(f"  Ali  -> A = g^a mod p = {A}")
    print(f"  Ayşe -> B = g^b mod p = {B}")
    print(f"  Ali'nin hesapladığı sır  : {s_ali}")
    print(f"  Ayşe'nin hesapladığı sır : {s_ayse}")
    print(f"  Eşit mi? {s_ali == s_ayse}")


# =============================================================================
# 5. BİLGİ TEORİSİ VE KODLAMA
# =============================================================================

def shannon_entropisi(veri) -> float:
    """
    H = -Σ p(x) * log2 p(x)   (sembol başına bit)
    Verinin ortalama 'sürpriz' miktarı; kayıpsız sıkıştırmanın alt sınırıdır.
    """
    if not veri:
        return 0.0
    n = len(veri)
    # p * log2(1/p) yazımı, -p*log2(p) ile aynıdır ama "-0.0" üretmez
    return sum((c / n) * math.log2(n / c) for c in Counter(veri).values())


def huffman_kodla(metin: str) -> tuple[dict[str, str], str]:
    """
    Huffman: sık geçen sembole kısa, nadir sembole uzun kod verir (önek-serbest).
    En düşük frekanslı iki düğüm tekrar tekrar birleştirilerek ağaç kurulur.
    Döndürür: (kod tablosu, kodlanmış bit dizisi)
    """
    if not metin:
        return {}, ""
    frek = Counter(metin)
    if len(frek) == 1:
        kodlar = {next(iter(frek)): "0"}
    else:
        # (frekans, eşitlik bozucu sayaç, {sembol: kod})
        yigin = [(f, i, {s: ""}) for i, (s, f) in enumerate(frek.items())]
        heapq.heapify(yigin)
        sayac = len(yigin)
        while len(yigin) > 1:
            f1, _, sol = heapq.heappop(yigin)
            f2, _, sag = heapq.heappop(yigin)
            birlesik = {s: "0" + k for s, k in sol.items()}
            birlesik.update({s: "1" + k for s, k in sag.items()})
            heapq.heappush(yigin, (f1 + f2, sayac, birlesik))
            sayac += 1
        kodlar = yigin[0][2]
    return kodlar, "".join(kodlar[c] for c in metin)


def huffman_coz(bitler: str, kodlar: dict[str, str]) -> str:
    """Önek-serbest olduğu için bitleri soldan okuyup eşleşince sembolü yazarız."""
    ters = {k: s for s, k in kodlar.items()}
    sonuc, tampon = [], ""
    for b in bitler:
        tampon += b
        if tampon in ters:
            sonuc.append(ters[tampon])
            tampon = ""
    return "".join(sonuc)


B64_ALFABE = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"


def base64_kodla(veri: bytes) -> str:
    """Her 3 bayt (24 bit) -> 4 adet 6-bitlik karakter. Eksikler '=' ile doldurulur."""
    sonuc = []
    for i in range(0, len(veri), 3):
        blok = veri[i:i + 3]
        eksik = 3 - len(blok)
        sayi = int.from_bytes(blok + b"\x00" * eksik, "big")
        karakterler = [B64_ALFABE[(sayi >> (18 - 6 * j)) & 0x3F] for j in range(4)]
        if eksik:
            karakterler[-eksik:] = "=" * eksik
        sonuc.extend(karakterler)
    return "".join(sonuc)


def base64_coz(metin: str) -> bytes:
    sonuc = bytearray()
    for i in range(0, len(metin), 4):
        blok = metin[i:i + 4]
        eksik = blok.count("=")
        sayi = 0
        for c in blok.rstrip("="):
            sayi = (sayi << 6) | B64_ALFABE.index(c)
        sayi <<= 6 * eksik
        sonuc.extend(sayi.to_bytes(3, "big")[:3 - eksik])
    return bytes(sonuc)


# =============================================================================
# 6. HATA TESPİTİ VE DÜZELTME
# =============================================================================

def parite_biti(bitler: list[int]) -> int:
    """Çift parite: toplam 1 sayısını çift yapan bit. Tek bit hatasını TESPİT eder."""
    return sum(bitler) % 2


def hamming74_kodla(d: list[int]) -> list[int]:
    """
    4 veri biti -> 7 bitlik kod. Parite bitleri 1, 2, 4. pozisyonlarda.
    Her parite biti, pozisyon numarasının ikili gösteriminde o biti içeren
    pozisyonları kontrol eder. Tek bit hatasını DÜZELTEBİLİR.
    """
    d1, d2, d3, d4 = d
    p1 = d1 ^ d2 ^ d4   # pozisyon 1,3,5,7
    p2 = d1 ^ d3 ^ d4   # pozisyon 2,3,6,7
    p3 = d2 ^ d3 ^ d4   # pozisyon 4,5,6,7
    return [p1, p2, d1, p3, d2, d3, d4]


def hamming74_coz(k: list[int]) -> tuple[list[int], int]:
    """
    Sendrom (s3 s2 s1) ikili olarak hatalı bitin pozisyonunu verir (0 = hata yok).
    Döndürür: (düzeltilmiş 4 veri biti, hata pozisyonu)
    """
    k = list(k)
    s1 = k[0] ^ k[2] ^ k[4] ^ k[6]
    s2 = k[1] ^ k[2] ^ k[5] ^ k[6]
    s3 = k[3] ^ k[4] ^ k[5] ^ k[6]
    hata = s1 + 2 * s2 + 4 * s3
    if hata:
        k[hata - 1] ^= 1
    return [k[2], k[4], k[5], k[6]], hata


def crc8(veri: bytes, polinom: int = 0x07) -> int:
    """
    CRC-8 (polinom x^8 + x^2 + x + 1 = 0x07). Veriyi GF(2) üzerinde polinomla
    bölüp kalanı alır; patlama (burst) hatalarını yakalamada çok iyidir.
    """
    crc = 0
    for b in veri:
        crc ^= b
        for _ in range(8):
            crc = ((crc << 1) ^ polinom) & 0xFF if crc & 0x80 else (crc << 1) & 0xFF
    return crc


def luhn_gecerli_mi(numara: str) -> bool:
    """
    Kredi kartı numaralarındaki kontrol hanesi. Sağdan itibaren her ikinci
    hane 2 ile çarpılır (9'dan büyükse 9 çıkarılır), toplam 10'a bölünmeli.
    """
    haneler = [int(c) for c in numara if c.isdigit()]
    toplam = 0
    for i, h in enumerate(reversed(haneler)):
        if i % 2 == 1:
            h *= 2
            if h > 9:
                h -= 9
        toplam += h
    return toplam % 10 == 0


# =============================================================================
# 7. ÖZET (HASH) FONKSİYONLARI
# =============================================================================

def djb2(metin: str) -> int:
    """Basit, kriptografik OLMAYAN özet: h = h*33 + c. Hash tablolarında kullanılır."""
    h = 5381
    for b in metin.encode("utf-8"):
        h = (h * 33 + b) & 0xFFFFFFFF
    return h


def cig_etkisi(m1: str, m2: str) -> int:
    """
    İyi bir kriptografik özet fonksiyonunda girdideki küçük değişiklik
    çıktı bitlerinin ~%50'sini değiştirir. Farklı bit sayısını döndürür.
    """
    h1 = int.from_bytes(hashlib.sha256(m1.encode()).digest(), "big")
    h2 = int.from_bytes(hashlib.sha256(m2.encode()).digest(), "big")
    return bin(h1 ^ h2).count("1")


# =============================================================================
# DEMO
# =============================================================================

def baslik(metin: str) -> None:
    print("\n" + "=" * 70)
    print(f" {metin}")
    print("=" * 70)


def demo() -> None:
    baslik("1. SAYI TEORİSİ")
    print(f"ebob(240, 46) = {ebob(240, 46)},  ekok(4, 6) = {ekok(4, 6)}")
    print("\nGenişletilmiş Öklid (240, 46) adım adım:")
    genisletilmis_oklid_tablo(240, 46)
    print(f"\nÖzyinelemeli sürüm: {genisletilmis_oklid_ozyinelemeli(240, 46)}")
    print(f"17'nin mod 3120'deki tersi = {moduler_ters(17, 3120)}  "
          f"(kontrol: 17*2753 mod 3120 = {17 * 2753 % 3120})")
    print(f"hizli_us(7, 560, 561) = {hizli_us(7, 560, 561)}  (pow ile: {pow(7, 560, 561)})")
    print(f"360'ın asal çarpanları: {asal_carpanlar(360)}")
    print(f"phi(36) = {euler_phi(36)}")
    x = cin_kalan_teoremi([2, 3, 2], [3, 5, 7])
    print(f"x≡2 (mod 3), x≡3 (mod 5), x≡2 (mod 7)  =>  x = {x}")

    baslik("2. ASALLIK")
    print(f"50'ye kadar asallar: {eratosthenes(50)}")
    print(f"561 (Carmichael sayısı) asal mı? deneme: {asal_mi_deneme(561)}, "
          f"Miller-Rabin: {miller_rabin(561)}")
    print(f"2^61 - 1 asal mı? {miller_rabin(2**61 - 1)}")
    print(f"Rastgele 64 bitlik asal: {asal_uret(64)}")

    baslik("3. KLASİK ŞİFRELER")
    acik_metin = "Gizli buluşma yarın saat üçte"
    s = sezar(acik_metin, 3)
    print(f"Sezar(+3)   : {s}")
    print(f"Çözülmüş    : {sezar(s, -3)}")
    print("Kaba kuvvet (ilk 5 deneme):")
    for k, aday in sezar_kaba_kuvvet(s)[:5]:
        print(f"  k={k:>2}: {aday}")
    v = vigenere(acik_metin, "ANAHTAR")
    print(f"Vigenère    : {v}")
    print(f"Çözülmüş    : {vigenere(v, 'ANAHTAR', coz=True)}")
    mesaj = "Merhaba Dünya".encode("utf-8")
    anahtar = otp_anahtar(len(mesaj))
    sifreli = xor_sifrele(mesaj, anahtar)
    print(f"OTP anahtar : {anahtar.hex()}")
    print(f"OTP şifreli : {sifreli.hex()}")
    print(f"OTP çözülmüş: {xor_sifrele(sifreli, anahtar).decode('utf-8')}")

    baslik("4a. RSA: küçük sayılarla elle örnek")
    p, q, e = 61, 53, 17
    n, phi = p * q, (p - 1) * (q - 1)
    d = moduler_ters(e, phi)
    print(f"p={p}, q={q}, n={n}, phi={phi}, e={e}")
    print(f"d = e^-1 mod phi = {d}   (genişletilmiş Öklid ile)")
    m = 65
    c = hizli_us(m, e, n)
    print(f"m={m}  ->  c = m^e mod n = {c}  ->  c^d mod n = {hizli_us(c, d, n)}")
    print(f"Saldırgan n={n}'i çarpanlarına ayırırsa d'yi bulur: d = {rsa_kir(n, e)}")

    baslik("4b. RSA: 1024 bitlik gerçekçi anahtar")
    acik, gizli = rsa_anahtar_uret(1024)
    print(f"n ({acik['n'].bit_length()} bit) = {str(acik['n'])[:50]}...")
    print(f"e = {acik['e']}")
    print(f"d = {str(gizli['d'])[:50]}...")
    mesaj_metin = "RSA ile şifrelenmiş gizli mesaj"
    c = rsa_sifrele_metin(mesaj_metin, acik)
    print(f"Şifreli     : {str(c)[:50]}...")
    print(f"Çözülmüş    : {rsa_coz_metin(c, gizli)}")
    print(f"Normal çözme ile CRT aynı mı? {rsa_coz_sayi(c, gizli) == rsa_coz_crt(c, gizli)}")
    imza = rsa_imzala("Bu sözleşmeyi onaylıyorum", gizli)
    print(f"İmza doğru mesajla : {rsa_dogrula('Bu sözleşmeyi onaylıyorum', imza, acik)}")
    print(f"İmza değişik mesaj : {rsa_dogrula('Bu sözleşmeyi onaylamıyorum', imza, acik)}")
    # Ders kitabı RSA'nın zayıflığı: çarpımsal homomorfizm
    m1, m2 = 6, 7
    c_carpim = rsa_sifrele_sayi(m1, acik) * rsa_sifrele_sayi(m2, acik) % acik["n"]
    print(f"Homomorfizm: E({m1})*E({m2}) çözülünce = {rsa_coz_sayi(c_carpim, gizli)}  "
          f"(padding olmadan şifreli metin değiştirilebilir!)")

    baslik("4c. DIFFIE-HELLMAN anahtar değişimi")
    diffie_hellman_demo(128)

    baslik("5. BİLGİ TEORİSİ VE KODLAMA")
    for ornek in ["aaaaaaaa", "abababab", "abcdefgh", "bilgi işleme ve kriptografi"]:
        print(f"Entropi({ornek!r:32}) = {shannon_entropisi(ornek):.3f} bit/sembol")
    metin = "bilgi işleme ve kriptografi"
    kodlar, bitler = huffman_kodla(metin)
    print("\nHuffman kodları:")
    for sembol, kod in sorted(kodlar.items(), key=lambda t: (len(t[1]), t[1])):
        print(f"  {sembol!r}: {kod}")
    ortalama = len(bitler) / len(metin)
    print(f"Orijinal: {len(metin) * 8} bit (8 bit/karakter) -> Huffman: {len(bitler)} bit "
          f"({ortalama:.3f} bit/karakter, entropi alt sınırı {shannon_entropisi(metin):.3f})")
    print(f"Çözülmüş: {huffman_coz(bitler, kodlar)!r}")
    veri = "Kriptografi".encode("utf-8")
    print(f"\nBase64 (bizim)  : {base64_kodla(veri)}")
    print(f"Base64 (stdlib) : {base64.b64encode(veri).decode()}")
    print(f"Base64 çözülmüş : {base64_coz(base64_kodla(veri)).decode('utf-8')}")

    baslik("6. HATA TESPİTİ VE DÜZELTME")
    bitler4 = [1, 0, 1, 1]
    print(f"Parite biti {bitler4} -> {parite_biti(bitler4)}")
    kod = hamming74_kodla(bitler4)
    print(f"Hamming(7,4) kodla {bitler4} -> {kod}")
    bozuk = kod.copy()
    bozuk[4] ^= 1  # 5. bit kanalda bozuldu
    print(f"Kanalda 5. bit bozuldu   -> {bozuk}")
    duzeltilmis, poz = hamming74_coz(bozuk)
    print(f"Sendrom hata pozisyonu: {poz}, düzeltilmiş veri: {duzeltilmis}")
    print(f"CRC-8('123456789') = 0x{crc8(b'123456789'):02X}")
    print(f"CRC-8('123456780') = 0x{crc8(b'123456780'):02X}  (tek hane değişti)")
    print(f"Luhn '4539 1488 0343 6467' geçerli mi? {luhn_gecerli_mi('4539 1488 0343 6467')}")
    print(f"Luhn '4539 1488 0343 6468' geçerli mi? {luhn_gecerli_mi('4539 1488 0343 6468')}")

    baslik("7. ÖZET (HASH) FONKSİYONLARI")
    print(f"djb2('merhaba') = {djb2('merhaba')}")
    print(f"SHA-256('merhaba') = {hashlib.sha256(b'merhaba').hexdigest()}")
    print(f"SHA-256('merhabA') = {hashlib.sha256(b'merhabA').hexdigest()}")
    print(f"Çığ etkisi: 'merhaba' vs 'merhabA' -> 256 bitin {cig_etkisi('merhaba', 'merhabA')} tanesi farklı")


# =============================================================================
# TESTLER
# =============================================================================

def testler() -> None:
    # Sayı teorisi
    assert ebob(240, 46) == 2 and ebob(17, 5) == 1 and ebob(0, 9) == 9
    for a, b in [(240, 46), (17, 3120), (99, 78), (1, 1), (1071, 462)]:
        g, x, y = genisletilmis_oklid(a, b)
        assert g == ebob(a, b) and a * x + b * y == g
        assert genisletilmis_oklid_ozyinelemeli(a, b)[0] == g
        g2, x2, y2 = genisletilmis_oklid_ozyinelemeli(a, b)
        assert a * x2 + b * y2 == g2
    assert moduler_ters(17, 3120) == 2753
    assert moduler_ters(3, 11) == 4
    try:
        moduler_ters(6, 9)
        raise AssertionError("tersi olmamalıydı")
    except ValueError:
        pass
    for t, u, m in [(7, 560, 561), (2, 10, 1000), (5, 0, 7), (3, 200, 1), (123456789, 987654321, 10**9 + 7)]:
        assert hizli_us(t, u, m) == pow(t, u, m)
    assert asal_carpanlar(360) == {2: 3, 3: 2, 5: 1}
    assert euler_phi(36) == 12 and euler_phi(13) == 12 and euler_phi(1) == 1
    assert cin_kalan_teoremi([2, 3, 2], [3, 5, 7]) == 23

    # Asallık
    assert eratosthenes(30) == [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]
    for n in range(2000):
        assert miller_rabin(n) == asal_mi_deneme(n), n
    assert not miller_rabin(561) and not miller_rabin(41041)  # Carmichael
    assert miller_rabin(2**61 - 1) and miller_rabin(2**127 - 1)
    p = asal_uret(128)
    assert p.bit_length() == 128 and miller_rabin(p)

    # Klasik
    assert sezar("ABC", 1) == "BCÇ"
    assert sezar(sezar("Şifreli Çağrı", 7), -7) == tr_buyuk("Şifreli Çağrı")
    v = vigenere("Merhaba Dünya", "KEY")
    assert vigenere(v, "KEY", coz=True) == tr_buyuk("Merhaba Dünya")
    m = b"gizli veri"
    k = otp_anahtar(len(m))
    assert xor_sifrele(xor_sifrele(m, k), k) == m

    # RSA
    acik, gizli = rsa_anahtar_uret(512)
    assert acik["e"] * gizli["d"] % ((gizli["p"] - 1) * (gizli["q"] - 1)) == 1
    for msg in [0, 1, 42, 2**200 + 7]:
        c = rsa_sifrele_sayi(msg, acik)
        assert rsa_coz_sayi(c, gizli) == msg == rsa_coz_crt(c, gizli)
    assert rsa_coz_metin(rsa_sifrele_metin("Türkçe ğüşiöç", acik), gizli) == "Türkçe ğüşiöç"
    s = rsa_imzala("mesaj", gizli)
    assert rsa_dogrula("mesaj", s, acik) and not rsa_dogrula("mesaj!", s, acik)
    assert rsa_kir(3233, 17) == 2753

    # Bilgi teorisi
    assert shannon_entropisi("aaaa") == 0.0
    assert abs(shannon_entropisi("abcd") - 2.0) < 1e-9
    for t in ["", "a", "aaaa", "abracadabra", "bilgi işleme ve kriptografi"]:
        kodlar, bitler = huffman_kodla(t)
        assert huffman_coz(bitler, kodlar) == t
    for veri in [b"", b"a", b"ab", b"abc", b"abcd", "Kriptografi ğ".encode(), bytes(range(256))]:
        assert base64_kodla(veri) == base64.b64encode(veri).decode()
        assert base64_coz(base64_kodla(veri)) == veri

    # Hata kontrol: Hamming her 4-bit veri ve her tek bit hatası için
    for sayi in range(16):
        d = [(sayi >> i) & 1 for i in range(4)]
        kod = hamming74_kodla(d)
        assert hamming74_coz(kod) == (d, 0)
        for i in range(7):
            bozuk = kod.copy()
            bozuk[i] ^= 1
            assert hamming74_coz(bozuk) == (d, i + 1)
    assert crc8(b"123456789") == 0xF4  # CRC-8/SMBUS standart kontrol değeri
    assert luhn_gecerli_mi("79927398713") and not luhn_gecerli_mi("79927398710")

    # Hash
    assert djb2("") == 5381
    assert cig_etkisi("a", "a") == 0

    print("Tüm testler geçti ✔")


if __name__ == "__main__":
    # Windows konsolunda Türkçe karakterler için
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if "--test" in sys.argv:
        testler()
    else:
        testler()
        demo()
