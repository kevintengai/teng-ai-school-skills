#!/usr/bin/env python3
"""See the page the way a visitor does. Scrolls it at phone size and at computer size and saves one sheet for each.

  python look.py path/to/folder          saves checks/phone.png and checks/computer.png, in about 20 seconds
  python look.py path/to/folder share    saves photos/share.jpg, a picture of the first screen for texted links

Needs Python, and Chrome, Edge, Brave or Chromium on this computer. Nothing is sent anywhere.
"""
import base64, functools, http.client, json, os, shutil, socket, struct, subprocess, sys, tempfile, threading, time
from concurrent.futures import ThreadPoolExecutor
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

# name, width, height, how many stops on the way down, how many side by side on the sheet, how much smaller
SIZES = (("phone", 390, 844, 10, 5, 0.62), ("computer", 1440, 900, 9, 3, 0.44))
SCROLL = """(async () => {
  const wait = ms => new Promise(done => setTimeout(done, ms));
  const from = scrollY, to = (document.documentElement.scrollHeight - innerHeight) * SHARE;
  for (let step = 1; step <= 10; step++) { scrollTo({ top: from + (to - from) * step / 10, behavior: 'instant' }); await wait(40); }
  await wait(750);
})()"""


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


class Tab:
    """One hidden browser tab, driven over a connection that never leaves this computer."""

    def __init__(self, browser, profile):
        as_root = ["--no-sandbox"] if hasattr(os, "geteuid") and os.geteuid() == 0 else []
        self.program = subprocess.Popen(
            [browser, "--headless=new", "--remote-debugging-port=0", f"--user-data-dir={profile}", "--disable-gpu", "--hide-scrollbars", "--mute-audio",
             "--no-first-run", "--no-default-browser-check", "--use-mock-keychain", "--password-store=basic", *as_root, "about:blank"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.asked = 0
        port = self.wait_for(lambda: int((Path(profile) / "DevToolsActivePort").read_text().split("\n", 1)[0]), 40, "the browser didn't start")
        ask = http.client.HTTPConnection("127.0.0.1", port, timeout=20)
        ask.request("GET", "/json/list")
        address = next(tab["webSocketDebuggerUrl"] for tab in json.loads(ask.getresponse().read()) if tab["type"] == "page")
        self.line = socket.create_connection(("127.0.0.1", port), 60)
        key = base64.b64encode(os.urandom(16)).decode()
        self.line.sendall((f"GET {urlparse(address).path} HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
                           f"Sec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n").encode())
        self.replies = self.line.makefile("rb")
        while self.replies.readline().strip():
            pass

    @staticmethod
    def wait_for(look, seconds, problem):
        end = time.time() + seconds
        while time.time() < end:
            try:
                found = look()
                if found:
                    return found
            except (OSError, ValueError, RuntimeError):
                pass
            time.sleep(0.1)
        raise RuntimeError(problem)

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
            raise RuntimeError(answer["exceptionDetails"].get("text", "the page had a problem"))
        return answer["result"].get("value")

    def open(self, address, width, height):
        self.ask("Emulation.setDeviceMetricsOverride", width=width, height=height, deviceScaleFactor=1, mobile=width < 700)
        self.ask("Page.navigate", url=address)
        self.wait_for(lambda: self.run(f"location.href === {json.dumps(address)} && document.readyState === 'complete'"), 40, "the page didn't finish loading")

    def close(self):
        try:
            self.ask("Browser.close")
            self.program.wait(5)
        except Exception:
            self.program.kill()


def look(browser, here, out, size):
    name, w, h, stops, across, scale = size
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
        tab = Tab(browser, profile)
        try:
            tab.open(f"{here}/index.html", w, h)
            time.sleep(1.5)
            found = tab.run((Path(__file__).parent / "check_in_browser.js").read_text(encoding="utf-8"))
            shots = []
            for i in range(stops):
                tab.run(SCROLL.replace("SHARE", str(i / (stops - 1))))
                shots.append(tab.ask("Page.captureScreenshot", format="jpeg", quality=88)["data"])
            wide, tall = round(w * scale), round(h * scale)
            tab.open("about:blank", across * (wide + 10) + 10, -(-stops // across) * (tall + 10) + 10)
            sheet = (f"<style>*{{margin:0}}body{{background:#d9d9de;display:grid;grid-template-columns:repeat({across},{wide}px);gap:10px;padding:10px}}"
                     f"img{{display:block;width:{wide}px;height:{tall}px}}</style>" + "".join(f"<img src='data:image/jpeg;base64,{shot}'>" for shot in shots))
            tab.run(f"document.documentElement.innerHTML = {json.dumps(sheet)}; Promise.all([...document.images].map(picture => picture.decode())).then(() => true)")
            (out / f"{name}.png").write_bytes(base64.b64decode(tab.ask("Page.captureScreenshot", format="png")["data"]))
            return found
        finally:
            tab.close()


def share(browser, here, root):
    """The first screen at the size a text message shows, for pages with no photo of their own."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
        tab = Tab(browser, profile)
        try:
            tab.open(f"{here}/index.html", 1200, 630)
            tab.run("""(() => {
              document.querySelectorAll('.cue, .menu, .bar-links, .bar > .button').forEach(e => e.style.display = 'none');
              const tag = (document.querySelector('.footer')?.innerText.match(/Concept|Practice page/i) || [])[0];
              if (tag) document.body.insertAdjacentHTML('beforeend', `<b style="position:fixed;z-index:99;right:26px;bottom:14px;padding:7px 16px;border-radius:99px;background:#111;color:#fff;font:600 20px system-ui">${tag}</b>`);
            })()""")
            time.sleep(1.8)
            (root / "photos").mkdir(exist_ok=True)
            (root / "photos" / "share.jpg").write_bytes(base64.b64decode(tab.ask("Page.captureScreenshot", format="jpeg", quality=90)["data"]))
        finally:
            tab.close()


class Server(ThreadingHTTPServer):
    request_queue_size = 256  # a page with a film asks for a hundred pictures at once
    daemon_threads = True

    def handle_error(self, *args):
        pass


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    if not (root / "index.html").exists():
        sys.exit(f"There's no index.html in {root}.")
    browser = find_browser()
    if not browser:
        sys.exit("I couldn't find Chrome, Edge, Brave or Chromium. Use your own browser tool, or ask them to look at the page.")
    out = (root.parent if root.name == "publish" else root) / "checks"  # never leave pictures in the folder that goes online
    out.mkdir(exist_ok=True)
    server = Server(("127.0.0.1", 0), functools.partial(Quiet, directory=str(root)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    if "share" in sys.argv[2:]:
        share(browser, f"http://127.0.0.1:{server.server_port}", root)
        server.shutdown()
        print("photos/share.jpg is ready, 1200 x 630. Point og:image at it.")
        return

    def job(size):
        (out / f"{size[0]}.png").unlink(missing_ok=True)
        try:
            return look(browser, f"http://127.0.0.1:{server.server_port}", out, size)
        except Exception as problem:
            return problem

    with ThreadPoolExecutor(2) as pool:
        results = list(pool.map(job, SIZES))
    server.shutdown()
    for (name, _, _, stops, _, _), found in zip(SIZES, results):
        if isinstance(found, Exception):
            print(f"The {name} picture didn't come out ({found}). Use your own browser tool for that size.")
            continue
        print(f"checks/{name}.png: {stops} screens from top to bottom, read left to right")
        problems = found["problems"]
        print(f"At {found['size']}: " + ("nothing cut off, too small or missing" if problems == "none" else "\n  - " + "\n  - ".join(dict.fromkeys(problems))))


if __name__ == "__main__":
    main()
