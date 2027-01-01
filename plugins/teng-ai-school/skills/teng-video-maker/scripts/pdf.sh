#!/bin/bash
# Turns one of the pages into a PDF, next to it. It uses the browser that's already on the computer.
#   bash pdf.sh "/Users/you/their folder/price-list.html"
if [ ! -f "$1" ]; then echo "I can't find $1."; exit 1; fi
page="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"
pdf="${page%.html}.pdf"
browser=""
for app in "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge" "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser" "$HOME/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"; do
  if [ -x "$app" ]; then browser="$app"; break; fi
done
[ -n "$browser" ] || browser="$(command -v google-chrome || command -v chromium || command -v chromium-browser)"
if [ -z "$browser" ]; then echo "I can't find Chrome, Edge or Brave. Open the page in Safari, then choose File, Export as PDF."; exit 1; fi
own="$(mktemp -d)"
rm -f "$pdf"
"$browser" --headless=new --disable-gpu --no-first-run --no-pdf-header-footer --use-mock-keychain --password-store=basic --window-size=1296,1600 --virtual-time-budget=8000 --user-data-dir="$own" --print-to-pdf="$pdf" "$page" >/dev/null 2>&1 &
run=$!
for _ in $(seq 120); do kill -0 $run 2>/dev/null || break; sleep 0.5; done
kill $run 2>/dev/null
rm -rf "$own"
if [ -s "$pdf" ]; then echo "Done. $pdf"; else echo "The PDF didn't save. Open the page in Safari, then choose File, Export as PDF."; exit 1; fi
