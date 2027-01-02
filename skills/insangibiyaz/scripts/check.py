#!/usr/bin/env python3
"""check.py: insangibiyaz / soundlikehuman-humanizer için koruma ve iz denetimi. Metni değiştirmez.
Compares the original with the rewrite and prints warnings. It never edits the text.

kontrol <asıl> <yeni>      check <original> <rewrite>      (aynı komut / same command)
skill <asıl> <yeni>        ikisi de aynı /tmp/insangibiyaz.* klasöründe olmalı / both in one such folder (skill bunu kullanır / used by the skill)
Çıktı / output: TAMAM = no errors · UYARI = warning, read it · HATA = error, fix it
Çıkış / exit code: 0 HATA yok / no error · 1 HATA var / error found · 2 hatalı çağrı / bad call

Kalıplar blader/humanizer, YusufGUNEL/humanizer-tr ve kenosdota/humanizer-tr'den; birim, özel ad ve
gündelik kelime denetimi tahiryildiz/insanca'dan uyarlandı (hepsi MIT). "çeviri kalıbı" ve "anlamı bozan
çeviri" kalıpları Metinoskop'a dayanır (Ayberk Demirkanat, CC BY 4.0, değiştirildi).
Kaynaklar ve lisanslar / sources and licenses: THIRD_PARTY_NOTICES.md
"""
import re
import sys
from collections import Counter
from pathlib import Path

_BAG = re.compile(r"https?://[^\s)>\]]+|[\w.+-]+@[\w-]+\.[\w.-]*\w")
_SAYI = re.compile(r"\d+(?:[.,:]\d+)*")
_EKSI = re.compile(r"(?:(?:^|[^\w.,%)\]$€£₺'’/-])[$€£₺%]?[-−–]|\b(?:eksi|m[iı]nus|negat[iı]ve)\s+)[$€£₺%]?\Z")   # sayının hemen önü; "5-10" eksi değildir
_BINLIK = re.compile(r"[1-9]\d{0,2}[.,]\d{3}")      # 1.250: bin iki yüz elli ya da 1,25
_ALINTI = re.compile(r"[“\"]([^”\"\n]{1,})[”\"]")
_GIZLI = re.compile("[\u200b-\u200f\u2060-\u206f\ufeff\u00ad\u034f\u061c\u180e\u115f\u1160\u3164\uffa0\u202a-\u202e\ufff9-\ufffb\U000e0000-\U000e007f\U000e0100-\U000e01ef]")
_TIRE = re.compile(r"(?<=\S)[ ]*—[ ]*(?=\S)|\s–\s|\s--\s")
_MEKTEDIR = re.compile(r"\b\w+m[ea]kt[ea](?:d[ıi]r(?:l[ae]r)?|y[ıi]z)\b", re.I)
_IZLER = [
    (r"\bsadece\b[^.?!\n]{1,60}\bdeğil\b|\bnot (?:just|only|merely)\b", "sahte karşıtlık olabilir"),
    (r"\b(?:unutmayın|unutulmamalıdır|şunu belirtmek)\b|\bhere['’]s the thing\b", "hazırlık ya da öğüt cümlesi"),
    (r"\b(?:tarafından)\b", "tarafından"),
    (r"(?:iyileşme|artış|azalma|düşüş)\w*\s+elde\s+ed|\w+\s+adresl[ei]|(?:artış|düşüş|hata|gecikme)\w*\s+deneyiml", "çeviri kalıbı"),
    (r"[dt][ıiuü]ğ[ıiuü]n[ıiuü]\s+(?:öner(?:mektedir|iyor)|tartış(?:maktadır|ıyor))", "anlamı bozan çeviri olabilir"),
    (r"\b(?:öneme|deneyime|performansa|yapıya|özelliğe) sahip", "sahip olmak yığılması"),
    (r"\b(?:harika (?:bir )?soru|umarım yardımcı|great question|hope this helps)", "sohbet kalıntısı"),
]


# Kesinlik derecesi taşıyan sözler: asılda olup yenide hiç kalmayan uyarılır.
_KESINLIK = {
    "-ebilir": r"\w+[ea]bil\w*|\bolası\b|\bmümkün\b|\bmay\b|\bmight\b|\bcould\b",
    "bazı/çoğu": r"\bbaz[ıi]\w*|\bçoğu\w*|\bgenellikle\b|\bsome\b|\bmost\b",
    "yaklaşık": r"\byaklaşık\b|\babout\b|\bapproximately\b|\broughly\b",
    "henüz": r"\bhenüz\b|\byet\b",
}


