import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from khattab_ocr.core import clean, to_cards

SAMPLE = Path(__file__).resolve().parent.parent / "examples" / "fatiha-sample.pdf"


def test_clean_strips_marks_and_blank_runs():
    assert clean("a\u200f  b\n\n\n\nc") == "a b\n\nc"
    assert clean("بِسْمِ", strip_diacritics=True) == "بسم"


def test_cards_split_and_page_numbers():
    pages = ["فقرة أولى طويلة. " * 3 + "\n\n" + "فقرة ثانية. " * 3, "صفحة ثانية"]
    cards = to_cards(pages, max_chars=60)
    assert cards and cards[-1].page == 2
    assert [c.id for c in cards] == list(range(1, len(cards) + 1))


@pytest.mark.skipif(not (shutil.which("tesseract") and shutil.which("pdftoppm")), reason="needs tesseract + poppler")
def test_ocr_public_sample():
    langs = subprocess.run(["tesseract", "--list-langs"], capture_output=True, text=True).stdout
    if "ara" not in langs:
        pytest.skip("tesseract-ocr-ara not installed")
    out = subprocess.run([sys.executable, "-m", "khattab_ocr", str(SAMPLE), "--strip-diacritics"],
                         capture_output=True, text=True, check=True).stdout
    assert "الرحمن" in out and "العالمين" in out
