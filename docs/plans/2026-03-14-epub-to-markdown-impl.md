# Epub-to-Markdown Converter — Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Build a Python script (`epub2md.py`) that converts `.epub` files to clean markdown, with per-chapter files, a combined file, and a README with TOC.

**Architecture:** A single-file Python script with functions for each pipeline stage: input resolution → epub parsing → HTML cleanup → markdown conversion → file output. Invoked via a Claude Code skill (`/book-digest`) or directly from the terminal.

**Tech Stack:** Python 3, ebooklib, beautifulsoup4, markdownify, pytest

---

### Task 1: Project Setup

**Files:**
- Create: `pyproject.toml`
- Create: `requirements.txt`

**Step 1: Create pyproject.toml**

```toml
[project]
name = "epub2md"
version = "0.1.0"
description = "Convert epub files to clean markdown"
requires-python = ">=3.10"
dependencies = [
    "ebooklib",
    "beautifulsoup4",
    "markdownify",
]

[project.optional-dependencies]
dev = ["pytest"]

[project.scripts]
epub2md = "epub2md:main"
```

**Step 2: Create requirements.txt**

```
ebooklib
beautifulsoup4
markdownify
pytest
```

**Step 3: Install dependencies**

Run: `cd /Users/akshayharti/personal/projects/books && pip3 install -r requirements.txt`
Expected: All packages install successfully

**Step 4: Verify imports work**

Run: `python3 -c "import ebooklib; from bs4 import BeautifulSoup; import markdownify; print('OK')"`
Expected: `OK`

**Step 5: Initialize git repo and commit**

```bash
cd /Users/akshayharti/personal/projects/books
git init
git add pyproject.toml requirements.txt docs/
git commit -m "chore: project setup with dependencies and design docs"
```

---

### Task 2: Slugify Utility

**Files:**
- Create: `epub2md.py` (start with just this function)
- Create: `tests/test_epub2md.py`

**Step 1: Write the failing tests**

```python
# tests/test_epub2md.py
from epub2md import slugify


def test_slugify_basic():
    assert slugify("No One's Crazy") == "no-ones-crazy"


def test_slugify_extra_spaces():
    assert slugify("  Luck  and   Risk  ") == "luck-and-risk"


def test_slugify_special_chars():
    assert slugify("What's the Point? (Really!)") == "whats-the-point-really"


def test_slugify_unicode():
    assert slugify("Café & Résumé") == "cafe-resume"


def test_slugify_consecutive_hyphens():
    assert slugify("one - two -- three") == "one-two-three"


def test_slugify_empty():
    assert slugify("") == ""
```

**Step 2: Run tests to verify they fail**

Run: `cd /Users/akshayharti/personal/projects/books && python3 -m pytest tests/test_epub2md.py -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'epub2md'`

**Step 3: Implement slugify**

```python
# epub2md.py
import re
import unicodedata


def slugify(text: str) -> str:
    """Convert text to a URL-friendly slug."""
    if not text:
        return ""
    # Normalize unicode (é → e)
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    # Lowercase
    text = text.lower()
    # Replace non-alphanumeric with hyphens
    text = re.sub(r"[^a-z0-9]+", "-", text)
    # Strip leading/trailing hyphens
    text = text.strip("-")
    return text
```

**Step 4: Run tests to verify they pass**

Run: `cd /Users/akshayharti/personal/projects/books && python3 -m pytest tests/test_epub2md.py -v`
Expected: All 6 tests PASS

**Step 5: Commit**

```bash
git add epub2md.py tests/test_epub2md.py
git commit -m "feat: add slugify utility"
```

---

### Task 3: HTML Cleanup

**Files:**
- Modify: `epub2md.py` (add `clean_html` function)
- Modify: `tests/test_epub2md.py` (add tests)

**Step 1: Write the failing tests**

