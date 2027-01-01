#!/usr/bin/env python3
"""See a list of business websites the way their customers do: on a phone.

  python phone_check.py folder https://first.example https://second.example
  python phone_check.py folder --file sites.txt          one address per line

Opens each homepage once at phone size in a hidden browser, prints what's really there, and saves
phones.jpg in the folder: every website side by side, numbered. Each picture also goes in a phones folder, for leads.html.
Usually under a minute for 15 websites.
Needs Python, and Chrome, Edge, Brave or Chromium on this computer. Nothing is sent anywhere, and nothing is clicked.
"""
import base64, http.client, json, os, re, shutil, socket, struct, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlparse

sys.dont_write_bytecode = True  # leave no extra files in the skill's folder
sys.path.insert(0, str(Path(__file__).parent))
from look_at_site import PARKED  # the words that show up on parked and suspended addresses

W, H, LANES = 390, 844, 5
BLOCKED = re.compile(r"checking your browser|just a moment|verify (that )?you are (a )?human|access denied|attention required", re.I)
AGENT = "Mozilla/5.0 (Linux; Android 15; Pixel 9) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Mobile Safari/537.36"
READ = r"""(() => {
  const shown = e => { const s = getComputedStyle(e), b = e.getBoundingClientRect(); return s.visibility !== 'hidden' && s.display !== 'none' && +s.opacity > .05 && b.width > 4 && b.height > 4; };
  const scale = innerWidth / W;                       // above 1 means the phone shrank a page that's too wide
  const tall = innerHeight;
  const words = (document.body ? document.body.innerText : '').replace(/\s+/g, ' ').trim();
  const reach = [...document.querySelectorAll('a[href], button')].filter(shown).map(e => {
    const href = e.getAttribute('href') || '', text = (e.innerText || e.getAttribute('aria-label') || '').replace(/\s+/g, ' ').trim().slice(0, 40);
    const call = /^(tel|sms):/i.test(href), book = /\b(book(ing)?s?|call|text us|appointments?|quote|contact|directions|order|reserv\w*|schedule)\b/i.test(text) || /^mailto:/i.test(href);
    return (call || book) && { call, text: text || href, top: Math.max(0, (e.getBoundingClientRect().top + scrollY) / tall), pinned: ['fixed', 'sticky'].includes(getComputedStyle(e).position) };
  }).filter(Boolean);
  const number = words.match(/(?:\+?1[\s.-]?)?\(?\d{3}\)?[\s.-]\d{3}[\s.-]\d{4}(?!\d)/) || words.match(/\(?\d{3}\)?[\s.-]+(?:\d{3}[\s.-]?[A-Z]{4}|[A-Z]{3}[\s.-]?\d{4}|[A-Z]{3}[.-][A-Z]{4}|[A-Z]{7})\b/);
  const sizes = [...document.querySelectorAll('p, li, span, td, a')].filter(e => shown(e) && (e.innerText || '').trim().length > 30).slice(0, 40).map(e => parseFloat(getComputedStyle(e).fontSize) / scale).sort((a, b) => a - b);
  const year = [...words.matchAll(/(?:©|\(c\)|copyright)[^<\d]{0,30}(?:\d{4}\s*[-–]\s*)?((?:19|20)\d{2})/gi)].map(m => +m[1]);
  return { status: (performance.getEntriesByType('navigation')[0] || {}).responseStatus || 0, title: document.title.trim().slice(0, 80), at: location.href, words: words.length, start: words.slice(0, 160), scale: +scale.toFixed(2),
    call: reach.filter(r => r.call).sort((a, b) => a.top - b.top)[0] || null, other: reach.filter(r => !r.call).sort((a, b) => a.top - b.top)[0] || null,
    number: number ? number[0].trim() : '', text: sizes.length ? +sizes[Math.floor(sizes.length / 2)].toFixed(1) : 0, year: year.length ? Math.max(...year) : 0, screens: +(document.documentElement.scrollHeight / tall).toFixed(1) };
})()""".replace("innerWidth / W", f"innerWidth / {W}")


