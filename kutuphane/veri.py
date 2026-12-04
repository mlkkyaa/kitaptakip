"""Veri katmanı: CSV dosyalarını okur, bozuk satırları atlar."""

import csv
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

from kutuphane.model import Kitap, Odunc, Uye

UYE_BASLIK = ["uye_id", "ad", "soyad"]
KITAP_BASLIK = ["kitap_id", "ad", "yazar", "yil"]
ODUNC_BASLIK = ["uye_id", "kitap_id", "alis_tarihi"]


class VeriHatasi(Exception):
    """Dosya yoksa ya da başlığı yanlışsa fırlatılır."""


@dataclass
class Kutuphane:
    """Okunan tüm kayıtları ve atlanan satır sayılarını bir arada tutar."""

    uyeler: dict[str, Uye]
    kitaplar: dict[str, Kitap]
    odunclar: list[Odunc]
    atlanan: dict[str, int] = field(default_factory=dict)


def csv_oku(yol: Path, beklenen_baslik: list[str]) -> list[dict[str, str]]:
    """CSV dosyasını satır sözlükleri olarak okur; başlığı kontrol eder."""
    if not yol.exists():
        raise VeriHatasi(f"Dosya bulunamadı: {yol}")
    with yol.open(encoding="utf-8", newline="") as dosya:
        okuyucu = csv.DictReader(dosya)
        if okuyucu.fieldnames != beklenen_baslik:
            raise VeriHatasi(
                f"{yol.name} başlığı yanlış. Beklenen: {','.join(beklenen_baslik)}"
            )
        return list(okuyucu)


def alanlari_temizle(satir: dict[str, str], baslik: list[str]) -> dict[str, str]:
    """Alanların boşluklarını siler; eksik, fazla ya da boş alan varsa ValueError verir."""
    if None in satir:
        raise ValueError("Satırda fazladan sütun var.")
    temiz: dict[str, str] = {}
    for alan in baslik:
        deger = satir.get(alan)
        if deger is None or deger.strip() == "":
            raise ValueError(f"Boş alan: {alan}")
        temiz[alan] = deger.strip()
    return temiz


def uye_olustur(satir: dict[str, str]) -> Uye:
    """Bir CSV satırından Uye nesnesi üretir."""
    s = alanlari_temizle(satir, UYE_BASLIK)
    return Uye(s["uye_id"], s["ad"], s["soyad"])


def kitap_olustur(satir: dict[str, str]) -> Kitap:
    """Bir CSV satırından Kitap nesnesi üretir; yıl sayı değilse ValueError verir."""
    s = alanlari_temizle(satir, KITAP_BASLIK)
    return Kitap(s["kitap_id"], s["ad"], s["yazar"], int(s["yil"]))


def odunc_olustur(satir: dict[str, str]) -> Odunc:
    """Bir CSV satırından Odunc nesnesi üretir; tarih hatalıysa ValueError verir."""
    s = alanlari_temizle(satir, ODUNC_BASLIK)
    return Odunc(s["uye_id"], s["kitap_id"], date.fromisoformat(s["alis_tarihi"]))


def kutuphane_yukle(klasor: Path) -> Kutuphane:
    """Klasördeki üç CSV dosyasını okuyup Kutuphane nesnesi döndürür."""
    atlanan = {"uyeler": 0, "kitaplar": 0, "odunc": 0}

    uyeler: dict[str, Uye] = {}
    for satir in csv_oku(klasor / "uyeler.csv", UYE_BASLIK):
        try:
            uye = uye_olustur(satir)
        except ValueError:
            atlanan["uyeler"] += 1
            continue
        uyeler[uye.uye_id] = uye

    kitaplar: dict[str, Kitap] = {}
    for satir in csv_oku(klasor / "kitaplar.csv", KITAP_BASLIK):
        try:
            kitap = kitap_olustur(satir)
        except ValueError:
            atlanan["kitaplar"] += 1
            continue
        kitaplar[kitap.kitap_id] = kitap

    odunclar: list[Odunc] = []
    for satir in csv_oku(klasor / "odunc.csv", ODUNC_BASLIK):
        try:
            odunc = odunc_olustur(satir)
        except ValueError:
            atlanan["odunc"] += 1
            continue
        # Var olmayan üyeye ya da kitaba ait kayıt da bozuk sayılır.
        if odunc.uye_id not in uyeler or odunc.kitap_id not in kitaplar:
            atlanan["odunc"] += 1
            continue
        odunclar.append(odunc)

    return Kutuphane(uyeler, kitaplar, odunclar, atlanan)