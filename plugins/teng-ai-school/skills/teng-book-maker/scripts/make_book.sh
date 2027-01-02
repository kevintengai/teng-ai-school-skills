#!/bin/bash
# Makes the book. For Mac, Linux, and Windows with Git Bash. On Windows without it, use make_book.ps1.
#
#   bash make_book.sh cover  "my book folder"    a picture of the book with its cover, before a word is written
#   bash make_book.sh plan   "my book folder"    the whole plan on one page, from plan.txt
#   bash make_book.sh check  "my book folder"    lays out the pages, lists what to fix, and saves every page as pictures and as one file to read
#   bash make_book.sh all    "my book folder"    everything above, plus the files to upload to Amazon
#
# Needs Chrome, Edge, Brave or Chromium. There's nothing to install, and nothing leaves this computer. The fonts are in the skill.
what="$1"; book="$2"
case "$what" in cover|plan|check|all) ;; *) echo 'Say what to make: cover, plan, check or all. Then the book folder.'; exit 1 ;; esac
[ -f "$book/book.txt" ] || { echo "There's no book.txt in \"$book\"."; exit 1; }
here="$(cd "$(dirname "$0")/.." && pwd)"; book="$(cd "$book" && pwd)"
if command -v cygpath >/dev/null 2>&1; then here="$(cygpath -m "$here")"; book="$(cygpath -m "$book")"; fi

find_browser() {
  for b in "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge" "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser" "/Applications/Chromium.app/Contents/MacOS/Chromium" \
    "$HOME/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" "$PROGRAMFILES/Google/Chrome/Application/chrome.exe" "$PROGRAMFILES (x86)/Google/Chrome/Application/chrome.exe" "$LOCALAPPDATA/Google/Chrome/Application/chrome.exe" \
    "$PROGRAMFILES (x86)/Microsoft/Edge/Application/msedge.exe" "$PROGRAMFILES/Microsoft/Edge/Application/msedge.exe"; do [ -x "$b" ] && { echo "$b"; return; }; done
  for b in google-chrome google-chrome-stable chromium chromium-browser microsoft-edge brave-browser; do command -v "$b" && return; done
  for b in /opt/pw-browsers/chromium*/chrome-linux*/chrome "$HOME"/.cache/ms-playwright/chromium*/chrome-linux*/chrome; do [ -x "$b" ] && { echo "$b"; return; }; done
}
browser="${BOOK_BROWSER:-$(find_browser)}"
[ -n "$browser" ] || { echo "I need Chrome or Edge to make the book, and I can't find one on this computer."; exit 1; }

