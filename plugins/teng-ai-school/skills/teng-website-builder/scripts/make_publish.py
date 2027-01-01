#!/usr/bin/env python3
"""Make a clean folder to put online: the page and only the files it uses.

  python make_publish.py path/to/folder

Leaves out facts.txt, look.txt, page-plan.txt, the original film and any photo the page doesn't show.
"""
import re, shutil, sys
from pathlib import Path


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    html = root / "index.html"
    if not html.exists():
        sys.exit(f"There's no index.html in {root}.")
    raw = html.read_text(encoding="utf-8")
    page = re.sub(r"<!--.*?-->", "", raw, flags=re.S)
    if "[[" in page:
        sys.exit("The page still has blanks in it. Fill those in first.")
    used = set(re.findall(r'(?:src|href|poster|content)="([^"#?]+)', page)) | set(re.findall(r"url\(['\"]?([^'\")#?]+)", page))
    wanted = {f for f in used if not re.match(r"(https?:|data:|mailto:|tel:|sms:|//)", f) and (root / f).is_file()}
    for tag in re.findall(r"<[^>]*data-film=[^>]*>", page):
        kind = (re.search(r'data-type="(\w+)"', tag) or [0, "webp"])[1]
        for folder, frames in (("data-film", "data-frames"), ("data-film-small", "data-frames-small")):
            where, count = re.search(folder + r'="([^"]+)"', tag), re.search(frames + r'="(\d+)"', tag) or re.search(r'data-frames="(\d+)"', tag)
            if where and count:
                wanted |= {f"{where[1].rstrip('/')}/{i:03d}.{kind}" for i in range(1, int(count[1]) + 1)}
    # Once the page is online, og:image is a full web address. The photo it points to still has to be in the folder.
    share = re.search(r'property="og:image" content="([^"]+)"', page)
    photo = re.sub(r"^https?://[^/]+/", "", re.split(r"[?#]", share[1])[0]) if share else ""
    if photo and (root / photo).is_file():
        wanted.add(photo)
    out = root / "publish"
    if out.exists():
        shutil.rmtree(out)
    out.mkdir()
    (out / "index.html").write_text(page, encoding="utf-8", newline="\n")
    missing = []
    for f in sorted(wanted):
        if not (root / f).is_file():
            missing.append(f)
            continue
        (out / f).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(root / f, out / f)
    files = [p for p in out.rglob("*") if p.is_file()]
    print(f"publish is ready: {len(files)} files, {sum(p.stat().st_size for p in files) / 1e6:.1f} MB.")
    for p in sorted(out.iterdir()):
        print("  -", p.name + ("/" if p.is_dir() else ""))
    if missing:
        print("MISSING, so the page will look broken:", ", ".join(missing[:6]))
        sys.exit(1)
    if photo and not (out / photo).is_file():
        print(f"The photo for texted links isn't in this folder: {photo}. Put it back, or point og:image at one that's here.")
    if share and not share[1].startswith("http"):
        print("After it's online, change og:image to the full web address of that photo, so links you text show the picture.")


if __name__ == "__main__":
    main()
