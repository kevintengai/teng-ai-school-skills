#!/usr/bin/env python3
"""Check a finished page before anybody sees it.

  python check_page.py path/to/folder

Compares every number and claim on the page with facts.txt, finds missing files, leftover blanks and dead links,
and checks the button colors. Needs Python only.
"""
import re, sys
from html.parser import HTMLParser
from pathlib import Path

CLAIMS = {
    "free": "free", "guarantee": "guarantee", "warranty": "warrant", "certified": "certif", "licensed": "licen", "licence": "licen", "insured": "insur",
    "award": "award", "best": "best", "#1": "#1", "number one": "number one", "leading": "leading", "top-rated": "rated", "trusted": "trust",
    "official": "official", "since": "since", "family-owned": "family", "family-run": "family", "organic": "organic", "reviews": "review", "stars": "star",
    "same-day": "same-day", "24/7": "24/7", "emergency": "emergenc", "non-toxic": "toxic", "eco-friendly": "eco", "safe": "safe", "proven": "prov",
    "cheapest": "cheap", "lowest price": "lowest", "money back": "money", "refund": "refund", "shipping": "ship", "returns": "return", "years": "year",
    "handmade": "hand", "fastest": "fast", "limited": "limited", "exclusive": "exclusiv", "clients": "client", "featured in": "featured",
}
VOID = {"img", "br", "meta", "link", "input", "source", "hr", "wbr"}


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.skip, self.stack, self.blocks, self.text = 0, [], [], ""
        self.files, self.links, self.ids, self.answers, self.films = [], [], set(), [], []
        self.no_alt, self.h1, self.meta, self.title, self.quotes, self.lang = [], 0, {}, "", 0, None
        self.brand = ""

    def flush(self):
        words = re.sub(r"\s+", " ", self.text).strip()
        if words:
            self.blocks.append(words)
        self.text = ""

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag not in VOID:
            self.stack.append((tag, a))
        if tag in ("script", "style"):
            self.skip += 1
        if tag in ("p", "h1", "h2", "h3", "li", "div", "dt", "dd", "section", "summary", "a", "button", "figure", "blockquote", "br", "address", "figcaption", "span"):
            if tag not in ("a", "span"):
                self.flush()
        if a.get("id"):
            self.ids.add(a["id"])
        if tag == "html":
            self.lang = a.get("lang")
        if tag == "h1":
            self.h1 += 1
        if tag == "blockquote":
            self.quotes += 1
        if tag == "img":
            self.files.append(a.get("src", ""))
            if "alt" not in a:
                self.no_alt.append(a.get("src", "?"))
        if tag in ("script", "source", "video") and a.get("src"):
            self.files.append(a["src"])
        if tag == "link" and a.get("rel") in ("stylesheet", "icon") and a.get("href"):
            self.files.append(a["href"])
        if tag == "meta":
            self.meta[a.get("name") or a.get("property") or ""] = a.get("content", "")
        if tag == "a":
            self.links.append(a.get("href", ""))
        if a.get("data-answer"):
            self.answers.append(a["data-answer"])
        if a.get("data-film"):
            self.films.append(a)

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.skip = max(0, self.skip - 1)
        if tag not in ("a", "span", "strong", "em", "b", "i"):
            self.flush()
        while self.stack and self.stack.pop()[0] != tag:
            pass

    def handle_data(self, data):
        inside = self.stack[-1][0] if self.stack else ""
        if inside == "title":
            self.title += data
        elif inside == "style" and self.stack[-1][1].get("id") == "brand":
            self.brand += data
        elif not self.skip:
            self.text += data


def light(hex_color):
    h = hex_color.lstrip("#")
    h = "".join(c * 2 for c in h) if len(h) == 3 else h[:6]
    parts = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    parts = [c / 12.92 if c <= .03928 else ((c + .055) / 1.055) ** 2.4 for c in parts]
    return .2126 * parts[0] + .7152 * parts[1] + .0722 * parts[2]


def contrast(a, b):
    x, y = sorted((light(a), light(b)), reverse=True)
    return (x + .05) / (y + .05)


