"""Model katmanı: Uye, Kitap ve Odunc sınıfları."""

from dataclasses import dataclass
from datetime import date, timedelta

GUN_LIMITI = 14


@dataclass
class Uye:
    """Kütüphaneye kayıtlı bir üye."""

    uye_id: str
    ad: str
    soyad: str

    def tam_ad(self) -> str:
        """Üyenin adını ve soyadını birlikte döndürür."""
        return f"{self.ad} {self.soyad}"


@dataclass
class Kitap:
    """Kütüphanedeki bir kitap."""

    kitap_id: str
    ad: str
    yazar: str
    yil: int

    def etiket(self) -> str:
        """Kitabı ekranda göstermek için kısa bir metin döndürür."""
        return f"{self.ad} - {self.yazar} ({self.yil})"


@dataclass
class Odunc:
    """Bir üyenin bir kitabı ödünç aldığını gösteren kayıt."""

    uye_id: str
    kitap_id: str
    alis_tarihi: date

    def son_iade_tarihi(self, limit: int = GUN_LIMITI) -> date:
        """Kitabın en geç iade edilmesi gereken tarihi döndürür."""
        return self.alis_tarihi + timedelta(days=limit)