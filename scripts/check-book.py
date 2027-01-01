"""Validate the examples and chapter links readers see after translation."""

import json
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

import yaml


class Chapter(HTMLParser):

    def __init__(self):
        super().__init__()
        self.ids = set()
        self.links = []
        self.examples = []
        self.language = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        if tag == "a" and attrs.get("href"):
            self.links.append(attrs["href"])
        if tag == "code":
            for lang in ("yaml", "json"):
                if "language-" + lang in attrs.get("class", "").split():
                    self.language = lang
                    self.parts = []

    def handle_data(self, data):
        if self.language:
            self.parts.append(data)

    def handle_endtag(self, tag):
        if tag == "code" and self.language:
            self.examples.append((self.language, "".join(self.parts)))
            self.language = None


def check(root):
    pages = {}
    for path in root.rglob("*.html"):
        chapter = Chapter()
        chapter.feed(path.read_text(encoding="utf-8"))
        pages[path.resolve()] = chapter

    if root / "index.html" not in pages:
        raise SystemExit(f"Missing index in {root}")

    errors = []
    count = 0
    for path, chapter in pages.items():
        if path.name in ("print.html", "404.html"):
            continue
        for lang, source in chapter.examples:
            count += 1
            try:
                (yaml.safe_load if lang == "yaml" else json.loads)(source)
            except (yaml.YAMLError, ValueError) as exc:
                errors.append(f"{path}: invalid {lang}: {exc}")
        for href in chapter.links:
            url = urlsplit(href)
            if url.scheme or url.netloc or url.path.startswith("/"):
                continue
            target = (path.parent /
                      unquote(url.path)).resolve() if url.path else path
            if target.suffix != ".html":
                continue
            if target not in pages or (url.fragment and unquote(url.fragment)
                                       not in pages[target].ids):
                errors.append(f"{path}: broken chapter link {href}")
    if errors:
        raise SystemExit("\n".join(errors))
    print(f"Checked chapter links and {count} rendered examples in {root}")


if __name__ == "__main__":
    check(Path(sys.argv[1]).resolve())
