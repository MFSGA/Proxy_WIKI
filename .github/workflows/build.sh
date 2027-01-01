#!/usr/bin/env bash
set -Eeuo pipefail

book_lang=${1:?"Usage: $0 <book-lang> <dest-dir>"}
dest_dir=${2:?"Usage: $0 <book-lang> <dest-dir>"}

# Keep every language on the same revision. Gettext falls back to English.
if [[ "$book_lang" != en && ! -f "po/$book_lang.po" ]]; then
    echo "Missing translation: $book_lang" >&2
    exit 1
fi
export MDBOOK_BOOK__LANGUAGE="$book_lang"
if [[ "$book_lang" != en ]]; then
    export MDBOOK_OUTPUT__HTML__SITE_URL="/Proxy_WIKI/$book_lang/"
fi

mdbook build -d "$dest_dir"
python3 scripts/check-book.py "$dest_dir/html"