```python
# Append to tests/test_epub2md.py
from epub2md import clean_html


def test_clean_html_strips_style_tags():
    html = "<p>Hello</p><style>.x{color:red}</style><p>World</p>"
    result = clean_html(html)
    assert "<style>" not in result
    assert "Hello" in result
    assert "World" in result


def test_clean_html_strips_script_tags():
    html = "<p>Hello</p><script>alert('x')</script>"
    result = clean_html(html)
    assert "<script>" not in result
    assert "Hello" in result


def test_clean_html_removes_css_classes_and_styles():
    html = '<p class="chapter" style="font-size:12px">Text</p>'
    result = clean_html(html)
    assert "class=" not in result
    assert "style=" not in result
    assert "Text" in result


def test_clean_html_removes_epub_type():
    html = '<section epub:type="chapter"><p>Content</p></section>'
    result = clean_html(html)
    assert "epub:type" not in result
    assert "Content" in result


def test_clean_html_preserves_semantic_tags():
    html = "<p><em>italic</em> and <strong>bold</strong></p>"
    result = clean_html(html)
    assert "<em>italic</em>" in result
    assert "<strong>bold</strong>" in result


def test_clean_html_converts_br_to_paragraphs():
    html = "<p>Line one<br/><br/>Line two</p>"
    result = clean_html(html)
    # After cleanup, double <br/> should become paragraph separation
    assert "Line one" in result
    assert "Line two" in result
```

**Step 2: Run tests to verify they fail**

Run: `python3 -m pytest tests/test_epub2md.py::test_clean_html_strips_style_tags -v`
Expected: FAIL — `ImportError: cannot import name 'clean_html'`

**Step 3: Implement clean_html**

```python
# Add to epub2md.py
from bs4 import BeautifulSoup


def clean_html(html: str) -> str:
    """Clean epub HTML for markdown conversion."""
    soup = BeautifulSoup(html, "html.parser")

    # Remove style and script tags entirely
    for tag in soup.find_all(["style", "script"]):
        tag.decompose()

    # Remove all attributes except href and src
    for tag in soup.find_all(True):
        allowed = {}
        if tag.get("href"):
            allowed["href"] = tag["href"]
        if tag.get("src"):
            allowed["src"] = tag["src"]
        tag.attrs = allowed

    # Convert double <br/> to paragraph breaks
    for br in soup.find_all("br"):
        next_sib = br.next_sibling
        if next_sib and getattr(next_sib, "name", None) == "br":
            br.replace_with("\n\n")
            next_sib.decompose()

    return str(soup)
```

**Step 4: Run tests to verify they pass**

Run: `python3 -m pytest tests/test_epub2md.py -v -k "clean_html"`
Expected: All 6 clean_html tests PASS

**Step 5: Commit**

```bash
git add epub2md.py tests/test_epub2md.py
git commit -m "feat: add HTML cleanup function"
```

---

### Task 4: Chapter Title Extraction

**Files:**
- Modify: `epub2md.py` (add `extract_chapter_title`)
- Modify: `tests/test_epub2md.py`

**Step 1: Write the failing tests**

```python
# Append to tests/test_epub2md.py
from epub2md import extract_chapter_title


def test_extract_title_from_h1():
    html = "<html><body><h1>The Great Chapter</h1><p>Content</p></body></html>"
    assert extract_chapter_title(html) == "The Great Chapter"


def test_extract_title_from_h2_when_no_h1():
    html = "<html><body><h2>Chapter Two</h2><p>Content</p></body></html>"
    assert extract_chapter_title(html) == "Chapter Two"


def test_extract_title_from_title_tag():
    html = "<html><head><title>My Title</title></head><body><p>Content</p></body></html>"
    assert extract_chapter_title(html) == "My Title"


def test_extract_title_fallback():
    html = "<html><body><p>Just content, no headings</p></body></html>"
    assert extract_chapter_title(html, fallback="Chapter 5") == "Chapter 5"


def test_extract_title_strips_whitespace():
    html = "<html><body><h1>  Spaced Out  </h1></body></html>"
    assert extract_chapter_title(html) == "Spaced Out"
```

**Step 2: Run tests to verify they fail**

Run: `python3 -m pytest tests/test_epub2md.py -v -k "extract_title"`
Expected: FAIL — `ImportError`

**Step 3: Implement extract_chapter_title**

