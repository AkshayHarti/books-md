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

    ch1 = epub.EpubHtml(title="The Beginning", file_name="ch1.xhtml", lang="en")
    ch1.content = b"""
    <html><body>
    <h1>The Beginning</h1>
    <p>This is the <em>first</em> chapter with some content.</p>
    <p>It has multiple paragraphs.</p>
    </body></html>
    """
    book.add_item(ch1)

    ch2 = epub.EpubHtml(title="The Middle", file_name="ch2.xhtml", lang="en")
    ch2.content = b"""
    <html><body>
    <h1>The Middle</h1>
    <p>This is the <strong>second</strong> chapter.</p>
    <blockquote><p>A wise quote here.</p></blockquote>
    </body></html>
    """
    book.add_item(ch2)

    ch3 = epub.EpubHtml(title="The End", file_name="ch3.xhtml", lang="en")
    ch3.content = b"""
    <html><body>
    <h2>The End</h2>
    <p>Final chapter content.</p>
    <ul><li>Point one</li><li>Point two</li></ul>
    </body></html>
    """
    book.add_item(ch3)

    book.spine = [ch1, ch2, ch3]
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
