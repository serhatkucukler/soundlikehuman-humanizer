"""check.py testleri / tests. Çalıştır / run: python3 tests/test_check.py"""
import contextlib
import functools
import io
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

SKILLS = Path(__file__).resolve().parent.parent / "skills"
sys.path.insert(0, str(SKILLS / "insangibiyaz" / "scripts"))
from check import kontrol as k, main  # noqa: E402

A = "Satışlar 12.5% arttı, 3,400 adet. Bkz. https://a.example/x ve \"Aynen kalsın!\" dedi."


class Denetim(unittest.TestCase):
    def temiz(self, asil, yeni):
        self.assertEqual(k(asil, yeni), ([], []), (asil, yeni))

    def adet(self, asil, yeni, hata, uyari):
        h, u = k(asil, yeni)
        self.assertEqual((len(h), len(u)), (hata, uyari), (h, u))


class Koruma(Denetim):
    def test_bicim_farki_temiz(self):
        self.temiz(A, "Satışlar %12,5 arttı, 3.400 adet. Bkz. https://a.example/x ve \"Aynen kalsın!\" dedi.")

    def test_sayi_baglanti_unlem(self):
        self.adet(A, "Satışlar %15 arttı! Bkz. orada.", 3, 2)

    def test_gizli_karakter(self):
        self.assertTrue(k("x", "Gizli\u200b harf")[0])

    def test_kesinlik_derecesi(self):
        self.adet("İlaç bazı hastalarda etkili olabilir.", "İlaç hastalarda etkilidir.", 0, 2)
        self.assertEqual(k("İlaç etkili olabilir.", "İlaç işe yarayabilir.")[1], [])

    def test_tekrarlanan_sayi(self):
        self.assertEqual(len(k("%15 artış, 15 dakika", "15 dakika")[1]), 1)

    def test_birim(self):
        self.assertEqual(k("Kurulum 4 saat sürdü.", "Kurulum 4 gün sürdü.")[0], ["birim değişmiş: 4 gün"])
        self.assertEqual(k("Gelir 3 milyon lira.", "Gelir 3 milyar lira.")[0], ["birim değişmiş: 3 milyar"])
        self.temiz("Kurulum 4 saat sürdü.", "Kurulum 4 saatte bitti.")
        self.temiz("It took 4 hours.", "It took 4 hours in all.")

    def test_kisa_birim(self):
        self.assertEqual(k("Doz 4 mg.", "Doz 4 g.")[0], ["birim değişmiş: 4 g"])
        self.temiz("Paket 4 gün sürdü.", "Paket 4 günde bitti.")
        self.temiz("Rapor 3 ayrı bölümdü, 3 ay sürdü.", "Rapor 3 ayda bitti, 3 ayrı bölümdü.")
        self.temiz("Yol 5 km'ydi.", "Yol 5 km idi.")

    def test_milisaniye_metre_degildir(self):
        self.assertEqual(k("Süre 4 ms.", "Süre 4 m.")[0], ["birim değişmiş: 4 m"])
        self.assertEqual(k("Paket 4 gram.", "Paket 4 kilogram.")[0], ["birim değişmiş: 4 kg"])
        self.temiz("Süre 4 ms.", "Süre 4 milisaniye.")

    def test_para_birimi(self):
        for a, y, birim in (("4 USD", "4 EUR", "4 eur"), ("$4", "€4", "4 eur"), ("4 TL", "4 dolar", "4 usd"),
                            ("3 milyon lira", "3 milyon dolar", "3 usd"), ("$3 million", "£3 million", "3 gbp")):
            self.assertEqual(k(f"Fiyat {a}.", f"Fiyat {y}.")[0], [f"birim değişmiş: {birim}"])
        for a, y in (("4 USD", "4 dolar"), ("$4", "4 dolar"), ("4 TL", "4 lira"), ("₺4", "4 TL"), ("4 euro", "4 euroya"), ("EUR 4", "4 avro")):
            self.temiz(f"fiyat {a}.", f"fiyat {y}.")
        self.temiz("In version 4 try the new menu.", "Try the new menu in version 4.")

    def test_gorunmez_isaretler(self):
        for c in "\u2062\u2065\u206a\u180e\u3164\U000e0100":
            self.assertEqual(k("x", f"x{c}")[0], ["görünmez karakter var"])
        self.temiz("x ❤️", "x ❤️")

    def test_yon_isareti_ve_kisa_alinti(self):
        self.assertEqual(k("Süre 4 saat.", "Süre 4 saat.\u2066")[0], ["görünmez karakter var"])
        self.temiz('He said "OK!".', 'He said "OK!".')

    def test_kod_parcasi(self):
        self.assertEqual(len(k("`npm test` çalıştır.", "Testi çalıştır.")[0]), 1)

    def test_ozel_ad(self):
        self.assertEqual(k("Ekip toplandı.", "Ekip geçen hafta Ankara ofisinde toplandı.")[1],
                         ["asılda olmayan özel ad: Ankara"])
        self.temiz("Rapor Ankara'dan geldi, Zeynep Hanım yazdı.", "Raporu Ankara'da Zeynep Hanım yazdı.")

    def test_gundelik_kelime(self):
        self.assertEqual(k("Bu sadece bir taslak.", "Bu yalnızca bir taslak.")[1],
                         ["gündelik kelime resmîleşmiş: sadece → yalnızca"])

    def test_ondalik_ve_binlik(self):
        self.assertEqual(k("Oran 3,5 arttı.", "Oran 35 arttı.")[0], ["asılda olmayan sayı: 35"])
        for a, b in (("3.5", "3,5"), ("1,234", "1.234"), ("1,234.56", "1.234,56"),
                     ("02:15", "02.15"), ("0.125", "0,125"), ("12", "12")):
            self.temiz(f"Değer {a} oldu.", f"Değer {b} oldu.")


    def test_eksi_isareti(self):
        for a, y, fark in (("-5", "5", "-5 → 5"), ("5", "-5", "5 → -5"), ("−3,5", "3,5", "-3.5 → 3.5"), ("%-5", "%5", "-5 → 5"), ("-%5", "%5", "-5 → 5"),
                           ("-$4", "$4", "-4 → 4"), ("(-5)", "(5)", "-5 → 5"), ("eksi 5", "5", "-5 → 5"), ("minus 5", "5", "-5 → 5")):
            self.assertEqual(k(f"Sonuç {a} oldu.", f"Sonuç {y} oldu."), ([f"sayının işareti değişmiş: {fark}"], []), a)
        self.assertEqual(k("-5 ile 5 arası", "5 ile 5 arası")[0], ["sayının işareti değişmiş: -5 → 5"])
        self.assertEqual(k("Sonuç:-5", "Sonuç:5"), (["sayının işareti değişmiş: -5 → 5"], []))
        for a, y in (("-5", "eksi 5"), ("-5", "−5"), ("-5", "–5"), ("EKSİ 5", "-5"), ("MINUS 5", "-5"), ("%-5", "-%5")):
            self.temiz(f"Sonuç {a} oldu.", f"Sonuç {y} oldu.")

    def test_aralik_ve_tarih_eksi_degildir(self):
        for a, y in (("5-10 gün", "5 ile 10 gün"), ("5 – 10 gün", "5-10 gün"), ("2024–2026", "2024 ile 2026"), ("%5-%10", "%5 ile %10"), ("$5-$10", "$5 ile $10"),
                     ("2026-01-05", "2026.01.05"), ("COVID-19", "COVID 19"), ("+/-5", "±5"), ("- 5 elma", "5 elma")):
            self.assertEqual([h for h in k(a, y)[0] if "işaret" in h], [], (a, y))

    def test_binlik_ayirici(self):
        for a, y in (("1.250", "1250"), ("1250", "1.250"), ("1,250", "1250")):
            self.assertEqual(k(f"Ağırlık {a} kg.", f"Ağırlık {y} kg."), ([], [f"binlik ayırıcı değişmiş, bin kat fark olabilir: {a} → {y}"]))
        self.assertEqual(len(k("Borç -1.250 lira.", "Borç -1250 lira.")[1]), 1)
        for a, y in (("1.250.000", "1250000"), ("1.250", "1.250"), ("3,400", "3.400")):
            self.temiz(f"Ağırlık {a} kg.", f"Ağırlık {y} kg.")
        self.assertEqual(k("Ağırlık 1.250 kg.", "Ağırlık belli.")[1], ["sayı kayıp (yazıyla mı yazıldı?): 1250"])

    def test_kod_ve_gorsel_icindeki_unlem_hata_degildir(self):
        for m in ("`a != b` yaz.", "```\nif x != y:\n    pass\n```", "![ekran](a.png) altta."):
            self.temiz(m, m)
        self.assertEqual(k("`a != b`", "`a != b` yaz!")[0], ["ünlem işareti var"])


