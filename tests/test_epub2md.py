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
    assert "Line one" in result
    assert "Line two" in result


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


from epub2md import write_output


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
    result_dir = write_output(parsed, output_dir)
    assert result_dir.name == "test-book-title-2"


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


def test_end_to_end(sample_epub, tmp_path):
    """Full pipeline: epub file -> all output files with correct content."""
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
    assert "*first*" in ch1 or "_first_" in ch1  # em tag -> italic markdown

    ch2 = (book_dir / "chapters" / "02-the-middle.md").read_text()
    assert "**second**" in ch2 or "__second__" in ch2  # strong -> bold

    # Verify combined file has all chapters
    combined = (book_dir / "test-book-title.md").read_text()
    assert "The Beginning" in combined
    assert "The Middle" in combined
    assert "The End" in combined

    # Verify README has TOC
    readme = (book_dir / "README.md").read_text()
    assert "Test Author" in readme
    assert "Chapters:** 3" in readme
