"""Çekirdek katmanı (gecikme ve ceza) testleri."""

from datetime import date
from decimal import Decimal

import pytest

from kutuphane.cekirdek import ceza_hesapla, gecikme_gunu

BUGUN = date(2026, 12, 4)


@pytest.mark.parametrize(
    "alis, beklenen",
    [
        (date(2026, 12, 4), 0),   # aynı gün alındı
        (date(2026, 11, 20), 0),  # tam 14 gün, gecikme yok
        (date(2026, 11, 19), 1),  # 15 gün, 1 gün gecikme
        (date(2026, 11, 1), 19),  # 33 gün, 19 gün gecikme
    ],
)
def test_gecikme_gunu(alis: date, beklenen: int) -> None:
    assert gecikme_gunu(alis, BUGUN) == beklenen


@pytest.mark.parametrize(
    "gun, beklenen",
    [
        (0, Decimal("0.00")),
        (1, Decimal("2.50")),
        (19, Decimal("47.50")),
    ],
)
def test_ceza_hesapla(gun: int, beklenen: Decimal) -> None:
    assert ceza_hesapla(gun) == beklenen


def test_gelecek_tarih_hata_verir() -> None:
    with pytest.raises(ValueError):
        gecikme_gunu(date(2026, 12, 10), BUGUN)


def test_negatif_gecikme_hata_verir() -> None:
    with pytest.raises(ValueError):
        ceza_hesapla(-3)