```python
# Add to epub2md.py
def extract_chapter_title(html: str, fallback: str = "Untitled") -> str:
    """Extract chapter title from HTML using priority: h1 > h2 > title > fallback."""
    soup = BeautifulSoup(html, "html.parser")

    for tag_name in ["h1", "h2"]:
        tag = soup.find(tag_name)
        if tag and tag.get_text(strip=True):
            return tag.get_text(strip=True)

    title_tag = soup.find("title")
    if title_tag and title_tag.get_text(strip=True):
        return title_tag.get_text(strip=True)

    return fallback
```

**Step 4: Run tests to verify they pass**

Run: `python3 -m pytest tests/test_epub2md.py -v -k "extract_title"`
Expected: All 5 tests PASS

**Step 5: Commit**

```bash
git add epub2md.py tests/test_epub2md.py
git commit -m "feat: add chapter title extraction"
```

---

### Task 5: Epub Parsing + Metadata Extraction

**Files:**
- Modify: `epub2md.py` (add `parse_epub`)
- Create: `tests/conftest.py` (shared test epub fixture)
- Modify: `tests/test_epub2md.py`

**Step 1: Create test fixture — a minimal epub built with ebooklib**

```python
# tests/conftest.py
import pytest
from pathlib import Path
from ebooklib import epub


@pytest.fixture
def sample_epub(tmp_path) -> Path:
    """Create a minimal valid epub for testing."""
    book = epub.EpubBook()
    book.set_identifier("test-book-001")
    book.set_title("Test Book Title")
    book.set_language("en")
    book.add_author("Test Author")

    # Chapter 1
    ch1 = epub.EpubHtml(title="The Beginning", file_name="ch1.xhtml", lang="en")
    ch1.content = b"""
    <html><body>
    <h1>The Beginning</h1>
    <p>This is the <em>first</em> chapter with some content.</p>
    <p>It has multiple paragraphs.</p>
    </body></html>
    """
    book.add_item(ch1)

    # Chapter 2
    ch2 = epub.EpubHtml(title="The Middle", file_name="ch2.xhtml", lang="en")
    ch2.content = b"""
    <html><body>
    <h1>The Middle</h1>
    <p>This is the <strong>second</strong> chapter.</p>
    <blockquote><p>A wise quote here.</p></blockquote>
    </body></html>
    """
    book.add_item(ch2)

    # Chapter 3 — no h1, uses h2
    ch3 = epub.EpubHtml(title="The End", file_name="ch3.xhtml", lang="en")
    ch3.content = b"""
    <html><body>
    <h2>The End</h2>
    <p>Final chapter content.</p>
    <ul><li>Point one</li><li>Point two</li></ul>
    </body></html>
    """
    book.add_item(ch3)

    # Define spine (reading order)
    book.spine = [ch1, ch2, ch3]

    # Add navigation
    book.toc = [
        epub.Link("ch1.xhtml", "The Beginning", "ch1"),
        epub.Link("ch2.xhtml", "The Middle", "ch2"),
        epub.Link("ch3.xhtml", "The End", "ch3"),
    ]
    book.add_item(epub.EpubNcx())
    book.add_item(epub.EpubNav())

    epub_path = tmp_path / "test-book.epub"
    epub.write_epub(str(epub_path), book)
    return epub_path
```

**Step 2: Write the failing tests**

```python
# Append to tests/test_epub2md.py
from epub2md import parse_epub


def test_parse_epub_metadata(sample_epub):
    result = parse_epub(sample_epub)
    assert result["title"] == "Test Book Title"
    assert result["author"] == "Test Author"
    assert result["language"] == "en"


def test_parse_epub_chapter_count(sample_epub):
    result = parse_epub(sample_epub)
    assert len(result["chapters"]) == 3


def test_parse_epub_chapter_titles(sample_epub):
    result = parse_epub(sample_epub)
    titles = [ch["title"] for ch in result["chapters"]]
    assert titles == ["The Beginning", "The Middle", "The End"]


def test_parse_epub_chapter_markdown(sample_epub):
    result = parse_epub(sample_epub)
    ch1_md = result["chapters"][0]["markdown"]
    assert "first" in ch1_md
    assert "multiple paragraphs" in ch1_md
```

