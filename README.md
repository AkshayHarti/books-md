# books-md

Convert epub files to clean, readable markdown. No LLM, no cloud — just local parsing.

## What it does

`epub2md` takes an `.epub` file and produces:

- **Per-chapter markdown files** in a `chapters/` directory
- **A single combined markdown file** with the full book
- **A README** with metadata and table of contents

It handles the messy reality of epub files: stripping XML declarations, removing inline styles, cleaning up double `<br/>` tags, and extracting chapter titles from headings or the TOC when headings aren't available.

## Installation

```bash
git clone https://github.com/AkshayHarti/books-md.git
cd books-md
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Usage

**Process a specific epub:**

```bash
python3 epub2md.py /path/to/book.epub
```

**Process all epubs in the inbox:**

```bash
python3 epub2md.py
```

By default, the script looks for epub files in `~/books/inbox/` and writes output to `~/books/output/`. These can be overridden:

```bash
python3 epub2md.py --inbox /custom/inbox --output /custom/output
```

**Re-process a book** (if output already exists):

```bash
python3 epub2md.py /path/to/book.epub --force
```

## Output structure

```
~/books/output/
  breath/
    README.md              # Metadata + table of contents
    breath.md              # Full book in one file
    chapters/
      01-cover.md
      02-introduction.md
      03-one.md
      ...
```

## Running tests

```bash
pytest
```

32 tests covering slugification, HTML cleaning, chapter title extraction, TOC mapping, epub parsing, output writing, input resolution, and end-to-end integration.

## How it works

1. **Parse** — Uses `ebooklib` to read the epub's spine, metadata, and TOC
2. **Clean** — Strips XML declarations, styles, scripts, and unnecessary attributes with `BeautifulSoup`
3. **Convert** — Transforms cleaned HTML to markdown via `markdownify`
4. **Write** — Outputs per-chapter files, a combined file, and a README with TOC

## Dependencies

- [ebooklib](https://github.com/aerkalov/ebooklib) — epub parsing
- [beautifulsoup4](https://www.crummy.com/software/BeautifulSoup/) — HTML cleaning
- [markdownify](https://github.com/matthewwithanm/python-markdownify) — HTML to markdown conversion
