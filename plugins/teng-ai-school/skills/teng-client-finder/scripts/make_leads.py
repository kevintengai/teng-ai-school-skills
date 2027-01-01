#!/usr/bin/env python3
"""Turn clients.csv into a page worth looking at: leads.html, with a picture of every website on a phone.

  python make_leads.py folder "dog groomers in Hamilton, Ontario" 15

The words say what was searched and how many websites were looked at. Run it again any time clients.csv changes.
After the first time, the folder is enough: it remembers the search.
"""
import csv, html, re, sys
from datetime import date
from pathlib import Path


def key(address):
    return re.sub(r"[^a-z0-9.-]", "", re.sub(r"^(https?://)?(www\.)?", "", (address or "").strip().lower()).split("/")[0])


def day(text):
    try:
        d = date.fromisoformat((text or "").strip())
        return f"{d:%A}, {d:%B} {d.day}"
    except ValueError:
        return ""


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    folder = Path(sys.argv[1])
    before = re.search(r'<meta name="search" content="([^"|]*)\|(\d*)">', (folder / "leads.html").read_text(encoding="utf-8")) if (folder / "leads.html").is_file() else None
    searched = sys.argv[2] if len(sys.argv) > 2 else html.unescape(before[1]) if before else "businesses near you"
    looked = sys.argv[3] if len(sys.argv) > 3 else before[2] if before else ""
    with open(folder / "clients.csv", encoding="utf-8-sig", newline="") as f:
        rows = [{(k or "").strip().lower(): (v or "").strip() for k, v in r.items()} for r in csv.DictReader(f)]
    rows = [r for r in rows if r.get("business") and r.get("status", "").lower() not in ("stop", "no")]
    e = html.escape

    def phone(r):
        picture = folder / "phones" / f"{key(r.get('website'))}.jpg"
        if key(r.get("website")) and picture.is_file():
            return f'<div class="phone"><img src="phones/{e(picture.name)}" alt="Their website on a phone" loading="lazy"></div>'
        big, small = ("?", "Open this one yourself") if key(r.get("website")) else ("None", "No website yet")
        return f'<div class="phone"><div class="none"><strong>{big}</strong>{small}</div></div>'

    def links(r):
        site, contact = r.get("website", ""), r.get("contact", "")
        web = site if re.match(r"https?://", site) else "https://" + site if site else ""
        return '<div class="links">' + (f'<a href="{e(web)}" target="_blank" rel="noopener">Open their website</a>' if web else "") + (f"<span>{e(contact)}</span>" if contact else "") + "</div>"

    moving = [r for r in rows if r.get("status", "").lower() not in ("", "to look at", "site down")]
    down = [r for r in rows if r.get("status", "").lower() == "site down"]
    rank = {"high": 0, "medium": 1, "low": 2}
    help_ = sorted((r for r in rows if r not in moving and r not in down and r.get("help needed", "").lower() in rank), key=lambda r: rank[r["help needed"].lower()])
    check = [r for r in rows if r not in moving and r not in down and r not in help_]
    picks, rest = help_[:3], help_[3:] + check

    def row(r, label=""):
        level = r.get("help needed", "").lower()
        picture = f'<div class="dead">{label}</div>' if label else phone(r)
        tag = "Doesn’t open" if label else level.title() if level in rank else "Check it"
        return (f'<div class="row">{picture}<div><h3>{e(r["business"])}</h3><small>{e(r.get("contact", ""))}</small></div>'
                f'<p>{e(r.get("the one thing", "") or r.get("notes", ""))}</p><span class="tag {level}">{tag}</span></div>')

    n = len(help_)
    extra = f" {len(down)} of them {'doesn’t' if len(down) == 1 else 'don’t'} open at all." if down else ""
    news = f'{"business needs" if n == 1 else "businesses need"} a better website.'
    if not n:
        n, news = (len(down), "don’t even open.") if len(down) > 1 else (0, "good leads yet. Try the next town over.")
    out = [f'<header><div class="wrap"><button class="hide" type="button">Hide names</button><b>{n}</b><div><h1>{news}</h1>'
           f'<p>{e(f"You looked at {looked} {searched}." if looked else f"You looked at {searched}.")}{extra}</p></div></div></header><main>']
    if picks:
        out.append('<div class="wrap picks">' + "".join(
            f'<article class="pick">{phone(r)}<span class="tag {r["help needed"].lower()}">{"Start here" if i == 0 else e(r["help needed"].title())}</span><h2>{e(r["business"])}</h2>'
            f'<p class="thing">{e(r.get("the one thing", ""))}</p>{links(r)}</article>' for i, r in enumerate(picks)) + "</div>")
    if moving:
        out.append('<div class="moving"><div class="wrap"><h2>In motion.</h2><div class="rows">' + "".join(
            f'<div class="row"><div><h3>{e(r["business"])}</h3><small>{e(r.get("notes", ""))}</small></div><div class="dates">'
            + "".join(f"<b><i>{w}</i>{day(r.get(w.lower()))}</b>" for w in ("Day 3", "Day 10") if day(r.get(w.lower())))
            + f'</div><span class="tag">{e(r["status"].capitalize())}</span></div>' for r in moving) + "</div></div></div>")
    if rest:
        out.append('<section class="wrap"><h2>Next up.</h2><div class="rows">' + "".join(row(r) for r in rest) + "</div></section>")
    if down:
        out.append('<section class="wrap"><h2>These don’t even open.</h2><div class="rows">' + "".join(row(r, "404" if "404" in r.get("the one thing", "") + r.get("notes", "") else "Down") for r in down) + "</div></section>")
    out.append('</main><footer class="wrap">Open each one on your own phone before you say a word to anybody.</footer>')
    page = (Path(__file__).resolve().parent.parent / "assets" / "leads.html").read_text(encoding="utf-8")
    page = re.sub(r"<!-- scripts/make_leads\.py.*?-->\n", "", page, flags=re.S).replace("<!--PAGE-->", "\n".join(out)).replace("<title>", f'<meta name="search" content="{e(searched)}|{e(looked)}">\n<title>', 1)
    (folder / "leads.html").write_text(page, encoding="utf-8", newline="\n")
    print(f"leads.html is ready: {len(help_)} that need help, {len(down)} that don't open, {len(moving)} in motion. Tell them to double-click it.")


if __name__ == "__main__":
    main()