_BIRIM = re.compile(r"(\d+(?:[.,]\d+)*)\s*(milisaniye|saniye|dakika|saat|gün|hafta|ay(?!r|n[ıi]|na|ak)|yıl|kişi|adet|bin|milyon|milyar|thousand|million|billion"
                    r"|(?:kilo|mili)gram|gram(?!er)|(?:mili|santi)?litre|(?:kilo|santi|mili)?metre(?!kare|küp)"
                    r"|seconds?|minutes?|hours?|days?|weeks?|months?|years?|(?:kg|mg|gr?|ml|cl|lt?|km|cm|mm|m|kb|mb|gb|tb|ms)(?![a-zçğıöşü]))", re.I)
# Para birimi sayının önünde de ("$4"), "milyon"dan sonra da ("3 milyon lira") gelebilir.
_PARA_ADI = r"(?:[$€£₺]|euros?|avro|dolar|dollars?|lira|sterlin|tl(?![a-zçğıöşü])|(?-i:USD|EUR|GBP|CHF|TRY)(?![A-Za-z]))"
_PARA = re.compile(rf"(\d+(?:[.,]\d+)*)\s*(?:(?:bin|milyon|milyar|thousand|million|billion)\s+)?({_PARA_ADI})", re.I)
_PARA_ONDE = re.compile(r"([$€£₺]|(?-i:\b(?:USD|EUR|GBP|CHF|TRY)))\s?(\d+(?:[.,]\d+)*)", re.I)
_AYNI_BIRIM = {"$": "usd", "dolar": "usd", "dollar": "usd", "€": "eur", "euro": "eur", "avro": "eur", "£": "gbp", "sterlin": "gbp",
               "₺": "tl", "lira": "tl", "try": "tl", "milisaniye": "ms", "gr": "g", "gram": "g", "kilogram": "kg",
               "miligram": "mg", "lt": "l", "litre": "l", "santilitre": "cl", "mililitre": "ml", "metre": "m",
               "kilometre": "km", "santimetre": "cm", "milimetre": "mm"}
_KOD = re.compile(r"`[^`\n]+`")
_BLOK = re.compile(r"(?s)```.*?```")
# Sayıya gelen bulunma/ayrılma eki okunuşa uyar: 2026'da (altı), 4'te (dört). Fikir: insanca (MIT); kod bizim.
_EK = re.compile(r"(?<![\w.,:/-])(\d+)['’]([dt][ae])(?=(?:n|ki|ydi|dir)?\b)")
_BIRLER = ["", "bir", "iki", "üç", "dört", "beş", "altı", "yedi", "sekiz", "dokuz"]
_ONLAR = ["", "on", "yirmi", "otuz", "kırk", "elli", "altmış", "yetmiş", "seksen", "doksan"]
# Zorunluluk sayılır: "Alarm çalışmalı" → "çalışabilir" olursa sayı düşer.
_ZORUNLU = re.compile(r"\b(?!(?:temel|ihtimal|ihmal|normal|minimal|maksimal|optimal|formal|kemal|cemal)[ıi])\w{2,}m[ea]l[ıi](?:d[ıi]r(?:l[ae]r)?|y[ıi][mz]|s[ıi]n(?:[ıi]z)?|l[ae]r|y(?:d[ıi]|m[ıi]ş)\w*)?\b|\bzorunda\w*|\bzorunlu\w*"
                      r"|\bgerek(?:iyor|ir|mektedir|li)\w*|\bmust\b|\bshall\b")
_OZELAD = re.compile(r"(?<=[^\s.!?:…\"“”\n—–-] )[A-ZÇĞİÖŞÜ][a-zçğıöşü]{2,}")
_YUKSELT = [("sadece", "yalnızca"), ("lazım", "gerek"), ("sene", "yıl"), ("mesela", "örneğin"), ("beraber", "birlikte")]


def _birimler(metin):
    ciftler = _BIRIM.findall(metin) + _PARA.findall(metin) + [(s, b) for b, s in _PARA_ONDE.findall(metin)]
    return {(_sade(s), _birim_adi(b)) for s, b in ciftler}


def _birim_adi(b):
    """hours = hour, TL = lira = ₺. "ms" çoğul değildir: m ile karışmaz."""
    b = _kucuk(b)
    if len(b) > 2 and b.endswith("s"):
        b = b[:-1]
    return _AYNI_BIRIM.get(b, b)


def _say(kelime, metin):
    return len(re.findall(rf"\b{kelime}", _kucuk(metin)))


def _kucuk(s):
    return s.replace("İ", "i").replace("I", "ı").lower()


def _baglar(metin):
    """Bağlantı ve adresler; cümle sonu noktalaması adrese sayılmaz."""
    return {b.rstrip(".,;:!?'’") for b in _BAG.findall(metin)}