encode() { # spaces, accents and brackets in folder names
  local LC_ALL=C s="$1" o="" c i; for ((i = 0; i < ${#s}; i++)); do c="${s:i:1}"; case "$c" in [a-zA-Z0-9/._~:-]) o="$o$c" ;; *) o="$o$(printf '%%%02X' $(($(printf '%d' "'$c") & 255)))" ;; esac; done; printf '%s' "$o"
}
slash() { case "$1" in /*) printf 'file://%s' "$1" ;; *) printf 'file:///%s' "$1" ;; esac; }
engine="$(slash "$(encode "$here")")/assets/engine/maker.html"; folder="$(encode "$(slash "$(encode "$book")")")"
tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT; native="$tmp"; command -v cygpath >/dev/null 2>&1 && native="$(cygpath -m "$tmp")"
n=0
run() { # run <mode and settings> <browser settings...>
  local q="$1"; shift; n=$((n + 1)); local extra=""; [ "$(id -u 2>/dev/null)" = 0 ] && extra="--no-sandbox"
  "$browser" --headless=new --disable-gpu --no-first-run --no-default-browser-check --allow-file-access-from-files --hide-scrollbars --disable-pdf-tagging --no-pdf-header-footer --mute-audio $extra \
    --user-data-dir="$native/p$n$RANDOM" --virtual-time-budget=120000 "$@" "$engine?mode=$q&book=$folder" 2>/dev/null
}
between() { awk '/=====END=====/{on=0} on{print} /=====BEGIN=====/{on=1}' | sed -e 's/&lt;/</g' -e 's/&gt;/>/g' -e 's/&amp;/\&/g'; }
fresh() { rm -f "$1" 2>/dev/null; [ -e "$1" ] || return 0; echo "$(basename "$1") is open in another window. Close it, then run this again."; exit 1; }
mkdir -p "$book/checks"
plan() { n=90; [ ! -f "$book/plan.txt" ] || run plan --window-size=1600,1000 --force-device-scale-factor=1.5 --screenshot="$book/checks/my-plan.png" >/dev/null; } # it has the cover on it and the chapters that are written, so it's made again every time

if [ "$what" = plan ]; then
  [ -f "$book/plan.txt" ] || { echo "There's no plan.txt in \"$book\" yet."; exit 1; }
  plan & n=1; run plan-check --window-size=1600,1000 --dump-dom > "$tmp/plan.txt"; wait
  between < "$tmp/plan.txt"; echo; echo "checks/my-plan.png is the whole plan on one page."; exit 0
fi

if [ "$what" = cover ]; then
  pages="$(sed -n 's/^PAGES: //p' "$book/checks/report.txt" 2>/dev/null | head -1)"; [ "${pages:-0}" -ge 24 ] || pages=60
  n=1; run my-book --window-size=1200,900 --force-device-scale-factor=1.5 --screenshot="$book/checks/my-book.png" >/dev/null &
  n=3; run "cover-check&pages=$pages" --dump-dom > "$tmp/cover.txt" &
  plan &
  n=2; run "cover-see&pages=$pages" --window-size=1400,940 --force-device-scale-factor=1.3 --screenshot="$book/checks/cover.png" >/dev/null; wait
  between < "$tmp/cover.txt"; echo; echo "checks/my-book.png is a picture of the book on a table. checks/cover.png is the whole cover, back and front."; exit 0
fi

run report --dump-dom | between > "$book/checks/report.txt"
cat "$book/checks/report.txt"; pages="$(sed -n 's/^PAGES: //p' "$book/checks/report.txt" | head -1)"
[ -n "$pages" ] || { echo "The book didn't come out. Read the lines above."; exit 1; }
fresh "$book/checks/my pages.pdf"; rm -f "$book"/checks/pages-*.png; i=1; at=1
run inside --print-to-pdf="$book/checks/my pages.pdf" >/dev/null &
plan &
while [ $at -le "$pages" ]; do
  run "sheet&from=$at" --window-size=1500,1120 --screenshot="$book/checks/pages-$(printf '%02d' $i).png" >/dev/null &
  [ $((i % 5)) = 0 ] && wait; [ $at = 1 ] && at=8 || at=$((at + 8)); i=$((i + 1))
done; wait
echo; [ $i = 2 ] && echo "checks/pages-01.png shows every page. checks/my pages.pdf is the same pages, big enough to read." || echo "checks/pages-01.png to pages-$(printf '%02d' $((i - 1))).png show every page, eight at a time. checks/my pages.pdf is the same pages, big enough to read."
[ "$what" = check ] && exit 0

out="$book/upload to amazon"; mkdir -p "$out"; for f in paperback-inside.pdf paperback-cover.pdf kindle-book.epub kindle-cover.jpg; do fresh "$out/$f"; done
cp "$book/checks/my pages.pdf" "$out/paperback-inside.pdf"
run my-book --window-size=1200,900 --force-device-scale-factor=1.5 --screenshot="$book/checks/my-book.png" >/dev/null &
run "cover-see&pages=$pages" --window-size=1400,940 --force-device-scale-factor=1.3 --screenshot="$book/checks/cover.png" >/dev/null &
run kindle-cover --window-size=1600,2560 --screenshot="$out/kindle-cover.jpg" >/dev/null &
run kindle --dump-dom > "$tmp/kindle.txt" &
run "cover-art&pages=$pages" --window-size=1900,1120 --force-device-scale-factor=3.2 --screenshot="$book/checks/cover-art.png" >/dev/null; wait
run "cover&pages=$pages" --print-to-pdf="$out/paperback-cover.pdf" >/dev/null
between < "$tmp/kindle.txt" > "$tmp/kindle.b64"
if head -3 "$tmp/kindle.b64" | grep -q -E 'PROBLEMS|STOPPED'; then echo "The Kindle book didn't come out:"; head -20 "$tmp/kindle.b64"; else grep -E '^[A-Za-z0-9+/=]+$' "$tmp/kindle.b64" > "$tmp/k"; base64 -d < "$tmp/k" > "$out/kindle-book.epub" 2>/dev/null || base64 -D < "$tmp/k" > "$out/kindle-book.epub"; fi
rm -f "$book/checks/cover-art.png"
echo; if grep -q '^FIX THESE' "$book/checks/report.txt"; then echo "NOT READY TO UPLOAD YET. Fix the list under FIX THESE, then run this again. The files so far are in \"upload to amazon\""; else echo "READY TO UPLOAD, in the folder \"upload to amazon\""; fi; for f in paperback-inside.pdf paperback-cover.pdf kindle-book.epub kindle-cover.jpg; do if [ -s "$out/$f" ]; then echo "  $f  ($(($(wc -c < "$out/$f") / 1024)) KB)"; else echo "  $f is MISSING"; fi; done
