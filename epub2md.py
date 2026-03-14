import re
import unicodedata
from datetime import date
from pathlib import Path

from bs4 import BeautifulSoup
from ebooklib import epub, ITEM_DOCUMENT
import markdownify


def slugify(text: str) -> str:
    """Convert text to a URL-friendly slug."""
    if not text:
        return ""
    text = re.sub(r"[\u2018\u2019\u0027]", "", text)
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    text = text.lower()
    text = re.sub(r"[^a-z0-9]+", "-", text)
    text = text.strip("-")
    return text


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


def parse_epub(filepath: Path) -> dict:
    """Parse an epub file and return metadata + chapters as markdown."""
    book = epub.read_epub(str(filepath))

    title = book.get_metadata("DC", "title")
    title = title[0][0] if title else "Untitled"

    author = book.get_metadata("DC", "creator")
    author = author[0][0] if author else "Unknown"

    language = book.get_metadata("DC", "language")
    language = language[0][0] if language else "en"

    spine_ids = [item_id for item_id, _ in book.spine]

    items_by_id = {}
    for item in book.get_items_of_type(ITEM_DOCUMENT):
        items_by_id[item.get_id()] = item

    chapters = []
    for idx, item_id in enumerate(spine_ids):
        item = items_by_id.get(item_id)
        if item is None:
            continue

        # Skip nav documents
        if isinstance(item, epub.EpubNav):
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


def write_output(parsed: dict, output_dir: Path) -> Path:
    """Write parsed epub data to markdown files. Returns the book directory path."""
    book_slug = slugify(parsed["title"])
    if not book_slug:
        book_slug = "untitled"

    book_dir = output_dir / book_slug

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

        chapter_content = f"# {chapter['title']}\n\n{chapter['markdown']}\n"
        (chapters_dir / filename).write_text(chapter_content)

        combined_parts.append(chapter_content)

    combined_path = book_dir / f"{book_slug}.md"
    combined_content = f"# {parsed['title']}\n\n**Author:** {parsed['author']}\n\n---\n\n"
    combined_content += "\n---\n\n".join(combined_parts)
    combined_path.write_text(combined_content)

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