def _son_sozcuk(n):
    """Sayı okununca son duyulan sözcük: 2026 -> altı, 2000 -> bin."""
    if n % 10:
        return _BIRLER[n % 10]
    if n % 100:
        return _ONLAR[n % 100 // 10]
    if n == 0:
        return "sıfır"
    if n % 1000:
        return "yüz"
    return "bin" if n % 10**6 else "milyon" if n % 10**9 else "milyar"


def _ek_hatalari(metin):
    bulunan = []
    for m in _EK.finditer(metin):
        sozcuk = _son_sozcuk(int(m.group(1)))
        unlu = "e" if [c for c in sozcuk if c in "aeıioöuü"][-1] in "eiöü" else "a"
        dogru = ("t" if sozcuk[-1] in "fstkçşhp" else "d") + unlu
        if m.group(2) != dogru:
            bulunan.append(f"{m.group()} → {m.group(1)}'{dogru}")
    return bulunan


def _ad_var(ad, havuz):
    """Ad, küçük harfli metinde bir kelimenin başında geçiyor mu? Ekler için sondan en çok 3 harf esner, 4'ün altına inmez."""
    kok = _kucuk(ad)[:max(min(len(ad), 4), len(ad) - 3)]
    return re.search(rf"\b{re.escape(kok)}", havuz) is not None


def _govde(metin):
    """Kodu, bağlantıyı ve alıntıyı çıkarır: iz ve ünlem taraması onlara girmez. Görselin "![" işareti ünlem sayılmaz."""
    metin = re.sub(r"(?s)```.*?```|`[^`\n]+`", " ", metin).replace("![", "[")
    return _ALINTI.sub(" ", _BAG.sub(" ", metin))


def _sade(s):
    """3.5 = 3,5 ve 1,234 = 1.234 (biçim farkı); 3,5 ile 35 farklıdır."""
    if re.fullmatch(r"[1-9]\d{0,2}([.,]\d{3})+", s):
        return re.sub(r"[.,]", "", s)
    bas, ayirici, son = re.match(r"(.*?)([.,:]?)(\d+)$", s).groups()
    return f"{re.sub(r'[.,]', '', bas)}.{son}" if ayirici else s


def _sayilar(metin):
    """Sayılar, eksiyse başında "-" ile. "eksi 5", "-5" ve "-$5" aynı biçimde okunur."""
    metin = _BAG.sub(" ", metin)
    return Counter(("-" if _EKSI.search(_kucuk(metin[max(0, m.start() - 20):m.start()])) else "") + _sade(m.group())
                   for m in _SAYI.finditer(metin))


def _binlikler(metin):
    return {_sade(s): s for s in _SAYI.findall(_BAG.sub(" ", metin)) if _BINLIK.fullmatch(s)}


def kontrol(asil, yeni):
    """(hatalar, uyarilar) döndürür."""
    hata, uyari = [], []
    for b in sorted(_baglar(asil) - _baglar(yeni)):
        hata.append(f"bağlantı ya da adres kayıp: {b}")
    for b in sorted(_baglar(yeni) - _baglar(asil)):
        if b not in asil:
            hata.append(f"asılda olmayan bağlantı ya da adres: {b}")
    a, y = _sayilar(asil), _sayilar(yeni)
    kayip, yabanci = a - y, set(y) - set(a)     # tekrar sayısı da önemli: "%15" ile "15 dakika"
    for s in sorted(kayip):
        ters = s[1:] if s[0] == "-" else f"-{s}"
        if (y - a)[ters]:
            hata.append(f"sayının işareti değişmiş: {s} → {ters}")
            del kayip[s]
            yabanci.discard(ters)
    if kayip:
        uyari.append(f"sayı kayıp (yazıyla mı yazıldı?): {', '.join(sorted(kayip))}")
    if yabanci:
        hata.append(f"asılda olmayan sayı: {', '.join(sorted(yabanci))}")
    once, sonra = _binlikler(asil), _binlikler(yeni)
    for s in sorted(set(once) ^ set(sonra)):
        if {s, f"-{s}"} & set(a) and {s, f"-{s}"} & set(y):
            uyari.append(f"binlik ayırıcı değişmiş, bin kat fark olabilir: {once.get(s, s)} → {sonra.get(s, s)}")
    sayilar_ayni = {s for s, _ in _birimler(asil)} & {s for s, _ in _birimler(yeni)}
    for s, b in sorted(_birimler(yeni) - _birimler(asil)):
        if s in sayilar_ayni:
            hata.append(f"birim değişmiş: {s} {b}")
    blok_a, blok_y = Counter(_BLOK.findall(asil)), Counter(_BLOK.findall(yeni))
    for ad, fark in (("kayıp ya da değişmiş", blok_a - blok_y), ("asılda olmayan", blok_y - blok_a)):
        for c in sorted(fark):
            hata.append(f"{ad} kod bloğu: {' '.join(c.split())[:60]}")
    kod_a, kod_y = set(_KOD.findall(_BLOK.sub(" ", asil))), set(_KOD.findall(_BLOK.sub(" ", yeni)))
    for c in sorted(kod_a - kod_y):
        hata.append(f"kod parçası kayıp: {c}")
    for c in sorted(kod_y - kod_a):
        if c.strip("`") not in asil:               # var olan sözü tırnağa almak yeni bilgi değildir
            hata.append(f"asılda olmayan kod parçası: {c}")
    havuz = _kucuk(asil)
    for ad in sorted(set(_OZELAD.findall(_BAG.sub(" ", yeni)))):
        if not _ad_var(ad, havuz):
            uyari.append(f"asılda olmayan özel ad: {ad}")
    for ad in sorted(set(_OZELAD.findall(_BAG.sub(" ", asil)))):
        if not _ad_var(ad, _kucuk(yeni)):
            uyari.append(f"özel ad kayıp olabilir: {ad}")
    for sade, resmi in _YUKSELT:
        if _say(sade, asil) > _say(sade, yeni) and _say(resmi, yeni) > _say(resmi, asil):
            uyari.append(f"gündelik kelime resmîleşmiş: {sade} → {resmi}")
    for q in _ALINTI.findall(asil):
        if q not in yeni:
            uyari.append(f"tırnak içi değişmiş ya da kalkmış: {q[:60]}")
    for ad, kalip in _KESINLIK.items():
        if re.search(kalip, _kucuk(asil)) and not re.search(kalip, _kucuk(yeni)):
            uyari.append(f"kesinlik derecesi değişmiş olabilir: {ad}")
    once_z, sonra_z = (len(_ZORUNLU.findall(_kucuk(_govde(m)))) for m in (asil, yeni))
    if sonra_z < once_z:
        uyari.append(f"zorunluluk ifadesi azalmış: {once_z} → {sonra_z}")
    if _GIZLI.search(yeni):
        hata.append("görünmez karakter var")
    govde = _govde(yeni)
    if "!" in govde:
        hata.append("ünlem işareti var")
    turkce = len(re.findall(r"[çğışöüÇĞİŞÖÜ]", yeni)) >= 3
    satirsiz = re.sub(r"(?m)^\s*[—–]\s*", "", govde)      # konuşma çizgisi serbest
    tire = len(_TIRE.findall(satirsiz))
    if tire and (turkce or tire >= 2):
        uyari.append(f"cümle içinde uzun tire: {tire}")
    for e in _ek_hatalari(govde):
        uyari.append(f"ek okunuşa uymuyor: {e}")
    if len(_MEKTEDIR.findall(_kucuk(govde))) >= 2:
        uyari.append(f"-mektedir yığılması: {len(_MEKTEDIR.findall(_kucuk(govde)))}")
    for kalip, ad in _IZLER:
        n = len(re.findall(kalip, _kucuk(govde)))
        if n and (ad != "tarafından" or n >= 2):
            uyari.append(f"{ad}: {n}")
    return hata, uyari


def _ayni_gecici_klasor(asil, yeni):
    """İki dosya, bağlantılar çözüldükten sonra skill'in aynı geçici klasöründe mi?"""
    try:
        a, y = Path(asil).resolve().parent, Path(yeni).resolve().parent
    except (OSError, RuntimeError):      # döngülü bağlantı
        return False
    return a == y and re.fullmatch(r"(?:/private)?/tmp/insangibiyaz\.[^/]+", str(a)) is not None


def main(argv):
    if len(argv) != 3 or argv[0] not in ("kontrol", "check", "skill"):
        print(__doc__, file=sys.stderr)
        return 2
    if argv[0] == "skill" and not _ayni_gecici_klasor(*argv[1:]):
        print("HATA: bu komut yalnız aynı /tmp/insangibiyaz.* klasöründeki iki dosyayı okur", file=sys.stderr)
        return 2
    try:
        asil, yeni = (Path(p).read_text(encoding="utf-8") for p in argv[1:])
    except (OSError, UnicodeDecodeError) as e:
        print(f"HATA: dosya okunamadı: {e}", file=sys.stderr)
        return 2
    hata, uyari = kontrol(asil, yeni)
    for u in uyari:
        print(f"UYARI: {u}")
    for h in hata:
        print(f"HATA: {h}")
    if not hata:
        print("TAMAM")
    return 1 if hata else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
