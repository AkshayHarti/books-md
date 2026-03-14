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
