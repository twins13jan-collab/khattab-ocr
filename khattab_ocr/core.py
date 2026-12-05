"""Core OCR pipeline. Standard library only; needs `pdftoppm` and `tesseract` on PATH."""
from __future__ import annotations

import glob
import json
import os
import re
import shutil
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, asdict

AR_DIACRITICS = re.compile(r"[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED\u0640]")


class MissingTool(RuntimeError):
    pass


def require(tool: str) -> None:
    if shutil.which(tool) is None:
        raise MissingTool(f"'{tool}' not found on PATH (install tesseract-ocr, tesseract-ocr-ara, poppler-utils)")


def render_pages(pdf: str, outdir: str, dpi: int = 200, first: int | None = None, last: int | None = None) -> list[str]:
    require("pdftoppm")
    cmd = ["pdftoppm", "-r", str(dpi), "-gray", "-png"]
    if first:
        cmd += ["-f", str(first)]
    if last:
        cmd += ["-l", str(last)]
    cmd += [pdf, os.path.join(outdir, "p")]
    subprocess.run(cmd, check=True, capture_output=True)
    return sorted(glob.glob(os.path.join(outdir, "p-*.png")))


def ocr_image(path: str, lang: str = "ara+eng", psm: int = 3) -> str:
    require("tesseract")
    r = subprocess.run(["tesseract", path, "-", "-l", lang, "--psm", str(psm)], capture_output=True, text=True, check=True)
    return r.stdout


def clean(text: str, strip_diacritics: bool = False) -> str:
    text = text.replace("\u200f", "").replace("\u200e", "").replace("\x0c", "")
    if strip_diacritics:
        text = AR_DIACRITICS.sub("", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def ocr_pdf(pdf: str, lang: str = "ara+eng", dpi: int = 200, workers: int = 1, first: int | None = None,
            last: int | None = None, strip_diacritics: bool = False) -> list[str]:
    """Return one cleaned text string per page."""
    with tempfile.TemporaryDirectory() as tmp:
        pages = render_pages(pdf, tmp, dpi, first, last)
        with ThreadPoolExecutor(max_workers=max(1, workers)) as ex:
            texts = list(ex.map(lambda p: ocr_image(p, lang), pages))
    return [clean(t, strip_diacritics) for t in texts]


@dataclass
class Card:
    id: int
    page: int
    text: str


def to_cards(pages: list[str], min_chars: int = 60, max_chars: int = 600) -> list[Card]:
    """Split page text into short study cards: paragraphs, merged up to max_chars."""
    cards: list[Card] = []
    for pno, text in enumerate(pages, 1):
        buf = ""
        for para in re.split(r"\n\s*\n", text):
            para = " ".join(para.split())
            if not para:
                continue
            if buf and len(buf) + len(para) + 1 > max_chars:
                cards.append(Card(len(cards) + 1, pno, buf))
                buf = ""
            buf = f"{buf} {para}".strip()
            if len(buf) >= min_chars and len(buf) >= max_chars:
                cards.append(Card(len(cards) + 1, pno, buf))
                buf = ""
        if buf:
            cards.append(Card(len(cards) + 1, pno, buf))
    return cards


def cards_json(cards: list[Card]) -> str:
    return json.dumps([asdict(c) for c in cards], ensure_ascii=False, indent=2)
