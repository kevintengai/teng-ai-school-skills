#!/bin/bash
# The game tool for a Mac (and Linux). Nothing to install: it uses the browser that's already here (Chrome, Edge or Brave).
#   check <folder>        make it, let it play itself, print what it found, and save checks/screens.png
#   open  <folder>        open the game on their screen, and remember this version as one they've seen
#   open  <folder> send   open the folder that goes online. open <folder> sign opens the printed sign, sticker opens the sticker
#   open  <folder> 5      only look at version 5. Nothing changes
#   back  <folder>        go back to what they saw before this. Do it again to go back further
#   back  <folder> 5      bring back version 5
#   versions <folder>     list them: the number, the time, the look, what moves around, and which ones they've seen
#   send  <folder>        check it, then put what goes online in a folder called send (and game.zip for itch.io)
#   sign  <folder>        make sign.pdf for a wall and sticker.png for a sticker, with the code people scan (needs online: in game.js)
#   make  <folder>        only put game.js and the engine together into index.html
#   looks                 open the picture of the looks, so they can point at one
do="${1:-help}"; here="$(cd "$(dirname "$0")" && pwd)"; engine="$here/../assets/engine"
[ -d "${2:-.}" ] || { echo "There's no folder at ${2}."; exit 1; }
dir="$(cd "${2:-.}" && pwd)"; game="$dir/game.js"; page="$dir/index.html"; old="$dir/older versions"
work="$(mktemp -d "${TMPDIR:-/tmp}/game.XXXXXX")"; trap 'sleep .2; rm -rf "$work"' EXIT