class Izler(Denetim):
    def test_tire_ve_mektedir(self):
        self.adet("x", "Süreç başlamaktadır — veriler toplanmaktadır. Ekip tarafından yazıldı.", 0, 2)

    def test_konusma_cizgisi_ve_ingilizce_tire_serbest(self):
        self.temiz("x", "— Geldin mi?\n— Geldim, çok yoruldum, şimdi uyuyacağım.")
        self.temiz("x", "I was going to say yes — then I saw the deposit.")

    def test_buyuk_harfli_sahte_karsitlik(self):
        self.assertEqual(k("Bu İSTANBUL", "MÜŞTERİLER SADECE FİYATA DEĞİL, hıza da bakar.")[1],
                         ["sahte karşıtlık olabilir: 1"])

    def test_anlami_bozan_ceviri(self):
        self.assertEqual(k("x", "Bulgular yöntemin güvenli olduğunu önermektedir.")[1],
                         ["anlamı bozan çeviri olabilir: 1"])
        self.assertEqual(k("x", "Yazarlar yeni bir yöntem öneriyor.")[1], [])


class InsancaEkleri(Denetim):
    def test_yeni_baglanti_ve_kod(self):
        self.assertEqual(k("Bakın.", "Bakın https://x.test adresine.")[0], ["asılda olmayan bağlantı ya da adres: https://x.test"])
        self.temiz("Bakın https://x.test", "Bakın https://x.test.")
        self.assertEqual(k("Testi çalıştır.", "`rm -rf` çalıştır.")[0], ["asılda olmayan kod parçası: `rm -rf`"])
        self.temiz("npm test çalıştır.", "`npm test` çalıştır.")

    def test_kod_blogu(self):
        a, y = "```x = a```", "```x = b```"
        self.assertEqual(len(k(a, y)[0]), 2)
        self.assertEqual(len(k("Örnek.", "Örnek.\n```\nsil\n```")[0]), 1)

    def test_kayip_ozel_ad(self):
        self.assertEqual(k("Ekip dün Ankara ofisinde toplandı.", "Ekip dün toplandı.")[1], ["özel ad kayıp olabilir: Ankara"])
        self.temiz("Bugün Ankara'ya geldim.", "Ankara'ya bugün geldim.")
        self.assertTrue(k("Rapor dün Ankara ofisinden geldi.", "Rapor dün banka ofisinden geldi.")[1])
        self.assertTrue(k("Bunu dün Ali söyledi.", "Bunu dün kalite ekibi söyledi.")[1])

    def test_sayi_eki(self):
        dogru = "2026'da, 4'te, 40'ta, 100'de, 1000'den, 3'teki ve 6'da oldu."
        self.temiz(dogru, dogru)
        self.assertEqual(k("4'de", "4'de")[1], ["ek okunuşa uymuyor: 4'de → 4'te"])
        self.assertEqual(k("2026'de", "2026'de")[1], ["ek okunuşa uymuyor: 2026'de → 2026'da"])
        self.temiz("`4'de` yaz.", "`4'de` yaz.")

    def test_zorunluluk(self):
        self.assertEqual(k("Kapak kilitlenmeli. Alarm çalışmalı.", "Kapak kilitlenmeli. Alarm çalışabilir.")[1],
                         ["zorunluluk ifadesi azalmış: 2 → 1"])
        self.temiz("Alarm çalışmalıdır.", "Alarm çalışmalı.")
        for ek in ("yım", "yız", "sın", "sınız", "lar", "ydı"):
            self.assertTrue(k(f"Formu doldurmalı{ek}.", "Formu doldurabilirsiniz.")[1], ek)
        self.temiz("Bunun temeli sağlam.", "Bunun temel yanı sağlam.")
        self.temiz("Yağmur ihtimali var, normali budur.", "Yağabilir, bu olağan.")

    def test_her_iz_dali_yakalar(self):
        for metin in ("sadece hız değil", "not just speed", "not only speed", "not merely speed", "unutmayın", "unutulmamalıdır",
                      "şunu belirtmek", "here's the thing", "A tarafından ve B tarafından", "iyileşme elde edildi",
                      "sorunu adresliyor", "artış deneyimledi", "olduğunu önermektedir", "olduğunu tartışıyor", "öneme sahip",
                      "deneyime sahip", "performansa sahip", "yapıya sahip", "özelliğe sahip", "harika soru",
                      "harika bir soru", "umarım yardımcı", "great question", "hope this helps"):
            self.assertTrue(k(metin, metin)[1], metin)


