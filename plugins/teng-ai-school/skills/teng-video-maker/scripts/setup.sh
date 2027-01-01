#!/bin/bash
# Sets up the video tools on a Mac (or Linux). Everything goes in one folder, teng-video-tools, inside your home folder.
# No admin password, no developer tools. To undo it, delete that folder.
#   bash setup.sh
set -e
tools="$HOME/teng-video-tools"
place="$tools/env"
py="$place/bin/python"
here="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$tools"

# Everybody gets the same parts, the ones that were tested. Test again before you change these.
tested="2027-01-01T00:00:00Z"

version="0.14.0"
case "$(uname -s)-$(uname -m)" in
  Darwin-arm64) name="uv-aarch64-apple-darwin"; want="9f29a3f22aff771cb5695eb5e3f77e359177e6d09ea0278b0aa3928ec6b63fb1" ;;
  Darwin-x86_64) name="uv-x86_64-apple-darwin"; want="07fdb9ee2c47f75a690aa112499a47795d16f4d4c6003e1fb039d129a7f75f45" ;;
  Linux-x86_64) name="uv-x86_64-unknown-linux-gnu"; want="" ;;
  Linux-aarch64) name="uv-aarch64-unknown-linux-gnu"; want="" ;;
  *) echo "I don't know this kind of computer."; exit 1 ;;
esac

if [ ! -x "$tools/uv" ]; then
  echo "1 of 4. Getting the installer (18 MB)"
  link="https://github.com/astral-sh/uv/releases/download/$version/$name.tar.gz"
  curl -fsSL "$link" -o "$tools/uv.tar.gz"
  [ -n "$want" ] || want="$(curl -fsSL "$link.sha256" | cut -d' ' -f1)"
  if command -v shasum >/dev/null; then got="$(shasum -a 256 "$tools/uv.tar.gz" | cut -d' ' -f1)"; else got="$(sha256sum "$tools/uv.tar.gz" | cut -d' ' -f1)"; fi
  if [ "$got" != "$want" ]; then rm -f "$tools/uv.tar.gz"; echo "That download didn't come through right. Run this again."; exit 1; fi
  mkdir -p "$tools/new"
  tar -xzf "$tools/uv.tar.gz" -C "$tools/new" --strip-components=1
  mv -f "$tools/new/uv" "$tools/uv"
  rm -rf "$tools/uv.tar.gz" "$tools/new"
fi

export UV_PYTHON_INSTALL_DIR="$tools/python" UV_CACHE_DIR="$tools/cache" UV_PYTHON_PREFERENCE=only-managed UV_NO_CONFIG=1
if [ -d "$place" ] && [ ! -f "$place/finished.txt" ]; then rm -rf "$place"; fi  # it got cut off last time
if [ ! -x "$py" ]; then
  echo "2 of 4. Getting Python, just for this (about 30 MB)"
  # On a Mac, this step calls install_name_tool, one of Apple's developer programs. If the Mac doesn't have those, a window
  # pops up asking to install them. It's only for people who build software, so this stands in for it and does nothing.
  mkdir -p "$tools/new"
  printf '#!/bin/bash\nexit 0\n' > "$tools/new/install_name_tool"
  chmod +x "$tools/new/install_name_tool"
  PATH="$tools/new:$PATH" "$tools/uv" venv --quiet --python 3.12 "$place"
  rm -rf "$tools/new"
fi
if [ -f "$place/finished.txt" ]; then echo "3 of 4. Checking the video tools"; else echo "3 of 4. Getting the video tools (about 130 MB)"; fi
"$tools/uv" pip install --quiet --python "$py" --only-binary :all: --exclude-newer "$tested" "faster-whisper==1.2.1" "numpy>=1.26,<3" "pillow>=11,<14" "imageio-ffmpeg>=0.6,<0.9"
echo "$tested" > "$place/finished.txt"

model="$tools/models/base.en"
if [ ! -f "$model/model.bin" ]; then
  echo "4 of 4. Getting the part that listens (about 150 MB)"
  PYTHONWARNINGS=ignore HF_HUB_VERBOSITY=error HF_HUB_DISABLE_PROGRESS_BARS=1 HF_HUB_DISABLE_TELEMETRY=1 "$py" -c "import sys; from faster_whisper.utils import download_model; download_model('base.en', output_dir=sys.argv[1])" "$model"
fi
rm -rf "$tools/cache"
"$py" "$here/video.py" ready
echo "Use this Python from now on: $py"
