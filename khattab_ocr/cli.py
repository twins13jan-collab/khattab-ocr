import argparse
import sys

from . import __version__
from .core import MissingTool, cards_json, ocr_pdf, to_cards


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="khattab-ocr", description="Arabic PDF to text or study cards (Tesseract).")
    ap.add_argument("pdf")
    ap.add_argument("-o", "--output", help="output file (default: stdout)")
    ap.add_argument("--format", choices=["text", "cards"], default="text")
    ap.add_argument("--lang", default="ara+eng")
    ap.add_argument("--dpi", type=int, default=200)
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--first", type=int)
    ap.add_argument("--last", type=int)
    ap.add_argument("--strip-diacritics", action="store_true")
    ap.add_argument("--version", action="version", version=__version__)
    a = ap.parse_args(argv)
    try:
        pages = ocr_pdf(a.pdf, a.lang, a.dpi, a.workers, a.first, a.last, a.strip_diacritics)
    except MissingTool as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    out = cards_json(to_cards(pages)) if a.format == "cards" else "\n\n\f\n\n".join(pages)
    if a.output:
        with open(a.output, "w", encoding="utf-8") as f:
            f.write(out + "\n")
    else:
        print(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
