# Epub-to-Markdown Converter — Design Document

**Date:** 2026-03-14
**Status:** Approved
**Phase:** 1 (Pure parsing, no LLM)

## Overview

A Python-based epub-to-markdown converter invoked as a Claude Code skill (`/book-digest`). Produces clean chapter-level and combined markdown from epub files.

## Pipeline

```
epub file → ebooklib parse → bs4 cleanup → markdownify → chapter files + combined file + README
```

## Architecture

```
┌──────────────────────────────────────────────────┐
│                /book-digest skill                  │
│        (Claude Code entry point + orchestrator)    │
└──────────────┬─────────────────────┬─────────────┘
               │                     │
        ┌──────▼──────┐     ┌───────▼────────┐
        │ Direct path  │     │ Inbox folder   │
        │ resolution   │     │ scan           │
        └──────┬──────┘     └───────┬────────┘
               └──────────┬─────────┘
                 ┌────────▼────────┐
                 │   Epub Parser   │
                 │   (ebooklib)    │
                 └────────┬────────┘
                 ┌────────▼────────┐
                 │ HTML → Markdown │
                 │ (bs4+markdownify│
                 └────────┬────────┘
                 ┌────────▼────────┐
                 │  Output Writer  │
                 └─────────────────┘
```

## Input

```bash
/book-digest                              # Process all epubs in inbox
/book-digest /path/to/book.epub           # Process specific file
/book-digest /path/to/book.epub --force   # Re-process even if output exists
```

- Direct file path argument
- Inbox folder scan: `~/books/inbox/`
- Checks argument first, falls back to inbox

## Output

```
~/books/output/
└── the-psychology-of-money/
    ├── README.md                  # TOC with links + metadata
    ├── chapters/
    │   ├── 00-frontmatter.md
    │   ├── 01-no-ones-crazy.md
    │   ├── 02-luck-and-risk.md
    │   └── ...
    └── the-psychology-of-money.md  # Combined single file
```

### README.md contents

- Title, author, language, chapter count, processing date
- Table of contents with links to chapter files

## Technical Specs

### Dependencies

- `ebooklib` — Epub parsing, spine extraction, metadata
- `beautifulsoup4` — HTML cleanup and normalization
- `markdownify` — HTML to Markdown conversion

### HTML Cleanup Strategy

- Strip `<style>`, `<script>` tags
- Remove CSS classes and inline styles
- Normalize whitespace
- Convert `<br/><br/>` to paragraph breaks
- Preserve `<em>`, `<strong>`, `<blockquote>`, `<ul>`, `<ol>`
- Strip epub-specific markup (epub:type attributes)

### Chapter Title Detection (priority order)

1. `<h1>` tag content
2. `<h2>` tag content
3. `<title>` tag from XHTML head
4. Fallback: `Chapter {n}`

### Slugification

`"No One's Crazy"` → `no-ones-crazy`
Lowercase, strip punctuation, replace spaces with hyphens, collapse multiples.

## Edge Cases

- **Duplicate book names:** append `-2`, `-3` suffix
- **Missing chapter titles:** fall back to `chapter-01`, `chapter-02`
- **Images:** `![alt](image description)` placeholder, no file extraction
- **Already processed:** skip in inbox mode (unless `--force`)

## Project Structure

```
/Users/akshayharti/personal/projects/books/
├── epub2md.py
├── requirements.txt
├── pyproject.toml
└── tests/
    └── test_epub2md.py
```

### Default Directories

```python
INBOX_DIR = Path.home() / "books" / "inbox"
OUTPUT_DIR = Path.home() / "books" / "output"
```

Created automatically on first run.

## Book Type Scope

Starting with: fiction, non-fiction, business, self-help.
Deferred: technical/programming books (complex tables, code blocks, diagrams-as-images).

## Future Phases (not in scope)

- **Phase 2:** Full markdown → chapter-by-chapter LLM summaries
- **Phase 3:** Chapter summaries → 5-page executive summary
- **Phase 4:** Executive summary → 1-page overview
- **Roadmap:** Library extraction → Web app (FastAPI + React) → S3 storage → Audio generation
