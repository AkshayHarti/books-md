import re
import unicodedata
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