def find_browser():
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome", "msedge", "microsoft-edge", "brave-browser", "brave"):
        if shutil.which(name):
            return shutil.which(name)
    places = [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
        "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser", "/Applications/Chromium.app/Contents/MacOS/Chromium",
    ]
    for base in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA"):
        root = os.environ.get(base)
        if root:
            places += [f"{root}/Google/Chrome/Application/chrome.exe", f"{root}/Microsoft/Edge/Application/msedge.exe", f"{root}/BraveSoftware/Brave-Browser/Application/brave.exe"]
    return next((p for p in places if Path(p).exists()), None)


def wait_for(look, seconds, problem):
    end = time.time() + seconds
    while time.time() < end:
        try:
            found = look()
            if found:
                return found
        except (OSError, ValueError, KeyError):
            pass
        time.sleep(0.1)
    raise RuntimeError(problem)


class Browser:
    """One hidden browser with its own empty profile. It never touches their real browser or anything they're signed in to."""

    def __init__(self, program, profile):
        as_root = ["--no-sandbox"] if hasattr(os, "geteuid") and os.geteuid() == 0 else []
        self.program = subprocess.Popen(
            [program, "--headless=new", "--remote-debugging-port=0", f"--user-data-dir={profile}", "--disable-gpu", "--hide-scrollbars", "--mute-audio", "--no-first-run",
             "--no-default-browser-check", "--disable-features=HttpsFirstBalancedModeAutoEnable,HttpsFirstBalancedMode,HttpsFirstModeV2,HttpsUpgrades", "--use-mock-keychain", "--password-store=basic", *as_root, "about:blank"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.port = wait_for(lambda: int((Path(profile) / "DevToolsActivePort").read_text().split("\n", 1)[0]), 40, "the browser didn't start")

    def tab(self):
        ask = http.client.HTTPConnection("127.0.0.1", self.port, timeout=20)
        ask.request("PUT", "/json/new?about:blank")
        return Tab(self.port, json.loads(ask.getresponse().read())["webSocketDebuggerUrl"])

    def close(self):
        try:
            ask = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
            ask.request("GET", "/json/version")
            Tab(self.port, json.loads(ask.getresponse().read())["webSocketDebuggerUrl"]).ask("Browser.close")
            self.program.wait(6)
        except Exception:
            self.program.kill()


class Tab:
    def __init__(self, port, address):
        self.asked = 0
        self.line = socket.create_connection(("127.0.0.1", port), 30)
        key = base64.b64encode(os.urandom(16)).decode()
        self.line.sendall((f"GET {urlparse(address).path} HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
                           f"Sec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n").encode())
        self.replies = self.line.makefile("rb")
        while self.replies.readline().strip():
            pass

    def ask(self, method, **settings):
        self.asked += 1
        body = json.dumps({"id": self.asked, "method": method, "params": settings}).encode()
        size = len(body)
        length = bytes([128 | size]) if size < 126 else bytes([254]) + struct.pack(">H", size) if size < 65536 else bytes([255]) + struct.pack(">Q", size)
        self.line.sendall(b"\x81" + length + bytes(4) + body)
        while True:
            reply = json.loads(self.read())
            if reply.get("id") == self.asked:
                if "error" in reply:
                    raise RuntimeError(reply["error"]["message"])
                return reply["result"]

    def read(self):
        message = b""
        while True:
            first, size = self.replies.read(2)
            size &= 127
            if size > 125:
                size = struct.unpack(">H", self.replies.read(2))[0] if size == 126 else struct.unpack(">Q", self.replies.read(8))[0]
            part = self.replies.read(size)
            if first & 15 < 3:
                message += part
                if first & 128:
                    return message

    def run(self, code):
        answer = self.ask("Runtime.evaluate", expression=code, awaitPromise=True, returnByValue=True)
        if "exceptionDetails" in answer:
            raise RuntimeError("the page had a problem")
        return answer["result"].get("value")


def settle(tab):
    """Wait until the first screen stops changing. Some pages show gray boxes for a few seconds first."""
    end, last = time.time() + 9, ""
    while time.time() < end:
        time.sleep(1.1)
        now = tab.ask("Page.captureScreenshot", format="jpeg", quality=12)["data"]
        if now == last and tab.run("(document.body ? document.body.innerText : '').length") > 250:
            return
        last = now


def visit(browser, address):
    """Open one website, wait for it to settle, measure it and take one picture of the first screen."""
    bare = re.sub(r"^https?://", "", address, flags=re.I)
    tries = [address, "http://" + bare] if address.lower().startswith("https://") else [address] if address.lower().startswith("http://") else ["https://" + bare, "http://" + bare]
    tab = browser.tab()
    try:
        tab.ask("Emulation.setDeviceMetricsOverride", width=W, height=H, deviceScaleFactor=1, mobile=True)
        tab.ask("Emulation.setUserAgentOverride", userAgent=AGENT)
        tab.ask("Emulation.setTouchEmulationEnabled", enabled=True)
        began, problem = time.time(), ""
        for url in tries:
            problem = tab.ask("Page.navigate", url=url).get("errorText", "")
            if not problem or problem == "net::ERR_ABORTED":
                problem = ""
                break
        if problem:
            return {"error": problem.replace("net::ERR_", "").replace("_", " ").lower()}
        try:
            wait_for(lambda: tab.run("document.readyState === 'complete'"), 14, "")
        except RuntimeError:
            pass
        loaded = time.time() - began
        settle(tab)
        found = tab.run(READ)
        if found["at"].startswith(("chrome-error:", "about:")):
            return {"error": "the browser showed its own warning page"}
        found["seconds"] = round(loaded, 1)
        found["no lock"] = found["at"].startswith("http://")
        found["picture"] = tab.ask("Page.captureScreenshot", format="jpeg", quality=72)["data"]
        return found
    except Exception as problem:
        return {"error": str(problem)[:80] or "it took too long"}
    finally:
        try:
            tab.ask("Page.close")
        except Exception:
            pass


def report(number, address, r):
    """Say only what was measured. Claude looks at the picture before it decides anything."""
    print(f"\n{number}. {address}")
    if r.get("error"):
        print(f"   DIDN'T OPEN, tried twice: {r['error']}. Don't rate it. Check that the address is really theirs, and try again another day.")
        return
    wants, got = (urlparse(a if "//" in a else "//" + a).netloc.replace("www.", "") for a in (address, r["at"]))
    if r["status"] in (401, 403, 406, 429, 503) or (r["words"] < 900 and BLOCKED.search(r["title"] + " " + r["start"])):
        print("   COULDN'T CHECK: this site blocks tools like this one. It probably works fine for people. Open it on a real phone.")
        return
    if r["status"] >= 400:
        print(f"   SITE ISN'T WORKING: it answered with error {r['status']}. Don't rate it. Try again another day.")
        return
    print(f"   Title: {r['title'] or '(none)'}")
    print(f"   Starts with: {r['start'] or '(no words)'}")
    if wants != got:
        print(f"   WENT SOMEWHERE ELSE: {got}. Make sure that's still them.")
    if r["words"] < 1500 and PARKED.search(r["title"] + " " + r["start"]):
        print("   LOOKS PARKED, FOR SALE OR SUSPENDED. Not a working website, so don't call it a bad one.")
        return
    if r.get("no lock"):
        print("   No secure lock: it only opens on http, so some phones warn people before they see it.")
    if r["scale"] > 1.15:
        print(f"   Too wide for a phone: it shows up {r['scale']:.1f} times smaller than it should, so people have to zoom.")
    if r["text"] and r["text"] < 11:
        print(f"   Small words: about {r['text']:.0f} pixels on a phone. 16 is normal.")
    call, other = r["call"], r["other"]
    where = lambda x: "on the first screen" if x["top"] < 0.97 or x["pinned"] else "about a screen down" if x["top"] < 1.5 else f"about {x['top']:.0f} screens down"
    print("   Tap to call or text: " + (f"{where(call)} (“{call['text']}”)" if call else f"the number {r['number']} is there, but it isn't set up as a link. Some phones call it anyway, so tap it on a real phone before you say anything" if r["number"] else "no number found in the words on this page. Look at the picture, because it might be part of an image"))
    print("   Other button: " + (f"“{other['text']}”, {where(other)}" if other else "none to book, call, write or get directions"))
    if r["year"] and r["year"] <= time.localtime().tm_year - 3:
        print(f"   Year at the bottom: {r['year']}. That alone doesn't mean much.")
    if r["seconds"] > 6:
        print(f"   Took {r['seconds']:.0f} seconds to load here.")
    if r["words"] < 80:
        print("   Almost no words came back. Look at the picture, and open it yourself before you say anything.")


def main():
    args = sys.argv[1:]
    if len(args) < 2:
        sys.exit(__doc__)
    folder = Path(args[0]).resolve()
    sites = [s.strip() for s in Path(args[2]).read_text(encoding="utf-8").splitlines() if s.strip() and not s.startswith("#")] if args[1] == "--file" else args[1:]
    sites = list(dict.fromkeys(sites))[:24]
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    program = find_browser()
    if not program:
        sys.exit("I couldn't find Chrome, Edge, Brave or Chromium. Open the best ones in your own browser tool at phone size.")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
        browser = Browser(program, profile)
        try:
            with ThreadPoolExecutor(LANES) as pool:
                results = list(pool.map(lambda s: visit(browser, s), sites))
                again = [i for i, r in enumerate(results) if r.get("error")]  # a slow website isn't a dead one, so try those once more
                for i, r in zip(again, pool.map(lambda i: visit(browser, sites[i]), again)):
                    results[i] = r
            for i, (site, r) in enumerate(zip(sites, results), 1):
                report(i, site, r)
            seen = [(i, s, r) for i, (s, r) in enumerate(zip(sites, results), 1) if r.get("picture")]
            if seen:
                (folder / "phones").mkdir(parents=True, exist_ok=True)
                for _, s, r in seen:
                    name = re.sub(r"[^a-z0-9.-]", "", re.sub(r"^(https?://)?(www[.])?", "", s.lower()).split("/")[0])
                    (folder / "phones" / f"{name}.jpg").write_bytes(base64.b64decode(r["picture"]))
                across = min(5, len(seen))
                w, h = 250, 541
                cards = "".join(f"<figure><figcaption>{i}. {re.sub(r'^(https?://)?(www[.])?', '', s).split('/')[0][:30]}</figcaption><img src='data:image/jpeg;base64,{r['picture']}'></figure>" for i, s, r in seen)
                page = (f"<style>*{{margin:0;box-sizing:border-box}}body{{background:#e6e6ea;display:grid;grid-template-columns:repeat({across},{w}px);gap:18px;padding:18px;font:600 15px system-ui}}"
                        f"figcaption{{height:28px;overflow:hidden;white-space:nowrap}}img{{display:block;width:{w}px;height:{h}px;border-radius:18px;border:5px solid #111;background:#fff}}</style>{cards}")
                tab = browser.tab()
                tab.ask("Emulation.setDeviceMetricsOverride", width=across * (w + 18) + 18, height=-(-len(seen) // across) * (h + 46) + 18, deviceScaleFactor=1, mobile=False)
                tab.run(f"document.documentElement.innerHTML = {json.dumps(page)}; Promise.all([...document.images].map(i => i.decode().catch(() => 0))).then(() => true)")
                folder.mkdir(parents=True, exist_ok=True)
                (folder / "phones.jpg").write_bytes(base64.b64decode(tab.ask("Page.captureScreenshot", format="jpeg", quality=82)["data"]))
                print(f"\nphones.jpg has the first screen of all {len(seen)} that opened, numbered like this list. Look at every one before you rate it.")
        finally:
            browser.close()


if __name__ == "__main__":
    main()
