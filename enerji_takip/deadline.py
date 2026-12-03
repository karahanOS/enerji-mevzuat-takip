"""Tarama zaman bütçesi.

GitHub Actions işi 30 dakikada kesilir. Zamanlanmış çalışma saatlerce geciktiğinde Resmî Gazete'nin iki günü birden
taranır; OCR ve zaman aşımına uğrayan PDF indirmeleri bütün süreyi yiyip AI analizi ve e-postaya sıra gelmeden iş
iptal ediliyordu (27.11 ve 02.12.2026). Bütçe aşılınca pahalı işler (OCR, indirme tekrarları) atlanır; metni
alınamayan belgeler "metin eksik" olarak işaretlenir ve analiz ile rapor yine gönderilir.
"""
from __future__ import annotations

import time

_deadline: float | None = None


def start(seconds: float | None) -> None:
    global _deadline
    _deadline = time.monotonic() + seconds if seconds and seconds > 0 else None


def clear() -> None:
    start(None)


def exceeded() -> bool:
    return _deadline is not None and time.monotonic() >= _deadline