**Step 3: Run tests to verify they fail**

Run: `python3 -m pytest tests/test_epub2md.py -v -k "parse_epub"`
Expected: FAIL — `ImportError`

**Step 4: Implement parse_epub**

```python
# Add to epub2md.py
from pathlib import Path
from ebooklib import epub, ITEM_DOCUMENT
import markdownify


def parse_epub(filepath: Path) -> dict:
    """Parse an epub file and return metadata + chapters as markdown."""
    book = epub.read_epub(str(filepath))

    # Extract metadata
    title = book.get_metadata("DC", "title")
    title = title[0][0] if title else "Untitled"

    author = book.get_metadata("DC", "creator")
    author = author[0][0] if author else "Unknown"

    language = book.get_metadata("DC", "language")
    language = language[0][0] if language else "en"

    # Get spine item IDs in reading order
    spine_ids = [item_id for item_id, _ in book.spine]

    # Map item IDs to items
    items_by_id = {}
    for item in book.get_items_of_type(ITEM_DOCUMENT):
        items_by_id[item.get_id()] = item

    # Process chapters in spine order
    chapters = []
    for idx, item_id in enumerate(spine_ids):
        item = items_by_id.get(item_id)
        if item is None:
            continue

        html = item.get_content().decode("utf-8", errors="replace")
        title_text = extract_chapter_title(html, fallback=f"Chapter {idx + 1}")
        cleaned = clean_html(html)
        md = markdownify.markdownify(cleaned, heading_style="ATX", strip=["img"])

        chapters.append({
            "title": title_text,
            "markdown": md.strip(),
        })

    return {
        "title": title,
        "author": author,
        "language": language,
        "chapters": chapters,
    }
```

**Step 5: Run tests to verify they pass**

Run: `python3 -m pytest tests/test_epub2md.py -v -k "parse_epub"`
Expected: All 4 tests PASS

**Step 6: Commit**

```bash
git add epub2md.py tests/conftest.py tests/test_epub2md.py
git commit -m "feat: add epub parsing with metadata and chapter extraction"
```

---

### Task 6: Output Writer

**Files:**
- Modify: `epub2md.py` (add `write_output`)
- Modify: `tests/test_epub2md.py`

**Step 1: Write the failing tests**

```python
# Append to tests/test_epub2md.py
from epub2md import write_output
from datetime import date


def test_write_output_creates_directory(sample_epub, tmp_path):
    parsed = parse_epub(sample_epub)
    output_dir = tmp_path / "output"
    write_output(parsed, output_dir)
    book_dir = output_dir / "test-book-title"
    assert book_dir.is_dir()


def test_write_output_creates_chapter_files(sample_epub, tmp_path):
    parsed = parse_epub(sample_epub)
    output_dir = tmp_path / "output"
    write_output(parsed, output_dir)
    book_dir = output_dir / "test-book-title"
    chapters_dir = book_dir / "chapters"
    assert chapters_dir.is_dir()
    chapter_files = sorted(chapters_dir.glob("*.md"))
    assert len(chapter_files) == 3
    assert chapter_files[0].name == "01-the-beginning.md"
    assert chapter_files[1].name == "02-the-middle.md"
    assert chapter_files[2].name == "03-the-end.md"


def test_write_output_creates_combined_file(sample_epub, tmp_path):
    parsed = parse_epub(sample_epub)
    output_dir = tmp_path / "output"
    write_output(parsed, output_dir)
    combined = output_dir / "test-book-title" / "test-book-title.md"
    assert combined.exists()
    content = combined.read_text()
    assert "The Beginning" in content
    assert "The Middle" in content
    assert "The End" in content


def test_write_output_creates_readme(sample_epub, tmp_path):
    parsed = parse_epub(sample_epub)
    output_dir = tmp_path / "output"
    write_output(parsed, output_dir)
    readme = output_dir / "test-book-title" / "README.md"
    assert readme.exists()
    content = readme.read_text()
    assert "Test Book Title" in content
    assert "Test Author" in content
    assert "chapters/01-the-beginning.md" in content


def test_write_output_duplicate_name(sample_epub, tmp_path):
    parsed = parse_epub(sample_epub)
    output_dir = tmp_path / "output"
    write_output(parsed, output_dir)
    # Write again — should create -2 suffix
    result_dir = write_output(parsed, output_dir)
    assert result_dir.name == "test-book-title-2"
```