pictures() {
  local f kind size list="" name; [ -d "$dir/pictures" ] || return 0
  for f in "$dir/pictures"/*; do
    [ -f "$f" ] || continue; name="$(basename "$f")"
    case "$(printf %s "${name##*.}" | tr 'A-Z' 'a-z')" in png) kind=image/png;; jpg|jpeg) kind=image/jpeg;; webp) kind=image/webp;; gif) kind=image/gif;; svg) kind=image/svg+xml;; *) continue;; esac
    size=$(wc -c < "$f" | tr -d ' '); if [ "$size" -gt 1536000 ]; then echo "LEFT OUT $name: it's $((size / 1048576)) MB. Make it smaller than 1.5 MB first." >&2; continue; fi
    [ -n "$list" ] && printf ,; [ -z "$list" ] && printf '<script>window.PICTURES={'; list=1; printf '"%s":"data:%s;base64,' "${name//\"/}" "$kind"; base64 < "$f" | tr -d '\r\n'; printf '"'
  done; [ -n "$list" ] && printf '}</script>'; return 0
}
# Every version that passed the check is kept as "3.js", and order.txt lists the ones they've seen, oldest first. Nothing is ever deleted.
log="$old/order.txt"; address="online[[:space:]]*:[[:space:]]*['\"\`][^'\"\`]*['\"\`]"
plain() { sed -E "s/$address[[:space:]]*,?//" "$1" | tr -d '\r' | tr -s '[:space:]' ' '; }   # the address it's online at isn't a change anybody would notice
versions() { ls "$old" 2>/dev/null | sed -n 's/^\([0-9][0-9]*\)\.js$/\1/p' | sort -n; }
keep() {   # keep <seen or nothing>   kept is the number of this version
  local n now; kept=""; now="$(plain "$game")"; for n in $(versions); do [ "$(plain "$old/$n.js")" = "$now" ] && kept="$n"; done
  if [ -z "$kept" ]; then mkdir -p "$old"; kept="$(versions | tail -n 1)"; kept=$(( ${kept:-0} + 1 )); cp "$game" "$old/$kept.js"; fi
  if [ -n "$1" ] && [ "$(tail -n 1 "$log" 2>/dev/null)" != "$kept" ]; then echo "$kept" >> "$log"; fi; return 0
}
make_game() {   # make_game <where to> <file with the title and the link picture>
  [ -f "$game" ] || { echo "There's no game.js in $dir yet."; exit 1; }
  pictures > "$work/pics"; : > "$work/none"
  awk -v pics="$work/pics" -v about="${2:-}" 'about != "" && /<title>My game<\/title>/ { next } /<!--about-->/ { if (about != "") { while ((getline l < about) > 0) print l; next } } /<!--pictures-->/ { got = 0; while ((getline l < pics) > 0) { print l; got = 1 } if (!got) print ""; next } { print }' "$engine/top.html" > "$work/page"
  cat "$game" "$engine/bottom.html" >> "$work/page"; cp "$work/page" "${1:-$page}"
}
find_browser() {
  local p; [ -n "$GAME_BROWSER" ] && { echo "$GAME_BROWSER"; return; }
  for p in "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" "$HOME/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge" "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser" "/Applications/Chromium.app/Contents/MacOS/Chromium" "/Applications/Arc.app/Contents/MacOS/Arc" "/c/Program Files/Google/Chrome/Application/chrome.exe" "/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"; do [ -x "$p" ] && { echo "$p"; return; }; done
  for p in google-chrome google-chrome-stable chromium chromium-browser microsoft-edge brave-browser; do command -v "$p" >/dev/null 2>&1 && { command -v "$p"; return; }; done
  for p in "$HOME"/.cache/ms-playwright/chromium*/chrome-linux*/{chrome,headless_shell} /opt/pw-browsers/chromium*/chrome-linux*/{chrome,headless_shell} "$HOME"/Library/Caches/ms-playwright/chromium*/chrome-mac*/*.app/Contents/MacOS/*; do [ -x "$p" ] && { echo "$p"; return; }; done
}
real() { if command -v cygpath >/dev/null 2>&1; then cygpath -m "$1"; else printf %s "$1"; fi; }
address() {   # the file as a web address, with the spaces and accents written the way a browser wants them
  local s o="" c i n; s="$(real "$1")"; local LC_ALL=C; case "$s" in /*) ;; *) s="/$s";; esac
  for ((i = 0; i < ${#s}; i++)); do c="${s:i:1}"; case "$c" in [a-zA-Z0-9/._~:-]) o="$o$c";; *) printf -v n '%d' "'$c"; printf -v c '%%%02X' $((n & 255)); o="$o$c";; esac; done; printf 'file://%s' "$o"
}
show() { if [ ! -e "$1" ]; then echo "There's no $(basename "$1") yet. Make it first."; return; fi; if [ -n "$GAME_NO_SCREEN" ]; then :; elif command -v open >/dev/null 2>&1; then open "$1"; elif command -v xdg-open >/dev/null 2>&1; then xdg-open "$1" >/dev/null 2>&1; else cmd.exe //c start "" "$(real "$1")"; fi; echo "Opened $1"; }
look() {   # look <hash> <seconds> <browser options>   prints the page if --dump-dom was asked for
  local hash="$1" max="$2" me pid i root=""; shift 2; me="$work/r$hash$RANDOM"; mkdir -p "$me"; [ "$(id -u)" = 0 ] && root="--no-sandbox"
  "$browser" --headless=new --disable-gpu --disable-breakpad --disable-crash-reporter --no-first-run --no-default-browser-check --hide-scrollbars --mute-audio --use-mock-keychain --password-store=basic $root "--user-data-dir=$(real "$me/p")" "$@" "$(address "$page")#$hash" > "$me/out" 2>/dev/null < /dev/null & pid=$!
  for ((i = 0; i < max * 5; i++)); do kill -0 "$pid" 2>/dev/null || break; sleep .2; done; kill "$pid" 2>/dev/null; cat "$me/out"
}
part() { tr -d '\r' | awk -v id="$1" 'BEGIN { a = "<pre id=\"" id "\">" } { if (!on && (i = index($0, a))) { on = 1; $0 = substr($0, i + length(a)) } if (on) { if (j = index($0, "</pre>")) { print substr($0, 1, j - 1); exit } print } }' | sed 's/&lt;/</g; s/&gt;/>/g; s/&quot;/"/g; s/&nbsp;/ /g; s/&amp;/\&/g'; }
need_browser() { browser="$(find_browser)"; [ -n "$browser" ] || { echo "NO BROWSER FOUND. I need Chrome, Edge or Brave. Open index.html in your own browser tool with #check at the end of the address, and read the page."; exit 3; }; }
check_game() {
  need_browser; mkdir -p "$dir/checks"; rm -f "$dir/checks/screens.png"; look check 45 --dump-dom > "$work/check" & local a=$!; look check 45 --window-size=1500,1500 "--screenshot=$(real "$dir/checks/screens.png")" > /dev/null; wait $a; part report < "$work/check" > "$work/report"
  [ -s "$work/report" ] || { echo "THE CHECK DIDN'T FINISH. Open index.html with #check at the end of the address and look at the page."; return 1; }
  local good=0; grep -q 'TO FIX' "$work/report" || { good=1; keep; }   # saved before anything gets printed, in case somebody only reads the first line
  cat "$work/report"; echo; if [ -f "$dir/checks/screens.png" ]; then echo "PICTURES: $dir/checks/screens.png"; else echo "The pictures didn't come out. Use your own browser tool on index.html#check."; fi; [ "$good" = 1 ]
}
case "$do" in
  make) make_game; echo "Made $page";;
  check) make_game; check_game; true;;
  send)
    make_game; check_game || { echo; echo "NOT READY TO SEND. Fix those first."; exit 2; }
    mkdir -p "$dir/send"; look head 45 --dump-dom > "$work/h" & a=$!; look share 45 --window-size=1200,630 "--screenshot=$(real "$dir/send/share.jpg")" > /dev/null; wait $a; part head < "$work/h" > "$work/about"; make_game "$dir/send/index.html" "$work/about"
    rm -f "$dir/game.zip"; if command -v zip >/dev/null 2>&1; then (cd "$dir/send" && zip -q "../game.zip" *); fi; echo; echo "READY TO SEND: $dir/send"; (cd "$dir/send" && for f in *; do echo "  $f  $(( ($(wc -c < "$f") + 1023) / 1024 )) KB"; done); [ -f "$dir/game.zip" ] && echo "For itch.io: $dir/game.zip"; true;;
  sign) make_game; need_browser; rm -f "$dir/sign.pdf"; look sign 60 --no-pdf-header-footer "--print-to-pdf=$(real "$dir/sign.pdf")" > /dev/null; if [ -f "$dir/sign.pdf" ]; then mkdir -p "$dir/checks"; look sign 45 --window-size=816,1056 "--screenshot=$(real "$dir/checks/sign.png")" > /dev/null & a=$!; look sticker 45 --window-size=1500,1500 "--screenshot=$(real "$dir/sticker.png")" > /dev/null; wait $a; echo "SIGN: $dir/sign.pdf"; echo "STICKER: $dir/sticker.png"; echo "To look at the sign yourself: $dir/checks/sign.png"; grep -Eq "online[[:space:]]*:[[:space:]]*['\"\`]https?:" "$game" || echo "There's no code on it yet. Put the game's public address in online: in game.js first."; else echo "The sign didn't come out. Open index.html#sign and print it from there."; fi;;
  back)
    [ -f "$game" ] || { echo "There's no game.js in $dir yet."; exit 1; }; keep; here="$kept"; to="$(printf %s "$3" | tr -cd '0-9')"
    if [ -z "$to" ]; then
      seen="$(cat "$log" 2>/dev/null)"; while [ -n "$seen" ] && [ "$(printf '%s\n' "$seen" | tail -n 1)" = "$here" ]; do seen="$(printf '%s\n' "$seen" | sed '$d')"; done
      to="$(printf '%s\n' "$seen" | tail -n 1)"; [ -n "$to" ] || { echo "There's no older version to go back to."; exit 1; }; printf '%s\n' "$seen" > "$log"
    fi
    [ -f "$old/$to.js" ] || { echo "There's no version $to. These are kept: $(versions | tr '\n' ' ')"; exit 1; }
    now="$(grep -oE "$address" "$game" | head -n 1)"   # if it's online by now, the older one is too
    if [ -n "$now" ]; then sed -E "s/$address[[:space:]]*,?//" "$old/$to.js" | awk -v now="$now" '!done && match($0, /GAME[ \t]*=[ \t]*\{/) { $0 = substr($0, 1, RSTART + RLENGTH - 1) "\n  " now "," substr($0, RSTART + RLENGTH); done = 1 } { print }' > "$work/g"; else cat "$old/$to.js" > "$work/g"; fi
    cat "$work/g" > "$game"; make_game; echo "Back to version $to. Nothing was deleted. To undo this: back, the folder, then $here."; if [ -d "$dir/send" ]; then echo "The send folder, the sign and what's online didn't change."; fi;;
  versions)
    now=""; was=""; [ -f "$game" ] && now="$(plain "$game")"
    for n in $(versions); do
      f="$old/$n.js"; t="$(plain "$f")"; line="version $n, $(date -r "$f" '+%b %e, %l:%M %p' 2>/dev/null | tr -s ' ')"
      v="$(printf %s "$t" | sed -nE "s/.*[^a-zA-Z]look: ?'([^']+)'.*/\1/p")"; [ -n "$v" ] && line="$line, $v"; v="$(printf %s "$t" | sed -nE "s/.*[^a-zA-Z]walker: ?\{? ?(thing: ?)?'([^']+)'.*/\2/p")"; [ -n "$v" ] && line="$line, with a $v"
      case "$t" in *" levels:"*) line="$line, more than one level";; esac; tr -d '\r' < "$f" | grep -vE "$address" | sed 's/^[[:space:]]*//; s/[[:space:]]*$//' | grep . > "$work/v$n"; if [ -n "$was" ]; then new="$(grep -Fxv -f "$was" "$work/v$n" | head -n 1 | cut -c1-70 | sed 's/,*$//')"; if [ -n "$new" ]; then line="$line, new: $new"; else new="$(grep -Fxv -f "$work/v$n" "$was" | head -n 1 | cut -c1-70 | sed 's/,*$//')"; [ -n "$new" ] && line="$line, without: $new"; fi; fi; was="$work/v$n"
      grep -qx "$n" "$log" 2>/dev/null && line="$line, they saw it"; [ "$t" = "$now" ] && line="$line, THIS IS THE ONE THEY HAVE NOW"; echo "$line"
    done;;
  looks) show "$here/../assets/looks.jpg";;
  open) case "$3" in sign) show "$dir/sign.pdf";; send) show "$dir/send";; sticker) show "$dir/sticker.png";; [0-9]*) [ -f "$old/$3.js" ] || { echo "There's no version $3."; exit 1; }; now="$game"; game="$old/$3.js"; make_game "$old/version $3.html"; game="$now"; show "$old/version $3.html"; echo "They're only looking. Their game is still the one they had.";; *) make_game; keep seen; show "$page";; esac;;
  *) echo "Use: check, open, back, versions, looks, send, sign or make, then the folder.";;
esac
