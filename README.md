# KitapTakip

Python 9. hafta lab projesi. Üye, kitap ve ödünç kayıtlarını CSV dosyalarından
okuyan, gecikmeleri ve TL cinsinden cezaları hesaplayan, menüden ve komut satırından
kullanılabilen, metin ve JSON raporu üreten bir konsol uygulaması.

**Hazırlayan:** Melike Kaya · 23103091028

---

## Kurulum

```bash
git clone https://github.com/mlkkyaa/kitaptakip.git
cd kitaptakip
pip install -r requirements.txt
```

Python 3.10 veya üstü gerekir (`int | None` gibi tip ipuçları kullanıldığı için).

## Kullanım

Komutlar proje klasöründe (README'nin olduğu yerde) çalıştırılmalıdır.

| Komut | Ne yapar |
|---|---|
| `python -m kutuphane` | Menülü mod |
| `python -m kutuphane --gecikenler` | Geciken kitapları listeler |
| `python -m kutuphane --ceza U01` | Bir üyenin toplam cezasını gösterir |
| `python -m kutuphane --json rapor.json` | Raporu JSON dosyasına yazar |
| `python -m kutuphane --en-cok-geciken` | En çok geciken üyeyi gösterir (ek özellik) |
| `python -m kutuphane --veri baska_klasor` | CSV'leri başka bir klasörden okur |
| `python -m pytest -q` | Testleri çalıştırır |

Örnek çıktı:

```
Atlanan bozuk satır: 5 (uyeler: 1, kitaplar: 1, odunc: 3)
Geciken kitaplar (2026-12-04):
- Ayşe Yılmaz | Kürk Mantolu Madonna - Sabahattin Ali (1943) | son iade: 2026-11-03 | 31 gün | 77.50 TL
```

## Proje yapısı

```
kitaptakip/
├── kutuphane/
│   ├── __main__.py   # argparse ile komut satırı girişi
│   ├── model.py      # Uye, Kitap, Odunc sınıfları
│   ├── cekirdek.py   # gecikme ve ceza hesabı (saf fonksiyonlar)
│   ├── veri.py       # CSV okuma, bozuk satır atlama
│   ├── rapor.py      # metin ve JSON rapor
│   └── menu.py       # döngülü konsol menüsü
├── veri/             # örnek CSV dosyaları
├── tests/            # pytest testleri
├── requirements.txt
└── .gitignore
```

## Veri dosyaları

| Dosya | Başlık |
|---|---|
| `uyeler.csv` | `uye_id,ad,soyad` |
| `kitaplar.csv` | `kitap_id,ad,yazar,yil` |
| `odunc.csv` | `uye_id,kitap_id,alis_tarihi` (tarih `YYYY-AA-GG`) |

Örnek verilere hata yakalamayı göstermek için bilerek 5 bozuk satır koydum
(boş alan, geçersiz tarih, sayı olmayan yıl, var olmayan üye).

## Hesap kuralı

```
gecikme_gunu = max(0, (bugun - alis_tarihi) - 14)
ceza = gecikme_gunu * 2.50 TL      # Decimal, 2 ondalık
```

## Sekiz haftanın projedeki karşılığı

| Hafta | Konu | Projede nerede |
|---|---|---|
| 1–2 | koşul, döngü, girdi | `menu.py` → `while True` menü döngüsü, `if/elif` ile seçim |
| 3 | sınıflar | `model.py` → `Uye.tam_ad()`, `Kitap.etiket()`, `Odunc.son_iade_tarihi()` |
| 4 | modüller | `kutuphane` paketi: model / cekirdek / veri / rapor / menu |
| 5 | dosya / istisna / CLI | `veri.py` CSV okuma + `VeriHatasi`; `__main__.py` argparse |
| 6 | kalite | tüm fonksiyonlarda tip ipucu ve docstring; `tests/` içinde pytest |
| 7 | proje / Git | bu repo ve adım adım commit geçmişi |
| 8 | veri katmanı | bozuk satır atlama, `Decimal` ile ceza, `rapor.json` çıktısı |

## Serbest ek özellik

**En çok geciken üye:** Kütüphanede kimin kitapları en uzun süre geciktirdiğini görmek
istedim; `--en-cok-geciken` komutu (veya menüde 4. seçenek) her üyenin gecikme günlerini
toplayıp en yüksek olanı gösteriyor.

---

## Tasarım Günlüğü / Savunma

### Neden katmanlara böldüm?
Kodu tek dosyada tutsaydım hesap, dosya okuma ve ekrana yazma birbirine karışırdı.
Bu yüzden hesabı `cekirdek.py`'ye, CSV okumayı `veri.py`'ye, ekrana ve dosyaya yazmayı
`rapor.py` ve `menu.py`'ye ayırdım. En büyük faydasını testlerde gördüm: ceza hesabını
hiç dosya açmadan, sadece fonksiyona tarih vererek test edebildim.

### Neden `model.py`, `cekirdek.py`'yi import etmiyor?
`cekirdek.py`, `Odunc` sınıfını kullandığı için zaten `model.py`'yi import ediyor.
Model de çekirdeği import etseydi iki dosya birbirini çağırırdı (döngüsel import)
ve program açılmazdı. O yüzden ceza hesabını sınıfın içine metot olarak değil,
çekirdekte ayrı bir fonksiyon olarak yazdım. Sınıflarda sadece kendi verisiyle ilgili
metotlar var (`tam_ad`, `etiket`, `son_iade_tarihi`).

### Neden para için `Decimal`?
Python'da `0.1 + 0.2` tam olarak `0.3` çıkmıyor; para hesabında bu kuruş hatası
demek. Bu yüzden cezayı `Decimal("2.50")` ile hesapladım ve `quantize` ile
2 ondalığa yuvarladım. JSON'a yazarken de cezayı `"77.50"` şeklinde metin olarak
yazdım, çünkü sayı olarak yazsaydım tekrar float'a dönüşecekti.

### Bozuk satırları nasıl ele aldım?
İki tür hatayı ayırdım. Bir satır bozuksa (boş alan, `2026-13-40` gibi geçersiz tarih,
sayı olmayan yıl) `ValueError` oluşuyor; bunu `try/except` ile yakalayıp o satırı
atlıyor ve sayıyorum. Var olmayan bir üyeye (U09) ait ödünç kaydını da bozuk saydım.
Ama dosyanın kendisi yoksa ya da başlığı yanlışsa satır atlamak anlamsız; bu durumda
kendi tanımladığım `VeriHatasi` ile program çökmeden anlamlı bir mesaj verip kapanıyor.

### Testler neyi deniyor?
Toplam 12 test var. `test_cekirdek.py`'de gecikmeyi sınır durumlarla denedim:
aynı gün, tam 14 gün (henüz gecikme yok) ve 15 gün (1 gün gecikme). Hata durumlarını
`pytest.raises` ile kontrol ettim: alış tarihi gelecekteyse ya da gecikme negatifse
hata vermeli. `test_veri.py` bozuk satırların gerçekten sayıldığını ve dosya yoksa
hata verildiğini kontrol ediyor. Testlerde bugünün tarihini sabit tuttum; `date.today()`
kullansaydım testler her gün farklı sonuç verirdi.

---

## Yapay zekâ kullanımı

**Nerede yardım aldım**
Şartlara uygun kodu ve
testleri adım adım birlikte hazırladık. README'nin ilk taslağını da ondan aldım,
sonra kendime göre düzenledim. VS Code'da dosya oluştururken
ve commit atarken takıldığım yerlerde de ona sordum. Anlamadığım satırları
tek tek sorup açıklamasını istedim.


**Kendim yaptıklarım:**
Repoyu kendim açtım, dosyaları VS Code'da kendim oluşturdum. Bir ara `model.py`
yanlış klasöre düştü fark edip düzelttim. Her adımda önce testleri çalıştırdım
hepsi geçince commit attım. Föydeki bütün komutları ve menüdeki seçenekleri
tek tek deneyip doğru sonuç verdiğini kontrol ettim.