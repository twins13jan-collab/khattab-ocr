# khattab-ocr

Arabic-first PDF to text and study-card tool built on [Tesseract](https://github.com/tesseract-ocr/tesseract). No Python dependencies. MIT licensed.

## Install

```bash
sudo apt-get install tesseract-ocr tesseract-ocr-ara poppler-utils
pip install .
```

## Use

```bash
khattab-ocr examples/fatiha-sample.pdf                      # text to stdout
khattab-ocr book.pdf -o book.txt --workers 4 --dpi 250      # parallel pages
khattab-ocr book.pdf --format cards -o cards.json           # short study cards with page numbers
khattab-ocr book.pdf --first 10 --last 20 --strip-diacritics
```

Options: `--lang` (default `ara+eng`), `--dpi`, `--workers`, `--first/--last`, `--strip-diacritics`, `--format text|cards`.

## Cards format

```json
[{"id": 1, "page": 1, "text": "..."}]
```

## Example

`examples/fatiha-sample.pdf` is a generated page of Surah Al-Fatiha (public text). CI runs the tool on it and checks the output.

## Tests

```bash
pip install pytest && pytest
```

## License

MIT, see `LICENSE`.
