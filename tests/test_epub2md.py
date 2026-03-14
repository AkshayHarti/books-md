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
