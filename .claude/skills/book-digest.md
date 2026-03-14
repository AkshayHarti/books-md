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
