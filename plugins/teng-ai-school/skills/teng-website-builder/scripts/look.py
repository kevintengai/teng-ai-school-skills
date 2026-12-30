#!/usr/bin/env python3
"""See the page the way a visitor does. Scrolls it at phone size and at computer size and saves one sheet for each.

  python look.py path/to/folder

Saves checks/phone.png and checks/computer.png. Takes about 20 seconds.
Needs Python, and Chrome, Edge, Brave or Chromium on this computer. Nothing is sent anywhere.
"""
import functools, json, os, shutil, subprocess, sys, tempfile, threading, time
from concurrent.futures import ThreadPoolExecutor
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

SCROLL = b"""<script>
addEventListener('load', () => {
  const share = Number(new URLSearchParams(location.search).get('at'));
  let step = 0;
  const go = () => {
    scrollTo({ top: (document.documentElement.scrollHeight - innerHeight) * share * Math.min(1, ++step / 10), behavior: 'instant' });
    if (step < 14) setTimeout(go, 60);
  };
  setTimeout(go, 500);
  if (!share) setTimeout(async () => {
    const found = await (await fetch('/_check')).text();
    fetch('/_found', { method: 'POST', body: JSON.stringify((0, eval)(found)) });
  }, 1600);
});
</script></body>"""
DOT = b"GIF89a\x01\x00\x01\x00\x80\x00\x00\x00\x00\x00\xff\xff\xff!\xf9\x04\x01\x00\x00\x00\x00,\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02D\x01\x00;"
SIZES = (("phone", 390, 844, 10, 5, 0.62), ("computer", 1440, 900, 9, 3, 0.44))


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


class Server(ThreadingHTTPServer):
    request_queue_size = 256  # several browsers ask for hundreds of film pictures at once
    daemon_threads = True


class Handler(SimpleHTTPRequestHandler):
    shots, found = None, []

    def log_message(self, *args):
        pass

    def reply(self, body, kind):
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        url = urlparse(self.path)
        ask = {k: v[0] for k, v in parse_qs(url.query).items()}
        try:
            if url.path == "/index.html" and "at" in ask:
                page = (Path(self.directory) / "index.html").read_bytes()
                self.reply(page.replace(b"</body>", SCROLL), "text/html; charset=utf-8")
            elif url.path == "/_screen":  # a frame of the exact size: browser windows won't go as narrow as a phone
                self.reply(f"<!doctype html><style>*{{margin:0;border:0}}</style><iframe src='/index.html?at={ask['at']}' width='{ask['w']}' height='{ask['h']}' style='display:block'></iframe>"
                           f"<img src='/_wait' style='position:absolute;left:-9px'>".encode(), "text/html")
            elif url.path == "/_wait":  # the browser takes its picture once everything has loaded, so this holds it until the page has settled
                time.sleep(4.2)
                self.reply(DOT, "image/gif")
            elif url.path == "/_check":
                self.reply((Path(__file__).parent / "check_in_browser.js").read_bytes(), "text/javascript")
            elif url.path.startswith("/_shot/"):
                self.reply((self.shots / Path(url.path).name).read_bytes(), "image/png")
            elif url.path == "/_sheet":
                name, _, h, _, across, scale = next(s for s in SIZES if s[0] == ask["name"])
                width, height = round(next(s for s in SIZES if s[0] == name)[1] * scale), round(h * scale)
                cells = "".join(f"<div><img src='/_shot/{f.name}'></div>" for f in sorted(self.shots.glob(f"{name}*.png")))
                self.reply(f"<!doctype html><style>*{{margin:0}}body{{background:#d9d9de;display:grid;grid-template-columns:repeat({across},{width}px);gap:10px;padding:10px}}"
                           f"div{{height:{height}px;overflow:hidden}}img{{height:{height}px}}</style>{cells}".encode(), "text/html")
            else:
                super().do_GET()
        except (BrokenPipeError, ConnectionError):
            pass


    def do_POST(self):
        self.found.append(json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0)))))
        self.reply(b"ok", "text/plain")


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    if not (root / "index.html").exists():
        sys.exit(f"There's no index.html in {root}.")
    browser = find_browser()
    if not browser:
        sys.exit("I couldn't find Chrome, Edge, Brave or Chromium. Use your own browser tool, or ask them to look at the page.")
    out = root / "checks"
    out.mkdir(exist_ok=True)

    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as work:
        Handler.shots = Path(work)
        server = Server(("127.0.0.1", 0), functools.partial(Handler, directory=str(root)))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        here = f"http://127.0.0.1:{server.server_port}"

        def shoot(job):
            address, picture, w, h = job
            with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
                try:
                    subprocess.run([browser, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--mute-audio", "--no-first-run", "--no-default-browser-check",
                                    f"--user-data-dir={profile}", f"--window-size={w},{h}", f"--screenshot={picture}", here + address], capture_output=True, timeout=45)
                except subprocess.TimeoutExpired:
                    pass

        jobs = [(f"/_screen?at={i / (stops - 1):.4f}&w={w}&h={h}", Path(work) / f"{name}{i:02d}.png", max(w, 600), h)
                for name, w, h, stops, _, _ in SIZES for i in range(stops)]
        with ThreadPoolExecutor(5) as pool:
            list(pool.map(shoot, jobs))
        for name, w, h, _, across, scale in SIZES:
            taken = len(list(Path(work).glob(f"{name}*.png")))
            picture = out / f"{name}.png"
            picture.unlink(missing_ok=True)
            if taken:
                shoot((f"/_sheet?name={name}", picture, across * (round(w * scale) + 10) + 10, -(-taken // across) * (round(h * scale) + 10) + 10))
            print(f"checks/{name}.png: {taken} screens from top to bottom, read left to right" if picture.exists() else f"The {name} picture didn't come out. Use your own browser tool for that size.")
        for result in sorted(Handler.found, key=lambda r: int(r["size"].split()[0])):
            problems = result["problems"]
            print(f"At {result['size']}: " + ("nothing cut off, too small or missing" if problems == "none" else "\n  - " + "\n  - ".join(dict.fromkeys(problems))))
        server.shutdown()


if __name__ == "__main__":
    main()
