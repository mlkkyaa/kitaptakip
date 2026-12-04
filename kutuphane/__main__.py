"""Komut satırı girişi: python -m kutuphane ile çalışır."""

import argparse
import sys
from datetime import date
from pathlib import Path

from kutuphane.menu import menu_calistir
from kutuphane.rapor import (
    atlanan_metni,
    ceza_metni,
    en_cok_geciken_metni,
    gecikenler_metni,
    json_yaz,
    rapor_sozlugu,
)
from kutuphane.veri import VeriHatasi, kutuphane_yukle


def arguman_ayristirici() -> argparse.ArgumentParser:
    """Komut satırı seçeneklerini tanımlar."""
    ayristirici = argparse.ArgumentParser(
        prog="kutuphane", description="KitapTakip - kütüphane yönetim aracı"
    )
    ayristirici.add_argument("--veri", default="veri", help="CSV klasörü (varsayılan: veri)")
    ayristirici.add_argument("--gecikenler", action="store_true", help="geciken kitapları listele")
    ayristirici.add_argument("--ceza", metavar="UYE_ID", help="bir üyenin toplam cezası")
    ayristirici.add_argument("--json", metavar="DOSYA", help="raporu JSON dosyasına yaz")
    ayristirici.add_argument(
        "--en-cok-geciken", action="store_true", help="en çok geciken üyeyi göster"
    )
    return ayristirici


def main(argumanlar: list[str] | None = None) -> int:
    """Programı çalıştırır; başarıda 0, hatada 1 döndürür."""
    secenekler = arguman_ayristirici().parse_args(argumanlar)
    bugun = date.today()

    try:
        kutuphane = kutuphane_yukle(Path(secenekler.veri))
    except VeriHatasi as hata:
        print(f"Hata: {hata}", file=sys.stderr)
        return 1

    print(atlanan_metni(kutuphane))

    komut_verildi = False
    if secenekler.gecikenler:
        print(gecikenler_metni(kutuphane, bugun))
        komut_verildi = True
    if secenekler.ceza:
        print(ceza_metni(kutuphane, secenekler.ceza.upper(), bugun))
        komut_verildi = True
    if secenekler.en_cok_geciken:
        print(en_cok_geciken_metni(kutuphane, bugun))
        komut_verildi = True
    if secenekler.json:
        try:
            json_yaz(rapor_sozlugu(kutuphane, bugun), Path(secenekler.json))
        except OSError as hata:
            print(f"Hata: JSON yazılamadı: {hata}", file=sys.stderr)
            return 1
        print(f"Rapor yazıldı: {secenekler.json}")
        komut_verildi = True

    if not komut_verildi:
        menu_calistir(kutuphane, bugun)
    return 0


if __name__ == "__main__":
    sys.exit(main())