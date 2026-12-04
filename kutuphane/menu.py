"""Menü katmanı: kullanıcıyla konuşan döngülü konsol menüsü."""

from datetime import date
from pathlib import Path

from kutuphane.rapor import (
    ceza_metni,
    en_cok_geciken_metni,
    gecikenler_metni,
    json_yaz,
    rapor_sozlugu,
)
from kutuphane.veri import Kutuphane

MENU_METNI = """
--- KitapTakip ---
1) Geciken kitapları listele
2) Üye cezası sorgula
3) JSON rapor yaz
4) En çok geciken üye
0) Çıkış"""


def menu_calistir(kutuphane: Kutuphane, bugun: date) -> None:
    """Kullanıcı 0 girene kadar menüyü gösterir ve seçilen işlemi yapar."""
    while True:
        print(MENU_METNI)
        secim = input("Seçiminiz: ").strip()
        if secim == "1":
            print(gecikenler_metni(kutuphane, bugun))
        elif secim == "2":
            uye_id = input("Üye numarası (örn. U01): ").strip().upper()
            print(ceza_metni(kutuphane, uye_id, bugun))
        elif secim == "3":
            dosya_adi = input("Dosya adı [rapor.json]: ").strip() or "rapor.json"
            try:
                json_yaz(rapor_sozlugu(kutuphane, bugun), Path(dosya_adi))
                print(f"Rapor yazıldı: {dosya_adi}")
            except OSError as hata:
                print(f"Dosya yazılamadı: {hata}")
        elif secim == "4":
            print(en_cok_geciken_metni(kutuphane, bugun))
        elif secim == "0":
            print("Görüşmek üzere!")
            break
        else:
            print("Geçersiz seçim, tekrar deneyin.")