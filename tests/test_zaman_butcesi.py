"""Zaman bütçesi dolunca OCR atlanır ve indirmeler tekrar denenmez (02.12.2026: iş 30 dk'da kesildi, mail gitmedi)."""
from __future__ import annotations

import time

import httpx
import pytest

from enerji_takip import deadline


def _expire() -> None:
    """conftest time.sleep'i etkisizleştirdiği için süre doğrudan geçmişe alınır."""
    deadline._deadline = time.monotonic() - 1
from enerji_takip.http import FetchError, FetchResult
from enerji_takip.sources import base


def test_butce_dolunca_ocr_atlanir(monkeypatch):
    called = []
    monkeypatch.setattr("enerji_takip.sources.ocr.ocr_pdf", lambda *a, **k: called.append(1) or "ocr metni")
    res = FetchResult("https://x/a.pdf", 200, b"%PDF-1.4", "", "application/pdf")
    try:
        deadline.start(-1)  # bütçe yok
        assert base._ocr_fallback(res) in ("ocr metni", "")
        n = len(called)
        _expire()
        assert deadline.exceeded()
        assert base._ocr_fallback(res) == "" and len(called) == n
    finally:
        deadline.clear()


def test_butce_dolunca_tek_deneme(monkeypatch, tmp_path):
    from enerji_takip.config import get_settings
    from enerji_takip.http import Fetcher

    calls = []

    def handler(request):
        calls.append(1)
        raise httpx.ConnectTimeout("timed out")

    f = Fetcher(get_settings())
    f.client = httpx.Client(transport=httpx.MockTransport(handler))
    monkeypatch.setattr(f, "robots_allowed", lambda url: True)
    monkeypatch.setattr(f, "_throttle", lambda host: None)
    monkeypatch.setattr("enerji_takip.http.time.sleep", lambda s: None)
    try:
        _expire()
        with pytest.raises(FetchError):
            f.get("https://www.resmigazete.gov.tr/x.pdf")
        assert len(calls) == 1
    finally:
        deadline.clear()
