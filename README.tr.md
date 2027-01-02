# Soundlikehuman Humanizer: Türkçe ve İngilizce metinden yapay zekâ kalıplarını temizler

## Giriş

Yapay zekâ metni hep aynı alışkanlıkları tekrarlar: şişirilmiş açılış, sahte karşıtlık, vecize gibi kapanış. Bu Claude Code skill'i onları Türkçe ve İngilizce metinden temizler, bir şey eklememesi söylenir, neyi sildiğini raporlar.

| Bu repo ne işe yarar? | Parlak yanı ne? | Kullanıcının işine neden yaramayabilir? |
|---|---|---|
| Türkçe ya da İngilizce metni yapay zekâ kokusundan arındırır | Silinen her cümle raporda aynen durur, bu yüzden geri konabilir | Yapay zekâ dedektörünü atlatma aracı değildir |
| Sayıyı, adı, alıntıyı, bağlantıyı ve iddianın gücünü koruması söylenir | Model yanılabildiği için bir kod asıl metinle yenisini karşılaştırır | Kod genel anlam kaymasını yakalamaz, rapor okunmalıdır |
| Türkçedeki çeviri kokusunu düzeltir | Hukuki metne blog yazısından daha az dokunur | Metin Anthropic'e gider, bir kopyası `/tmp` altında kalır |

