"""Çekirdek katman: gecikme ve ceza hesabı yapan saf fonksiyonlar.

Bu modül dosya okumaz ve ekrana bir şey basmaz; sadece hesap yapar.
"""

from datetime import date
from decimal import ROUND_HALF_UP, Decimal

from kutuphane.model import GUN_LIMITI, Odunc

GUNLUK_CEZA = Decimal("2.50")
KURUS = Decimal("0.01")


def gecikme_gunu(alis_tarihi: date, bugun: date, limit: int = GUN_LIMITI) -> int:
    """Kaç gün geç kalındığını döndürür; süre dolmadıysa 0 döner."""
    if alis_tarihi > bugun:
        raise ValueError("Alış tarihi bugünden sonra olamaz.")
    gecen_gun = (bugun - alis_tarihi).days
    return max(0, gecen_gun - limit)


def ceza_hesapla(gecikme: int) -> Decimal:
    """Gecikme gün sayısına göre TL cezasını 2 ondalıkla döndürür."""
    if gecikme < 0:
        raise ValueError("Gecikme günü negatif olamaz.")
    return (GUNLUK_CEZA * gecikme).quantize(KURUS, rounding=ROUND_HALF_UP)


def odunc_cezasi(odunc: Odunc, bugun: date) -> Decimal:
    """Tek bir ödünç kaydının cezasını döndürür."""
    return ceza_hesapla(gecikme_gunu(odunc.alis_tarihi, bugun))


def gecikenler(odunclar: list[Odunc], bugun: date) -> list[Odunc]:
    """Gecikmiş ödünç kayıtlarını, en çok gecikenden başlayarak döndürür."""
    geciken = [o for o in odunclar if gecikme_gunu(o.alis_tarihi, bugun) > 0]
    return sorted(geciken, key=lambda o: o.alis_tarihi)


def uye_toplam_cezasi(odunclar: list[Odunc], uye_id: str, bugun: date) -> Decimal:
    """Bir üyenin bütün ödünçlerinden doğan toplam cezayı döndürür."""
    toplam = Decimal("0.00")
    for odunc in odunclar:
        if odunc.uye_id == uye_id:
            toplam += odunc_cezasi(odunc, bugun)
    return toplam


def en_cok_geciken(odunclar: list[Odunc], bugun: date) -> tuple[str, int] | None:
    """Toplam gecikme günü en fazla olan üyeyi (uye_id, gün) olarak döndürür.

    Hiç gecikme yoksa None döner.
    """
    toplamlar: dict[str, int] = {}
    for odunc in odunclar:
        gun = gecikme_gunu(odunc.alis_tarihi, bugun)
        if gun > 0:
            toplamlar[odunc.uye_id] = toplamlar.get(odunc.uye_id, 0) + gun
    if not toplamlar:
        return None
    uye_id = max(toplamlar, key=lambda anahtar: toplamlar[anahtar])
    return uye_id, toplamlar[uye_id]