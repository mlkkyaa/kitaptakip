"""Veri katmanı (CSV okuma ve temizleme) testleri."""

from pathlib import Path

import pytest

from kutuphane.veri import VeriHatasi, kutuphane_yukle


def test_bozuk_satirlar_atlanir(tmp_path: Path) -> None:
    (tmp_path / "uyeler.csv").write_text("uye_id,ad,soyad\nU01,Ayşe,Yılmaz\nU02,,Kaya\n", encoding="utf-8")
    (tmp_path / "kitaplar.csv").write_text("kitap_id,ad,yazar,yil\nK01,Kitap,Yazar,abc\n", encoding="utf-8")
    (tmp_path / "odunc.csv").write_text("uye_id,kitap_id,alis_tarihi\nU01,K01,2026-11-01\n", encoding="utf-8")
    kutuphane = kutuphane_yukle(tmp_path)
    assert kutuphane.atlanan == {"uyeler": 1, "kitaplar": 1, "odunc": 1}
    assert list(kutuphane.uyeler) == ["U01"]


def test_dosya_yoksa_veri_hatasi(tmp_path: Path) -> None:
    with pytest.raises(VeriHatasi):
        kutuphane_yukle(tmp_path)