**Step 2: Run tests to verify they fail**

Run: `python3 -m pytest tests/test_epub2md.py -v -k "write_output"`
Expected: FAIL — `ImportError`

**Step 3: Implement write_output**

```python
# Add to epub2md.py
from datetime import date


def write_output(parsed: dict, output_dir: Path) -> Path:
    """Write parsed epub data to markdown files. Returns the book directory path."""
    book_slug = slugify(parsed["title"])
    if not book_slug:
        book_slug = "untitled"

    book_dir = output_dir / book_slug

    # Handle duplicate names
    if book_dir.exists():
        counter = 2
        while (output_dir / f"{book_slug}-{counter}").exists():
            counter += 1
        book_dir = output_dir / f"{book_slug}-{counter}"

    chapters_dir = book_dir / "chapters"
    chapters_dir.mkdir(parents=True)

    chapter_files = []
    combined_parts = []

    for idx, chapter in enumerate(parsed["chapters"], start=1):
        chapter_slug = slugify(chapter["title"])
        if not chapter_slug:
            chapter_slug = f"chapter-{idx:02d}"
        filename = f"{idx:02d}-{chapter_slug}.md"
        chapter_files.append((filename, chapter["title"]))

        # Write individual chapter file
        chapter_content = f"# {chapter['title']}\n\n{chapter['markdown']}\n"
        (chapters_dir / filename).write_text(chapter_content)

        # Accumulate for combined file
        combined_parts.append(chapter_content)

    # Write combined file
    combined_path = book_dir / f"{book_slug}.md"
    combined_content = f"# {parsed['title']}\n\n**Author:** {parsed['author']}\n\n---\n\n"
    combined_content += "\n---\n\n".join(combined_parts)
    combined_path.write_text(combined_content)

    # Write README
    readme_path = book_dir / "README.md"
    toc_lines = []
    for filename, title in chapter_files:
        toc_lines.append(f"1. [{title}](chapters/{filename})")

    readme_content = f"""# {parsed['title']}

**Author:** {parsed['author']}
**Language:** {parsed['language']}
**Chapters:** {len(parsed['chapters'])}
**Processed:** {date.today().isoformat()}

## Table of Contents

{chr(10).join(toc_lines)}
"""
    readme_path.write_text(readme_content)

    return book_dir
```

**Step 4: Run tests to verify they pass**

Run: `python3 -m pytest tests/test_epub2md.py -v -k "write_output"`
Expected: All 5 tests PASS

**Step 5: Commit**

```bash
git add epub2md.py tests/test_epub2md.py
git commit -m "feat: add output writer with chapters, combined file, and README"
```

---

### Task 7: Input Resolution + CLI Entry Point

**Files:**
- Modify: `epub2md.py` (add `resolve_inputs` and `main`)
- Modify: `tests/test_epub2md.py`

**Step 1: Write the failing tests**

```python
# Append to tests/test_epub2md.py
import shutil
from epub2md import resolve_inputs


def test_resolve_inputs_direct_path(sample_epub):
    result = resolve_inputs(str(sample_epub))
    assert result == [sample_epub]


def test_resolve_inputs_inbox(sample_epub, tmp_path):
    inbox = tmp_path / "inbox"
    inbox.mkdir()
    dest = inbox / "book.epub"
    shutil.copy(sample_epub, dest)
    result = resolve_inputs(None, inbox_dir=inbox)
    assert result == [dest]


def test_resolve_inputs_inbox_skips_non_epub(sample_epub, tmp_path):
    inbox = tmp_path / "inbox"
    inbox.mkdir()
    shutil.copy(sample_epub, inbox / "book.epub")
    (inbox / "notes.txt").write_text("not an epub")
    result = resolve_inputs(None, inbox_dir=inbox)
    assert len(result) == 1
    assert result[0].suffix == ".epub"


def test_resolve_inputs_missing_file():
    result = resolve_inputs("/nonexistent/path.epub")
    assert result == []


def test_resolve_inputs_empty_inbox(tmp_path):
    inbox = tmp_path / "inbox"
    inbox.mkdir()
    result = resolve_inputs(None, inbox_dir=inbox)
    assert result == []
```

