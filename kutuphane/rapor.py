"""Rapor katmanı: sonuçları metin ve JSON olarak hazırlar."""

import json
from datetime import date
from pathlib import Path
from typing import Any

from kutuphane.cekirdek import (
    en_cok_geciken,
    gecikenler,
    gecikme_gunu,
    odunc_cezasi,
    uye_toplam_cezasi,
)
from kutuphane.veri import Kutuphane


def atlanan_metni(kutuphane: Kutuphane) -> str:
    """Kaç bozuk satırın atlandığını anlatan metni döndürür."""
    toplam = sum(kutuphane.atlanan.values())
    ayrinti = ", ".join(f"{ad}: {sayi}" for ad, sayi in kutuphane.atlanan.items())
    return f"Atlanan bozuk satır: {toplam} ({ayrinti})"


def gecikenler_metni(kutuphane: Kutuphane, bugun: date) -> str:
    """Geciken ödünçleri satır satır listeleyen metni döndürür."""
    liste = gecikenler(kutuphane.odunclar, bugun)
    if not liste:
        return "Geciken kitap yok."
    satirlar = [f"Geciken kitaplar ({bugun}):"]
    for odunc in liste:
        uye = kutuphane.uyeler[odunc.uye_id]
        kitap = kutuphane.kitaplar[odunc.kitap_id]
        gun = gecikme_gunu(odunc.alis_tarihi, bugun)
        ceza = odunc_cezasi(odunc, bugun)
        satirlar.append(
            f"- {uye.tam_ad()} | {kitap.etiket()} | son iade: "
            f"{odunc.son_iade_tarihi()} | {gun} gün | {ceza} TL"
        )
    return "\n".join(satirlar)


def ceza_metni(kutuphane: Kutuphane, uye_id: str, bugun: date) -> str:
    """Bir üyenin toplam cezasını anlatan metni döndürür."""
    uye = kutuphane.uyeler.get(uye_id)
    if uye is None:
        return f"{uye_id} numaralı üye bulunamadı."
    toplam = uye_toplam_cezasi(kutuphane.odunclar, uye_id, bugun)
    return f"{uye.tam_ad()} ({uye_id}) toplam ceza: {toplam} TL"


def en_cok_geciken_metni(kutuphane: Kutuphane, bugun: date) -> str:
    """En çok geciken üyeyi anlatan metni döndürür (serbest ek özellik)."""
    sonuc = en_cok_geciken(kutuphane.odunclar, bugun)
    if sonuc is None:
        return "Geciken üye yok."
    uye_id, gun = sonuc
    uye = kutuphane.uyeler[uye_id]
    return f"En çok geciken üye: {uye.tam_ad()} ({uye_id}) - toplam {gun} gün"


def rapor_sozlugu(kutuphane: Kutuphane, bugun: date) -> dict[str, Any]:
    """JSON'a yazılacak rapor verisini sözlük olarak hazırlar."""
    geciken_kayitlar = []
    for odunc in gecikenler(kutuphane.odunclar, bugun):
        geciken_kayitlar.append(
            {
                "uye_id": odunc.uye_id,
                "kitap_id": odunc.kitap_id,
                "alis_tarihi": odunc.alis_tarihi.isoformat(),
                "gecikme_gunu": gecikme_gunu(odunc.alis_tarihi, bugun),
                # Decimal JSON'da doğrudan yazılamaz; kuruş kaybı olmasın diye metin.
                "ceza_tl": str(odunc_cezasi(odunc, bugun)),
            }
        )
    uye_cezalari = {
        uye_id: str(uye_toplam_cezasi(kutuphane.odunclar, uye_id, bugun))
        for uye_id in kutuphane.uyeler
    }
    return {
        "tarih": bugun.isoformat(),
        "gecikenler": geciken_kayitlar,
        "uye_cezalari": uye_cezalari,
        "atlanan_satirlar": kutuphane.atlanan,
    }


def json_yaz(veri: dict[str, Any], yol: Path) -> None:
    """Rapor sözlüğünü UTF-8 JSON dosyasına yazar."""
    with yol.open("w", encoding="utf-8") as dosya:
        json.dump(veri, dosya, ensure_ascii=False, indent=2)