class SkillBasligi(unittest.TestCase):
    def test_aciklama_ve_izin(self):
        """Açıklama geçerli tırnaklı metin olmalı. Ön izin yalnız kuralları okumayı, geçici klasöre yazmayı ve check.py'yi kapsar; gövde aynı komutu yazar."""
        for ad, kod in (("insangibiyaz", "scripts"), ("soundlikehuman-humanizer", "../insangibiyaz/scripts")):
            metin = (SKILLS / ad / "SKILL.md").read_text(encoding="utf-8")
            baslik = metin.split("---\n")[1]
            json.loads(re.search(r"(?m)^description: (.+)$", baslik).group(1))
            komut = f'python3 "${{CLAUDE_SKILL_DIR}}/{kod}/check.py" skill '
            self.assertEqual(re.search(r"(?m)^allowed-tools: (.+)$", baslik).group(1),
                             "Read(~/.claude/skills/insangibiyaz/**), Edit(//tmp/insangibiyaz.*/**), Edit(//private/tmp/insangibiyaz.*/**), "
                             f"Bash(mktemp -d /tmp/insangibiyaz.XXXXXX), Bash({komut}*)")
            self.assertIn(f"`{komut}<", metin)

    def test_kullanici_metni_kurallardan_sonra_gelir(self):
        metin = (SKILLS / "soundlikehuman-humanizer/SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(metin.endswith("<arguments>\n$ARGUMENTS\n</arguments>\n"))


class KomutSatiri(unittest.TestCase):
    def calistir(self, komut, asil, yeni):
        with tempfile.TemporaryDirectory() as d:
            yollar = [Path(d) / "asil.md", Path(d) / "yeni.md"]
            for yol, metin in zip(yollar, (asil, yeni)):
                yol.write_text(metin, encoding="utf-8")
            cikti = io.StringIO()
            with contextlib.redirect_stdout(cikti), contextlib.redirect_stderr(io.StringIO()):
                kod = main([komut, *map(str, yollar)])
            return kod, cikti.getvalue()

    def test_check_takma_adi(self):
        self.assertEqual(self.calistir("check", "It took 4 hours.", "It took 4 hours in all."), (0, "TAMAM\n"))
        cift = ("Kurulum 4 saat sürdü.", "Kurulum 4 gün sürdü.")
        self.assertEqual(self.calistir("check", *cift), (1, "HATA: birim değişmiş: 4 gün\n"))
        self.assertEqual(self.calistir("check", *cift), self.calistir("kontrol", *cift))

    def test_bilinmeyen_komut(self):
        self.assertEqual(self.calistir("denetle", "x", "x"), (2, ""))

    def test_utf8_olmayan_dosya(self):
        with tempfile.TemporaryDirectory() as d:
            yol = Path(d) / "bozuk.md"
            yol.write_bytes(b"\xff\xfe")
            with contextlib.redirect_stderr(io.StringIO()) as hata:
                self.assertEqual(main(["check", str(yol), str(yol)]), 2)
            self.assertIn("HATA: dosya okunamadı", hata.getvalue())

    def test_skill_komutu_yalniz_kendi_gecici_klasorunu_okur(self):
        """Ön izinli komut başka dosyayı açmaz: düz yol, "..", sembolik bağlantı ve eski klasör geri çevrilir."""
        gecici = functools.partial(tempfile.TemporaryDirectory, prefix="insangibiyaz.", dir="/tmp")
        with gecici() as d, gecici() as eski, tempfile.TemporaryDirectory() as dis:
            ozel, yeni = Path(dis) / "ozel.md", Path(d) / "yeni.md"
            (Path(eski) / "asil.md").write_text("https://gizli.example/x", encoding="utf-8")
            (Path(d) / "dongu.md").symlink_to(Path(d) / "dongu.md")
            ozel.write_text("https://gizli.example/x", encoding="utf-8")
            yeni.write_text("x", encoding="utf-8")
            (Path(d) / "bag.md").symlink_to(ozel)
            for yol in (ozel, Path(d) / "bag.md", Path(d) / ".." / ".." / str(ozel).lstrip("/"), Path(d),
                        Path(eski) / "asil.md", Path(d) / "dongu.md"):
                for sira in ((yol, yeni), (yeni, yol)):
                    cikti, hata = io.StringIO(), io.StringIO()
                    with contextlib.redirect_stdout(cikti), contextlib.redirect_stderr(hata):
                        self.assertEqual(main(["skill", *map(str, sira)]), 2, sira)
                    self.assertNotIn("gizli", cikti.getvalue() + hata.getvalue())
            with contextlib.redirect_stdout(io.StringIO()) as cikti:
                self.assertEqual(main(["skill", str(yeni), str(yeni)]), 0)
            self.assertEqual(cikti.getvalue(), "TAMAM\n")


if __name__ == "__main__":
    unittest.main()