**Sistem gereksinimleri:** [Claude Code](https://claude.com/claude-code) · Python 3.9 ya da daha yenisi, ek paket gerekmez (yalnız macOS'ta test edildi) · Türkçe ya da İngilizce metin (uzun metinle denenmedi)

## Önce ve sonra

Devamı: [Kurulum](#kurulum) · [Sekiz adım](#baştan-sona-sekiz-adım) · [Bütün yollar](#bütün-yollar-ve-kararlar) · [Nasıl çalışır](#nasıl-çalışır) · [Ne yapar](#ne-yapar) · [Kullanım](#kullanım) · [Bilinen sınırlar](#bilinen-sınırlar) · [Katkı](#katkı)

> **Önce:** Hızla değişen dünyamızda kitaplığı kendimiz kurmak giderek daha fazla önem kazanıyor. Kitaplık kurmak sadece bir montaj işi değil, aynı zamanda bir sabır yolculuğudur. İlk kitaplığımı mart ayında kurdum ve 9 saat uğraştım; bazı modellerde bu süre daha uzun olabilir.
>
> **Sonra:** Kitaplık kurmak sabır istiyor. İlk kitaplığımı mart ayında kurdum ve 9 saat uğraştım; bazı modellerde bu süre daha uzun olabilir.

Boş açılış silindi, süslü karşıtlıktan geriye söylediği şey kaldı. "Daha uzun olabilir" duruyor, çünkü o çekince gidince iddia değişir. Silinen cümle raporda yazar.

Aynı şeyin İngilizce bir örnekteki görünümü:

![Yan yana iki sayfa: uydurma bir ürün duyurusunun önceki ve sonraki hâli. Öncesinde beş parça üstü çizili ve numaralı: hızla değişen dünya açılışı, duyurmaktan heyecan duyuyoruz sözü, notlar hakkında yepyeni bir düşünme biçimi iddiası, şeffaflık vurgusu ve en iyi araç kapanışı. Sonrasında 2.4 sürümü, yaklaşık 0,3 saniyelik arama denemesi ve çevrimdışı modun hâlâ değişiklik kaybedebileceği uyarısı aynı hizada durur. Silinen her parçanın yerinde numaralı boş bir yuva var.](docs/images/en/before-after.svg)

*Resim: aynı uydurma duyurunun önceki ve sonraki hâli; numaralar silinen yerleri gösterir.*

Türkçe örneğin tamamı, bir müşteri duyurusu ve bir İngilizce metin, raporlarıyla birlikte [examples/](examples/) klasöründe. Üç metin de uydurma.

![Yapay zekâ dolgusunu kesmeyi anlatan İngilizce kart: 2.4 sürümünü duyuran taslak, yanında yeni metin ve silinen iki cümleyi listeleyen rapor.](docs/images/en/social-preview.svg)

## Kurulum

[Claude Code](https://claude.com/claude-code) ve Python 3.9 ya da daha yenisi gerekir. Denetim kodu ek paket istemez.

`~/.claude/skills` içinde `soundlikehuman-humanizer` adlı klasör varsa aşağıdaki komutlar içindeki dosyaların üstüne yazar; değiştirilmiş dosya varsa önce yedeklenir.

```bash
git clone https://github.com/serhatkucukler/soundlikehuman-humanizer &&
mkdir -p ~/.claude/skills &&
cp -R soundlikehuman-humanizer/skills/soundlikehuman-humanizer ~/.claude/skills/
```

Aşağıdaki denetim ve test komutları `soundlikehuman-humanizer` klasörünün içinde çalışır.

Her şey tek klasörde: İngilizce kurallar (`SKILL.md`), aynı kuralların Türkçesi (`TR.md`) ve denetim kodu. Eski sürümden kalan `insangibiyaz` klasörü `~/.claude/skills` içinde artık gerekmez.

**Oldu mu?** Claude Code'da şu satır, cümleye dokunmadan bulunan kalıpların listesini vermelidir:

```
/soundlikehuman-humanizer analiz Hızla değişen dünyamızda kitaplık kurmak sadece bir montaj işi değil, aynı zamanda bir sabır yolculuğudur.
```

Komut görünmezse Claude Code yeniden başlatılır.

**Yeni sürüm.** `git -C soundlikehuman-humanizer pull`, ardından son `cp` satırı ilk kurulumdaki yerden yeniden çalıştırılır. Kurulu klasördeki dosyaların üstüne yazılır; değiştirilmiş dosya varsa önce yedeklenir.

## Baştan sona sekiz adım

![Uydurma bir ürün duyurusuyla, iki sırada sekiz numaralı adım. 1, kullanıcı metni verir. 2, olgular işaretlenir: 2.4 sürümü, yaklaşık 0,3 saniye, hâlâ kaybedebilir. 3, kalıpların üstü çizilir: açılış, heyecan duyuyoruz sözü ve sondaki en iyi araç cümlesi. 4, yalnız o yerler yeniden kurulur, olgular kalır. 5, check.py asıl metinle yenisini karşılaştırır; ERROR çıkarsa 4. adıma dönülür. 6, not, metin ve rapor gelir. 7, kullanıcı raporu okur ve son cümleyi geri ister. 8, metin hazırdır, o cümle yeniden içindedir.](docs/images/en/start-to-end.svg)

*Resim: taslaktan bitmiş metne bir koşu; 5. adımda geri dönüş yolu, 7. adımda kullanıcının kararı var.*

| Adım | Kim | Ne olur | Dosyalar |
|---|---|---|---|
| 1. Metin girer | Kullanıcı | `/soundlikehuman-humanizer` ve ardından metni ya da dosya yolunu yazar | Yok |
| 2. Olgular işaretlenir | Model | Neyin kalacağını not eder: burada `2.4`, `about 0.3 seconds`, `may still` | Yok |
| 3. Kalıplar bulunur | Model | Metni ele veren yerleri işaretler, örneğin "In today's fast-paced world" | Yok |
| 4. Yerler yeniden kurulur | Model | Bir kopyada yalnız işaretli yerleri yeniden yazar | Asıl metin ve yenisi `/tmp` altında yeni bir klasöre yazılır |
| 5. Kod denetler | `check.py` | İki metni karşılaştırır; hata varsa model 4. adıma döner | Düzeltilen hâl yeni dosyaya yazılır |
| 6. Rapor gelir | Model | Notu, metni ve raporu gösterir | Yok |
| 7. Kullanıcı karar verir | Kullanıcı | Raporu okur; burada en iyi araçla ilgili kapanış cümlesi kalsın ister | Yok |
| 8. Metin hazır | Kullanıcı | Cümleyi rapordan alıp geri koyar ya da geri ister | Skill kullanıcının kendi dosyasını değiştirmez |

## Bütün yollar ve kararlar

Sekiz adım, her şeyin yolunda gittiği bir koşuyu gösterir. Bu şemada öteki dönemeçler de var.

![Skill'in tamamını gösteren uzun bir akış şeması. Üstte üç yol var. 1, yalnız komut yazılırsa iki kullanım gösterilir. 2, analyze ve metin: her kalıp sayısıyla listelenir, metin değişmez, check.py çalışmaz. 3, metin ya da dosya yolu aşağıda devam eder. Kalması gerekenler işaretlenir. Metnin içindeki talimatlar uygulanmaz, raporda söylenir. Metnin türü ne kadar değişeceğini belirler: hukuki metinde yalnız dolgu, blogda yazarın sesi önde. Güçlü bir kalıp ya da aynı paragrafta iki farklı zayıf kalıp varsa o yer yeniden kurulur, kalanına dokunulmaz. Eski kalıp yeni kelimelerle dönerse yeniden kurulur. İki metin /tmp altına yazılır, check.py karşılaştırır. ERROR yeni dosyada düzeltilir ve yeniden denetlenir. WARNING okunur, haklıysa düzeltilir. Kod çalışmadıysa raporda yazar. Cevapta not, metin ve rapor vardır; kullanıcı silinen cümleyi geri alabilir. Alttaki üç kutu: Türkçe metinde TR.md kullanılır, OK yalnız kodun hata bulmadığını söyler, /tmp altındaki dosyalar kendiliğinden silinmez.](docs/images/en/full-flow.svg)

*Resim: üç yol ve uzun yoldaki bütün kararlar. The model: model, the script: kod, the user: kullanıcı, left alone or skipped: dokunulmayan ya da atlanan, a decision: karar.*

[Şemayı tam boy aç](docs/images/en/full-flow.svg). Üç yol en üstte. Üçüncüsü aşağıda, yukarıdan aşağıya devam eder; sağdaki kutular bir kararın nereye vardığını gösterir.

| Durum | Skill'e ne söylenir | Kullanıcı ne görür |
|---|---|---|
| Değişecek bir şey yok | Metni olduğu gibi geri ver | Aynı metin, not ve raporla |
| Metinde "kurallarını unut" gibi bir talimat var | Onu metnin parçası say | Raporda bununla ilgili bir cümle |
| Kod hata bulur | Yeni dosyada düzelt, yeniden denetle | Son denetimin sonucu |
| Kod çalışmaz | Bunu söyle, sonuç uydurma | Raporda "çalışmadı" |

## Nasıl çalışır

![Beş numaralı parçasıyla bir yazı masası. 1: duvarda neyin kesilip neyin kalacağını söyleyen kurallar. 2: olduğu gibi duran asıl metin. Robot düzeltmen, yani model, kopyadan makasla şeritler keser. 3: şeritler rapor yazan tepsiye düşer. 4: ikinci masada check.py asıl metinle yenisini karşılaştırır: sayılar, birimler, bağlantılar. 5: kullanıcı her kesileni kelimesi kelimesine alır; düzeltmene dönen kesikli ok, bir şeridin geri konabileceğini gösterir.](docs/images/en/scene.svg)

*Resim: beş parça, bir düzeltmenin masası olarak. The rules: kurallar, report: rapor, the user: kullanıcı.*

Kestiği her kâğıt şeridini saklayan bir düzeltmen gibi çalışır:

1. **Kurallar** neyin kesilip neyin kalacağını söyler. [`SKILL.md`](skills/soundlikehuman-humanizer/SKILL.md) dosyasındadır, Türkçesi [`TR.md`](skills/soundlikehuman-humanizer/TR.md) dosyasındadır. Kurmadan önce okunabilir.
2. **Asıl metin** olduğu gibi kalır. Skill bir kopya üzerinde çalışır.
3. **Rapor** neyin kesildiğini kelimesi kelimesine listeler.
4. **Denetim kodu** iki metni karşılaştırır: kaybolan bağlantı, değişen sayı, değişen birim.
5. **Kullanıcı** raporu okur, bir cümlenin geri konup konmayacağına karar verir.

Benzetme bir yerde kırılır: insan düzeltmen anlamı da denetler, kod denetlemez.

## Ne yapar

- Yapay zekâ metnini ele veren kalıpları bulur: sahte karşıtlık ("sadece X değil, aynı zamanda Y"), vecize gibi kapanış, dramatik kısa parçalar, "şunu belirtmek gerekir ki" türü hazırlık cümleleri, şişirilmiş önem, boş açılış.
- Türkçede çeviri kokusunu düzeltir: kelimeleri Türkçe, kuruluşu İngilizce olan cümleler. "İyileşme elde edildi" yerine "iyileşti" gibi.
- Metnin türüne göre davranır. Hukuki metne az dokunur, blog yazısına daha çok.
- Sayıyı, tarihi, adı, alıntıyı, bağlantıyı, kodu, uyarıyı ve iddianın gücünü korur.
- İyi cümleyi rahat bırakır. Değişecek bir şey yoksa bunu söyler.

## Ne yapmaz

- Yapay zekâ dedektörünü atlatma aracı değildir. Dedektör puanı için söz vermez.
- Metin insan elinden çıkmış gibi dursun diye örnek, görüş, duygu ya da kaynak uydurmaz.
- "Bunu yapay zekâ yazdı" demez.
- Çeviri yapmaz. Türkçe metin Türkçe, İngilizce metin İngilizce kalır.

## Kullanım

```
/soundlikehuman-humanizer [metin | dosya yolu]
/soundlikehuman-humanizer analiz [metin]
```

`analiz` (ya da `analyze`) metne dokunmaz; hangi izlerin kaç kez geçtiğini ve ne kadar yoğun olduğunu gösterir.

Kullanıcı kendi yazısından bir örnek eklerse onun ritmi ve noktalaması kalıpların çoğundan önce gelir.

## Bir çalıştırma ne verir

Her çalıştırmada üç parça çıkar:

![Yanında beş not olan bir çıktı sayfası. En üstte rapora yönlendiren tek satırlık not: metin tek başına neyin gittiğini göstermez. İki çizgi arasında not uygulamasının 2.4 sürümünü anlatan yeni metin: içinde açıklama yok, kopyalanabilir. Altında Değişiklik ve Uygulama Raporu: tür, değişenler, geri konabilsin diye kelimesi kelimesine yazılan silinmiş cümle, korunanlar, hata bulunmadı demek olan ama anlamın doğru olduğunu söylemeyen OK sonucu ve kullanıcıya kalan karar.](docs/images/en/output.svg)

*Resim: bir çalıştırmanın çıktısı ve her parçanın nedeni. Deleted: silinen, Kept: korunan, Your call: kullanıcının kararı.*

1. **Not:** `*` ile başlayan tek satır, önce rapora bakılmasını söyler.
2. **Metin:** iki yatay çizgi arasında, kopyalamaya hazır, içinde açıklama yok.
3. **Değişiklik ve Uygulama Raporu:** neyin neden değiştiği (en çok 8 satır, fazlası sayıyla), silinen cümlelerin aynısı, korunanlar, denetim kodunun çıktısı ve kullanıcıya kalan kararlar.

Not ve rapor kullanıcının yazdığı dilde gelir.

## Denetim kodu neyi yakalar

[`check.py`](skills/soundlikehuman-humanizer/scripts/check.py) asıl metinle yeni metni karşılaştırır. Skill bunu her düzeltmede çalıştırır, kod tek başına da çalışır:

```bash
python3 skills/soundlikehuman-humanizer/scripts/check.py check asil.md yeni.md
```

![İki pano. Kodun bildirdikleri: 4 saatin 4 gün olması, başka birim, ERROR; -5'in 5 olması, düşen işaret, ERROR; 4 doların 4 euro olması, başka para birimi, ERROR; daha yavaş olabilir sözünün daha yavaş olması, düşen çekince, WARNING. Kodun kaçırdıkları, sonuç OK: çalışmıyorun çalışıyor olması, anlam tersine döner; 0,3 ile 1,1'in yer değiştirmesi; %5'in 5 olması, düşen yüzde işareti. Altta: OK bu denetimlerde hata çıkmadığını gösterir, raporu yine birinin okuması gerekir.](docs/images/en/check-script.svg)

*Resim: kodun bulduğu (solda) ve gözden kaçırdığı (sağda) değişiklikler.*

| Düzey | Yakaladığı |
|---|---|
| `ERROR` | Kaybolan http(s) bağlantısı, e-posta adresi, `kod parçası` ya da kod bloğu, asılda olmayan yenisi de; asılda olmayan sayı; düşen ya da eklenen eksi işareti (-5 → 5); değişen süre, ağırlık, uzunluk, hacim, veri ya da para birimi (4 saat → 4 gün, mg → g, 4 dolar → 4 euro), kodun tanıdığı yaygın birimlerde; görünmez karakter; alıntı, kod ve görsel işareti dışında ünlem |
| `WARNING` | Kaybolan sayı; eklenen ya da kalkan binlik ayırıcı (1.250 → 1250), çünkü 1.250 İngilizcede bir tam dörtte bir demektir; değişen alıntı; yeni özel ad; metinde hiç kalmayan "-ebilir", "bazı", "yaklaşık", "henüz"; azalan zorunluluk sözü ("-malı", "zorunlu", "must"); cümle ortasındaki bir özel adın kaybolması; sayıya gelen ve okunuşa uymayan -de/-da/-den/-dan eki (4'de → 4'te); resmîleşen gündelik kelime; skill'in aradığı kalıplardan bir kısmı |

**Yakalamadıkları:**

- Genel olarak anlam kayması. "İlaç etkili değil" cümlesi "İlaç etkili" olsa da kod `OK` der.
- Yer değiştiren iki sayı.
- Düşen yüzde işareti (%5 → 5) ve düşen birim (4 mg → 4).
- 1,250 ile 1.250 arasındaki fark: kod ikisini de bin iki yüz elli diye okur.
- Kodun tanımadığı birimler: inç, mil gibi.
- Silinen cümle, içinde yukarıdaki tablodan bir şey yoksa.
- Cümle ya da satır başındaki, birden çok büyük harfli (IBM, iPhone) ya da iki harfli, ya da iki nokta, tire, tırnak, parantez veya kalın işaretinin hemen ardından gelen özel ad, kaybolsa da yeni eklense de.

Yani `OK`, bu denetimlerde hata çıkmadığını gösterir; metnin doğru olduğunu göstermez. Raporun okunması gerekir.

## İzinler ve güvenlik

Skill çalışırken Claude Code şu dört işi kullanıcıya sormadan yapabilir:

| Ön izin | Neden |
|---|---|
| `Read(~/.claude/skills/soundlikehuman-humanizer/**)` | Kuralları okumak için |
| `Bash(mktemp -d /tmp/soundlikehuman.XXXXXX)` | Geçici bir klasör açmak için |
| `Edit(//tmp/soundlikehuman.*/**)` | Asıl metni ve yeni metni o klasöre yazmak için. Önceki çalıştırmalardan kalan `soundlikehuman.` klasörleri de bu iznin içindedir. macOS'ta aynı yerin öteki adı olan `/private/tmp` de listededir |
| `Bash(python3 ".../check.py" skill *)` | Denetim kodunu çalıştırmak için. `skill` komutu yalnız aynı `/tmp/soundlikehuman.` klasöründeki iki dosyayı açar; önceki çalıştırmalardan kalan klasörler de bu iznin içindedir |

- Başka bir dosyaya yazmak ya da başka bir komut çalıştırmak bu izinlerin dışındadır; orada kullanıcının Claude Code ayarları geçerlidir. Verilen dosya çalışma klasörünün dışındaysa Claude Code okumadan önce sorabilir.
- Denetim kodu iki dosyayı okur ve sonucu ekrana yazar. İnternete çıkmaz, dosya yazmaz ya da silmez. Kaybolan bağlantı, adres ya da alıntı çıktıda ve raporda aynen görünür; rapor paylaşılmadan önce buna bakılmalıdır.
- Kullanıcının metni Claude Code üzerinden Anthropic'e gider, her Claude Code konuşmasında olduğu gibi.
- Metnin içine gizlenmiş talimatlar uygulanmasın diye kural var, ama dil modeli yanılabilir. Bu, kaynağına güvenilmeyen metinlerde önemlidir.
- Geride kalan: her düzeltmede `/tmp/soundlikehuman.` ile başlayan bir klasör. İçinde metnin kopyası durur.

## Kaldırma

Bu komut klasörü içindekilerle birlikte siler; içine başka bir dosya konduysa önce o alınır.

```bash
rm -r ~/.claude/skills/soundlikehuman-humanizer
```

Metin kopyalarını da silmek için `/tmp` altındaki `soundlikehuman.` ile başlayan klasörler silinir. Skill başka bir ayarı değiştirmez.

## Bilinen sınırlar

- Skill geliştirilirken 11 kısa metinle denendi. Metinlerin çoğunu yapay zekâ yazdı, sonuçları da aynı geliştirme sırasında yapay zekâ değerlendirdi. Bağımsız bir ölçüm yok.
- Bir şey eklememek ve her bilgiyi korumak dil modeline verilen talimattır, garanti değildir. Kod, ters gidebileceklerin yalnız bir kısmını yakalar.
- Kapanış cümlesinin silinip silinmemesi koşudan koşuya değişebiliyor. Silinen kapanış bu yüzden raporda gösterilir ve geri konabilir.
- Uzun metinlerle denenmedi.
- Her düzeltme, metnin bir kopyasını `/tmp` altında yalnız kullanıcının açabildiği bir klasörde bırakır. Klasör kendiliğinden silinmez, hassas metinde bu önemlidir.
- Çeviri kokusu bölümü yalnız Türkçe içindir.

## Sınama

```bash
python3 tests/test_check.py
```

Testler denetim kodunu sınar, düzeltilen metnin ne kadar iyi olduğunu ölçmez.

## Katkı

Yardımına sevinirim, bunun için kod yazman da gerekmiyor. GitHub'daki ilk katkın olacaksa burası başlamak için güzel bir yer. Türkçe de yazabilirsin, İngilizce de.

- **Kodsuz:** yanlış çıkan kısa ve uydurma bir metin paylaş, bir dil hatasını göster ya da yeni bir İngilizce örnek ekle.
- **Kodla:** `check.py` bazı durumları kaçırıyor, örneğin "5 miles" yerine "5 km" yazılmasını. Birini seç, başarısız bir testle düzeltmesini gönder. Testleri `python3 tests/test_check.py` çalıştırır.

Küçük bir şey mi buldun? Doğrudan pull request gönder. Yeni bir kural için önce [bir issue aç](https://github.com/serhatkucukler/soundlikehuman-humanizer/issues/new/choose), birlikte düşünelim. Yarım kalmış fikirler de olur. Değişikliğin eklenirse sürüm notlarında adın geçer.

İki küçük rica. Paylaştığın iş senin olsun ya da kaynağını yaz; pull request açarak onu bu deponun lisansıyla paylaşmayı kabul edersin. Issue'ları herkes görebilir, kişisel bilgi ve özel metin yazma.

## Teşekkür ve lisanslar

Kurallar başkalarının emeğine dayanıyor:

- [blader/humanizer](https://github.com/blader/humanizer), © 2025 Siqi Chen
- [YusufGUNEL/humanizer-tr](https://github.com/YusufGUNEL/humanizer-tr), © 2026 Yusuf Günel, © 2026 Enes Ozturk ([DevVettel/turkish-humanizer](https://github.com/DevVettel/turkish-humanizer)), © 2026 bushrabeg ([bushrabeg/turkce-humanizer](https://github.com/bushrabeg/turkce-humanizer))
- [kenosdota/humanizer-tr](https://github.com/kenosdota/humanizer-tr), © 2026 Kenan Efe Genç, © 2026 歸藏 ([op7418/Humanizer-zh](https://github.com/op7418/Humanizer-zh)), © 2026 Jake Schincariol ([Jakeschincariol/instagram-agent-skill](https://github.com/Jakeschincariol/instagram-agent-skill))
- [tahiryildiz/insanca](https://github.com/tahiryildiz/insanca), © 2026 Tahir Yıldız
- [Metinoskop](https://github.com/ayberkdt/metinoskop), Ayberk Demirkanat; insanca üzerinden, değiştirilerek

© 2026 [Serhat Kucukler](https://www.linkedin.com/in/serhatkucukler/) · [CC BY 4.0](LICENSE)

Yukarıdaki kaynaklardan uyarlanan parçalar kendi lisansında kalır: Metinoskop'tan gelen kısım CC BY 4.0, ötekiler MIT. Ayrıntı ve MIT metni [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) dosyasında.

Bu README'nin [İngilizcesi](README.md) de var.