def numbers(text):
    return {n.replace(",", "").rstrip(".") for n in re.findall(r"\d[\d,]*(?:\.\d+)?", text)}


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    html = root / "index.html"
    if not html.exists():
        sys.exit(f"There's no index.html in {root}.")
    raw = html.read_text(encoding="utf-8", errors="replace")
    page = Page()
    page.feed(raw)
    page.flush()
    must, look = [], []

    blanks = re.findall(r"\[\[.*?\]\]", re.sub(r"<!--.*?-->", "", raw, flags=re.S), flags=re.S)
    if blanks:
        must.append(f"{len(blanks)} blanks were never filled in: " + ", ".join(b[2:42] for b in blanks[:5]))

    # Files and links
    for f in dict.fromkeys(page.files + [page.meta.get("og:image", "")]):
        if f and not re.match(r"(https?:|data:|//)", f) and "[[" not in f and not (root / f.split("?")[0].split("#")[0]).exists():
            must.append(f"This file is missing: {f}")
    for film in page.films:
        for folder, count in ((film.get("data-film"), film.get("data-frames")), (film.get("data-film-small"), film.get("data-frames-small") or film.get("data-frames"))):
            if folder and count and count.isdigit():
                gone = [i for i in range(1, int(count) + 1) if not (root / folder / f"{i:03d}.{film.get('data-type', 'webp')}").exists()]
                if gone:
                    must.append(f"{folder} should have {count} pictures and {len(gone)} are missing, starting with {gone[0]:03d}")
    for href in page.links:
        if href in ("", "#"):
            must.append("A link goes nowhere (its address is empty or just #).")
        elif href.startswith("#") and href[1:] not in page.ids:
            must.append(f"A link jumps to {href}, and nothing on the page has that name.")
    for a in page.answers:
        if a not in page.ids:
            must.append(f"A button should show the answer “{a}”, and that answer isn't on the page.")
    if not any(h.startswith(("tel:", "sms:", "mailto:", "http")) for h in page.links):
        must.append("There's no way to call, text, email, book or buy. Give them one button that does it.")
    if page.no_alt:
        must.append("Pictures without a description (alt): " + ", ".join(page.no_alt[:5]))
    if page.h1 != 1:
        must.append(f"The page has {page.h1} main headlines (h1). It needs exactly one.")
    if not page.lang:
        must.append('Add the language to the first line, for example <html lang="en">.')

    # Facts
    facts_file = next((root / n for n in ("facts.txt", "facts.md") if (root / n).exists()), None)
    if not facts_file:
        look.append("There's no facts.txt here, so I couldn't check a single claim. Read every sentence out loud and say where it came from.")
    else:
        # Only what they can stand behind counts. Notes about missing things or things not to say don't.
        lines, counts = [], True
        for line in facts_file.read_text(encoding="utf-8", errors="replace").splitlines():
            heading = line.strip()
            if heading and heading == heading.upper() and re.search(r"[A-Z]{3}", heading):
                counts = not re.match(r"(STILL NEEDED|DON.?T SAY|DO NOT SAY|MISSING|NOTES|ASK)", heading)
            if counts:
                lines.append(line)
        facts = "\n".join(lines)
        known = numbers(facts)
        everything = page.blocks + [page.title, page.meta.get("description", "")]
        for link in page.links:
            if link.startswith(("tel:", "sms:")):
                digits = re.sub(r"\D", "", link)[-7:]
                if digits not in re.sub(r"\D", "", facts):
                    must.append(f"The phone number in a button ({link}) isn't in facts.txt.")
        seen = set()
        for sentence in everything:
            for n in sorted(numbers(sentence) - known):
                if (n, sentence) not in seen:
                    seen.add((n, sentence))
                    must.append(f"“{n}” isn't in facts.txt: “{sentence[:110]}”")
            for word, stem in CLAIMS.items():
                if re.search(r"(?<![a-z])" + re.escape(word) + r"(?![a-z])", sentence.lower()) and stem not in facts.lower() and (word, sentence) not in seen:
                    seen.add((word, sentence))
                    look.append(f"Can you back up “{word}”? It isn't in facts.txt: “{sentence[:110]}”")
        if page.quotes:
            look.append("There's a customer quote. Is it word for word, and did they say you could use it?")

    # Words for Google and link previews
    if not 10 <= len(page.title.strip()) <= 65:
        look.append(f"The page title is {len(page.title.strip())} characters. Aim for 10 to 65.")
    if not 50 <= len(page.meta.get("description", "")) <= 170:
        look.append(f"The description is {len(page.meta.get('description', ''))} characters. Aim for 50 to 170.")

    # Colors
    main_block = re.search(r":root\s*\{(.*?)\}", re.sub(r"/\*.*?\*/", "", page.brand, flags=re.S), re.S)
    colors = dict(re.findall(r"--([\w-]+)\s*:\s*(#[0-9a-fA-F]{3,8})", main_block[1] if main_block else page.brand))
    if "accent" in colors and "on-accent" in colors:
        ratio = contrast(colors["accent"], colors["on-accent"])
        if ratio < 4.5:
            must.append(f"The words on the buttons are hard to read ({ratio:.1f} to 1, it needs 4.5). Make --on-accent much darker or lighter than --accent.")
    if "page" in colors and "ink" in colors and contrast(colors["page"], colors["ink"]) < 7:
        must.append(f"The main text is hard to read on that background ({contrast(colors['page'], colors['ink']):.1f} to 1, aim for 7).")

    # Weight
    heavy = [(f, (root / f).stat().st_size) for f in set(page.files) if f and not re.match(r"(https?:|data:|//)", f) and (root / f).exists()]
    for f, size in sorted(heavy, key=lambda x: -x[1]):
        if size > 700_000:
            look.append(f"{f} is {size / 1e6:.1f} MB. Make it smaller (1600 to 2000 pixels wide, WebP).")

    if must:
        print("FIX THESE FIRST")
        print("\n".join(f"  - {m}" for m in dict.fromkeys(must)))
    if look:
        print("LOOK AT THESE" if must else "NOTHING IS BROKEN. LOOK AT THESE")
        print("\n".join(f"  - {m}" for m in dict.fromkeys(look)))
    if not must and not look:
        print("All clear: every number and claim is in facts.txt, every file is there and every button goes somewhere.")
    sys.exit(1 if must else 0)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8") if hasattr(sys.stdout, "reconfigure") else None
    main()
