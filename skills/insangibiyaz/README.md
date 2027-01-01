# insangibiyaz

Yapay zekâ gibi duran Türkçe ya da İngilizce metni, söylediğini değiştirmeden insan yazısına yaklaştıran Claude Code skill'i. Bütün kurallar bu klasördeki `SKILL.md`'de durur; `soundlikehuman-humanizer` aynı kuralları İngilizce adla çağırır.

```
/insangibiyaz [metin | dosya yolu]     düzeltir ve raporlar
/insangibiyaz analiz [metin]           metne dokunmaz, izleri listeler
```

`scripts/check.py` asıl metinle yeni metni karşılaştırır. Python 3 yeter, ek paket istemez:

```
python3 scripts/check.py kontrol asil.md yeni.md
```

Kurulum, sınırlar ve teşekkür: [ana README](https://github.com/serhatkucukler/soundlikehuman-humanizer/blob/main/README.tr.md).
