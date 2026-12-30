#!/usr/bin/env python3
"""Open business homepages once each and report only what's really there.

  python look_at_site.py https://first.example second.example
  python look_at_site.py --file sites.txt          one address per line

Checks: does it open, is it secure, does it have a phone layout, can you tap a phone number, what year is at the bottom.
Needs Python and internet access.
"""
import re, ssl, sys, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
from html import unescape

PARKED = re.compile(r"domain (?:name )?(?:is|may be) for sale|buy this domain|this domain is parked|parked free|parking-lander|/lander\b|sedoparking|hugedomains|afternic|premium packages|future home of|account (?:has been )?suspended|site (?:is )?not published|default web page|index of /", re.I)

AGENT = "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1"


def get(url, loose=False):
    context = ssl._create_unverified_context() if loose else None
    request = urllib.request.Request(url, headers={"User-Agent": AGENT, "Accept": "text/html,*/*;q=0.8", "Accept-Language": "en"})
    start = time.time()
    with urllib.request.urlopen(request, timeout=14, context=context) as r:
        body = r.read(3_000_000)
        kind = r.headers.get_content_charset() or "utf-8"
        return r.geturl(), body.decode(kind, "replace"), time.time() - start


def look(address):
    address = address.strip()
    tries = [address] if re.match(r"https?://", address) else ["https://" + address, "http://" + address]
    out = {"site": address, "saw": [], "good": []}
    page = None
    for url in tries:
        try:
            page = get(url)
            break
        except urllib.error.HTTPError as e:
            out["error"] = f"the site answered with error {e.code}" + (" (it may block tools like this one, so open it yourself)" if e.code in (401, 403, 406, 429, 503) else ". If it's still down another day, that's worth telling them" if e.code >= 500 else "")
        except (ssl.SSLError, urllib.error.URLError) as e:
            reason = getattr(e, "reason", e)
            if isinstance(reason, ssl.SSLError) or "CERTIFICATE" in str(reason).upper():
                try:
                    page = get(url, loose=True)
                    # Only an expired or mismatched certificate is a real warning. Anything else can be this computer's own settings.
                    if re.search(r"expired|hostname mismatch|doesn't match|not valid for", str(reason), re.I):
                        out["saw"].append("Its security certificate is expired or belongs to another address, so browsers show a warning. Open it to confirm.")
                    else:
                        out["unsure"] = "I couldn't confirm its security certificate from here. Look for the padlock in a browser before saying anything."
                    break
                except Exception:
                    pass
            out["error"] = "it didn't open: " + str(reason)[:90]
        except Exception as e:
            out["error"] = "it didn't open: " + str(e)[:90]
    if not page:
        return out
    out.pop("error", None)
    final, html, seconds = page
    out["opened"] = final
    title = re.search(r"<title[^>]*>(.*?)</title>", html, re.S | re.I)
    out["title"] = re.sub(r"\s+", " ", unescape(title[1])).strip()[:90] if title else ""
    text = re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<(script|style|noscript)\b.*?</\1>", " ", html, flags=re.S | re.I)))).strip()
    words = len(text.split())
    saw, good = out["saw"], out["good"]
    if PARKED.search(html) and words < 250:
        out["parked"] = True
        return out

    if final.startswith("http://"):
        saw.append("Browsers mark it “Not secure” (no https).")
    if re.search(r'<meta[^>]+name=["\']?viewport', html, re.I):
        good.append("has a phone layout setting")
    else:
        saw.append("No phone layout setting, so phones usually show a tiny version of the computer page.")
    number = re.search(r"(?<!\d)(?:\+?1[\s.-]?)?\(?\d{3}\)?[\s.-]\d{3}[\s.-]\d{4}(?!\d)", text)
    if re.search(r'href=["\']?(tel|sms):', html, re.I):
        good.append("a phone number you can tap (see how far down it is)")
    elif number:
        saw.append(f"The phone number ({number[0].strip()}) is there, but tapping it doesn't call.")
    elif words > 60:
        saw.append("No phone number in the text of the homepage.")
    years = [int(y) for y in re.findall(r"(?:©|\(c\)|copyright)[^<\d]{0,30}(?:\d{4}\s*[-–]\s*)?((?:19|20)\d{2})", unescape(re.sub(r"<[^>]+>", " ", html)), re.I)]
    this_year = time.localtime().tm_year
    if years and max(years) <= this_year - 3:
        saw.append(f"The year at the bottom says {max(years)}. That alone doesn't mean much.")
    if not out["title"] or re.match(r"^(home|untitled|index|my site|home ?page|welcome)\W*$", out["title"], re.I):
        saw.append(f"The browser tab says “{out['title'] or 'nothing'}” instead of what they do.")
    if re.search(r"under construction|coming soon|lorem ipsum", text, re.I):
        saw.append("There's leftover text: " + re.search(r".{0,30}(under construction|coming soon|lorem ipsum).{0,30}", text, re.I)[0].strip())
    if re.search(r"\.swf\b|<marquee|<frameset", html, re.I):
        saw.append("It uses very old web features that phones don't show.")
    if seconds > 5:
        saw.append(f"The page took {seconds:.0f} seconds to answer.")
    if words < 60:
        saw.append("Very little text came back. The page may build itself in the browser, so look at it yourself before you say anything about it.")
    return out


def main():
    args = sys.argv[1:]
    if args[:1] == ["--file"] and len(args) > 1:
        args = [line for line in open(args[1], encoding="utf-8").read().splitlines() if line.strip() and not line.startswith("#")]
    if not args:
        sys.exit(__doc__)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    with ThreadPoolExecutor(6) as pool:
        for r in pool.map(look, args[:40]):
            print(f"\n{r['site']}")
            if r.get("error"):
                print(f"  COULDN'T CHECK: {r['error']}. Don't rate this one.")
                continue
            print(f"  Title: {r['title'] or '(none)'}")
            if r.get("parked"):
                print("  NOT A WORKING WEBSITE: this address looks parked, for sale, suspended or unfinished. Make sure it's really theirs and that they're still open. Don't call it a bad website.")
                continue
            for s in r["saw"]:
                print("  - " + s)
            if r.get("unsure"):
                print("  Not sure: " + r["unsure"])
            if r["good"] and not any("Very little text" in s for s in r["saw"]):
                print("  Already fine: " + ", ".join(r["good"]))
            if not r["saw"]:
                print("  Nothing wrong in the code. This can't see the design, so look on a phone before you decide either way.")
    print("\nThis only reads the homepage's code. Open the best ones on a phone before you believe it.")


if __name__ == "__main__":
    main()