**Step 2: Run tests to verify they fail**

Run: `python3 -m pytest tests/test_epub2md.py -v -k "resolve_inputs"`
Expected: FAIL — `ImportError`

**Step 3: Implement resolve_inputs and main**

```python
# Add to epub2md.py
import argparse
import sys


INBOX_DIR = Path.home() / "books" / "inbox"
OUTPUT_DIR = Path.home() / "books" / "output"


def resolve_inputs(path_arg: str | None, inbox_dir: Path = INBOX_DIR) -> list[Path]:
    """Resolve input epub files from a direct path or inbox directory."""
    if path_arg:
        p = Path(path_arg).expanduser().resolve()
        if p.exists() and p.suffix == ".epub":
            return [p]
        print(f"Error: file not found or not an epub: {path_arg}", file=sys.stderr)
        return []

    if not inbox_dir.exists():
        inbox_dir.mkdir(parents=True)
        print(f"Created inbox directory: {inbox_dir}")
        return []

    epubs = sorted(inbox_dir.glob("*.epub"))
    return epubs


def process_book(epub_path: Path, output_dir: Path, force: bool = False) -> Path | None:
    """Process a single epub file. Returns output directory or None if skipped."""
    print(f"Processing: {epub_path.name}")
    parsed = parse_epub(epub_path)

    # Check if already processed (unless --force)
    book_slug = slugify(parsed["title"]) or "untitled"
    existing = output_dir / book_slug
    if existing.exists() and not force:
        print(f"  Skipped (already exists): {existing}")
        return None

    book_dir = write_output(parsed, output_dir)
    print(f"  Output: {book_dir}")
    print(f"  Chapters: {len(parsed['chapters'])}")
    return book_dir


def main():
    parser = argparse.ArgumentParser(description="Convert epub files to markdown")
    parser.add_argument("path", nargs="?", help="Path to an epub file (or omit to scan inbox)")
    parser.add_argument("--force", action="store_true", help="Re-process even if output exists")
    parser.add_argument("--inbox", type=Path, default=INBOX_DIR, help="Inbox directory")
    parser.add_argument("--output", type=Path, default=OUTPUT_DIR, help="Output directory")
    args = parser.parse_args()

    epub_files = resolve_inputs(args.path, inbox_dir=args.inbox)

    if not epub_files:
        print("No epub files to process.")
        print(f"  Drop epub files into: {args.inbox}")
        print(f"  Or specify a path: python3 epub2md.py /path/to/book.epub")
        return

    args.output.mkdir(parents=True, exist_ok=True)

    for epub_path in epub_files:
        process_book(epub_path, args.output, force=args.force)

    print("Done.")


if __name__ == "__main__":
    main()
```

**Step 4: Run tests to verify they pass**

Run: `python3 -m pytest tests/test_epub2md.py -v -k "resolve_inputs"`
Expected: All 5 tests PASS

**Step 5: Commit**

```bash
git add epub2md.py tests/test_epub2md.py
git commit -m "feat: add input resolution and CLI entry point"
```

---

### Task 8: End-to-End Test

**Files:**
- Modify: `tests/test_epub2md.py`

**Step 1: Write the end-to-end test**

