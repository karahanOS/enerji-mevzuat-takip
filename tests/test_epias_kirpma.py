"""EPİAŞ detay sayfası: menü ve yan "duyurular" listesi metinden atılır.

01.12.2026 "1 Ocak Resmî Tatili Dönemi Elektrik Piyasası Avans Ödeme Tarihleri Hakkında" duyurusunda yan listedeki
"01.07.2021 Tarihinden 31.12.2030 Tarihine Kadar İşletmeye Girecek…" başlığı uyum tarihi (31.12.2030) sanılmıştı.
"""
from __future__ import annotations

from datetime import date
from pathlib import Path

import yaml

from enerji_takip.detection.extract import extract_effective_dates
from enerji_takip.sources.listing import HtmlListingAdapter

PAGE = """KURUMSAL
YEKDEM
Uzlaştırma Süreçleri (Avans)
BT HİZMET YÖNETİM SİSTEMİ POLİTİKAMIZ
Elektrik Finans - Elektrik
01.12.2026 / 11:52
A
1 Ocak Resmî Tatili Dönemi Elektrik Piyasası Avans Ödeme Tarihleri Hakkında
Değerli Elektrik Piyasası Katılımcılarımız,
1 Ocak Resmî Tatili dönemine ilişkin Elektrik Piyasası Avans ödeme tarih bilgileri aşağıdaki tabloda belirtilmiştir.
Saygılarımızla,
ELEKTRİK PİYASASI DUYURULARI
Filtrele
01.12.2026
01.07.2021 Tarihinden 31.12.2030 Tarihine Kadar İşletmeye Girecek YEK Belgeli Yenilenebilir Enerji Kaynaklarına Dayalı Elektrik Üretim Tesisleri İçin Uygulanacak Fiyatlar Hk.
Duyurular Elektrik Kayıt ve Uzlaştırma - Elektrik Piyasa
EPİAŞ MOBİL UYGULAMA
"""


def _cfg(key: str) -> dict:
    path = Path(__file__).resolve().parents[1] / "enerji_takip" / "varsayilan" / "sources.yaml"
    return next(s for s in yaml.safe_load(path.read_text(encoding="utf-8"))["sources"] if s["key"] == key)["config"]


def test_epias_kaynaklari_menu_ve_yan_listeyi_kirpar():
    for key in ("epias_elektrik_duyurulari", "epias_dogalgaz_duyurulari", "epias_cevresel_duyurulari"):
        text = HtmlListingAdapter(key, _cfg(key))._trim(PAGE)
        assert text.startswith("1 Ocak Resmî Tatili") and text.endswith("Saygılarımızla,")
        assert "31.12.2030" not in text and "YEKDEM" not in text


def test_yan_listedeki_baslik_uyum_tarihi_sayilmaz():
    text = HtmlListingAdapter("epias_elektrik_duyurulari", _cfg("epias_elektrik_duyurulari"))._trim(PAGE)
    assert not [e for e in extract_effective_dates(text, date(2026, 12, 1)) if str(e.date).startswith("2030")]