```python
# Append to tests/test_epub2md.py
def test_end_to_end(sample_epub, tmp_path):
    """Full pipeline: epub file → all output files with correct content."""
    parsed = parse_epub(sample_epub)
    output_dir = tmp_path / "output"
    book_dir = write_output(parsed, output_dir)

    # Verify directory structure
    assert (book_dir / "README.md").exists()
    assert (book_dir / "test-book-title.md").exists()
    assert (book_dir / "chapters" / "01-the-beginning.md").exists()
    assert (book_dir / "chapters" / "02-the-middle.md").exists()
    assert (book_dir / "chapters" / "03-the-end.md").exists()

    # Verify chapter content has markdown formatting
    ch1 = (book_dir / "chapters" / "01-the-beginning.md").read_text()
    assert "# The Beginning" in ch1
    assert "*first*" in ch1 or "_first_" in ch1  # em tag → italic markdown

    ch2 = (book_dir / "chapters" / "02-the-middle.md").read_text()
    assert "**second**" in ch2 or "__second__" in ch2  # strong → bold

    # Verify combined file has all chapters
    combined = (book_dir / "test-book-title.md").read_text()
    assert "The Beginning" in combined
    assert "The Middle" in combined
    assert "The End" in combined

    # Verify README has TOC
    readme = (book_dir / "README.md").read_text()
    assert "Test Author" in readme
    assert "Chapters:** 3" in readme
```

**Step 2: Run ALL tests**

Run: `python3 -m pytest tests/test_epub2md.py -v`
Expected: All tests PASS

**Step 3: Commit**

```bash
git add tests/test_epub2md.py
git commit -m "test: add end-to-end integration test"
```

---

### Task 9: Manual Test with a Real Epub

**Step 1: Create inbox directory**

Run: `mkdir -p ~/books/inbox ~/books/output`

**Step 2: Find or download a test epub**

Use any `.epub` file you have, or download a public domain book:
Run: `curl -L -o ~/books/inbox/alice-in-wonderland.epub "https://www.gutenberg.org/ebooks/11.epub3.images"`

**Step 3: Run the script**

Run: `cd /Users/akshayharti/personal/projects/books && python3 epub2md.py`
Expected: Processes the epub, outputs to `~/books/output/`

**Step 4: Inspect output**

Run: `ls -la ~/books/output/` and read a chapter file to verify quality.

**Step 5: Fix any issues found, then commit**

```bash
git add -A
git commit -m "fix: adjustments from manual testing"
```

---

### Task 10: Create the Claude Code Skill

**Note:** This task creates the skill file so `/book-digest` works in Claude Code. The skill is a thin wrapper that calls the Python script.

**Files:**
- Create: Skill file (location depends on how user wants to register it — ask before creating)

**Step 1: Determine skill location**

Ask the user where they want the skill registered (e.g., project-level `.claude/skills/` or their global plugins directory).

**Step 2: Create the skill file**

The skill content should be:

```markdown
---
name: book-digest
description: Convert epub files to clean markdown. Processes a specific epub file or scans ~/books/inbox/ for unprocessed epubs. Outputs per-chapter files, a combined markdown, and a README with table of contents to ~/books/output/.
---

# Book Digest — Epub to Markdown

## Usage

The user may provide a path to an epub file as an argument, or omit it to process all epubs in the inbox.

## Steps

1. Run the epub2md.py script with the provided arguments:
   - If argument provided: `python3 /Users/akshayharti/personal/projects/books/epub2md.py <argument>`
   - If no argument: `python3 /Users/akshayharti/personal/projects/books/epub2md.py`
   - If user wants to re-process: add `--force` flag
2. Report the results: which books were processed, chapter count, output location
3. Offer next steps: "Want me to open or summarize any of the converted chapters?"
```

**Step 3: Test the skill**

Run `/book-digest` in Claude Code and verify it works.

**Step 4: Commit**

```bash
git add -A
git commit -m "feat: add /book-digest Claude Code skill"
```

---

## Summary

| Task | What | Estimated Steps |
|------|------|----------------|
| 1 | Project setup + deps | 5 |
| 2 | Slugify utility | 5 |
| 3 | HTML cleanup | 5 |
| 4 | Chapter title extraction | 5 |
| 5 | Epub parsing + metadata | 6 |
| 6 | Output writer | 5 |
| 7 | Input resolution + CLI | 5 |
| 8 | End-to-end test | 3 |
| 9 | Manual test with real epub | 5 |
| 10 | Claude Code skill | 4 |
