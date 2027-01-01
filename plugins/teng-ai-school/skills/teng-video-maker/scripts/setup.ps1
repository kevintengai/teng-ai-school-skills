# Sets up the video tools on Windows. Everything goes in one folder, teng-video-tools, inside your user folder.
# No admin password. To undo it, delete that folder.
#   powershell -NoProfile -ExecutionPolicy Bypass -File setup.ps1
$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"
# The newer PowerShell leaves its own parts in the way when it starts this one. Look only where Windows keeps them.
if ($PSVersionTable.PSVersion.Major -le 5) { $env:PSModulePath = "$env:ProgramFiles\WindowsPowerShell\Modules;$env:SystemRoot\System32\WindowsPowerShell\v1.0\Modules" }
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$tools = Join-Path $env:USERPROFILE "teng-video-tools"
$place = Join-Path $tools "env"
$py = Join-Path $place "Scripts\python.exe"
$finished = Join-Path $place "finished.txt"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
New-Item -ItemType Directory -Force -Path $tools | Out-Null

# Everybody gets the same parts, the ones that were tested. Test again before you change these.
$tested = "2027-01-01T00:00:00Z"
$parts = "faster-whisper==1.2.1", "numpy>=1.26,<3", "pillow>=11,<14", "imageio-ffmpeg>=0.6,<0.9", "msvc-runtime==14.51.36231"

$version = "0.14.0"
if ($env:PROCESSOR_ARCHITECTURE -eq "ARM64") { $name = "uv-aarch64-pc-windows-msvc.zip"; $want = "8499027486706f43a068b484e8ff22cc2eafe84d9207da46de848832544ff404" }
else { $name = "uv-x86_64-pc-windows-msvc.zip"; $want = "4599e5fcab7f4eb1c1524c2ead0a95f825971b5d32015cdc22477193b4b7e27f" }
$uv = Join-Path $tools "uv.exe"

if (-not (Test-Path $uv)) {
    Write-Output "1 of 4. Getting the installer (16 MB)"
    $zip = Join-Path $tools $name
    $new = Join-Path $tools "new"
    Invoke-WebRequest -UseBasicParsing -Uri "https://github.com/astral-sh/uv/releases/download/$version/$name" -OutFile $zip
    if ((Get-FileHash $zip -Algorithm SHA256).Hash.ToLower() -ne $want) { Remove-Item $zip; throw "That download didn't come through right. Run this again." }
    Expand-Archive -Force -Path $zip -DestinationPath $new
    Move-Item -Force -Path (Join-Path $new "uv.exe") -Destination $uv
    Remove-Item -Recurse -Force -Path $zip, $new
}

$env:UV_PYTHON_INSTALL_DIR = Join-Path $tools "python"
$env:UV_CACHE_DIR = Join-Path $tools "cache"
$env:UV_PYTHON_PREFERENCE = "only-managed"
$env:UV_NO_CONFIG = "1"
$env:UV_LINK_MODE = "copy"

if ((Test-Path $place) -and -not (Test-Path $finished)) { Remove-Item -Recurse -Force -Path $place }  # it got cut off last time
if (-not (Test-Path $py)) {
    Write-Output "2 of 4. Getting Python, just for this (about 30 MB)"
    & $uv venv --quiet --python 3.12 $place
    if ($LASTEXITCODE) { throw "Python didn't install. Check the internet connection and run this again." }
}
if (Test-Path $finished) { Write-Output "3 of 4. Checking the video tools" } else { Write-Output "3 of 4. Getting the video tools (about 130 MB)" }
& $uv pip install --quiet --python $py --only-binary ":all:" --exclude-newer $tested $parts
if ($LASTEXITCODE) { throw "The video tools didn't install. Check the internet connection and run this again." }

# The listener needs a few files from Microsoft. Most computers have them, and a new one may not.
# These come with the parts above. Check that Microsoft really signed them, then put them next to Python.
foreach ($file in Get-ChildItem (Join-Path $place "Scripts") -Filter "*140*.dll") {
    $sign = Get-AuthenticodeSignature $file.FullName
    if ($sign.Status -ne "Valid" -or $sign.SignerCertificate.Subject -notmatch "O=Microsoft Corporation") { throw "$($file.Name) isn't signed by Microsoft, so I stopped. Run this again." }
}
& $py -c "import glob, os, shutil, sys; [shutil.copy2(f, sys.base_prefix) for f in glob.glob(os.path.join(sys.prefix, 'Scripts', '*140*.dll')) if not os.path.exists(os.path.join(sys.base_prefix, os.path.basename(f)))]"
if ($LASTEXITCODE) { throw "I couldn't put Microsoft's files in place. Run this again." }
Set-Content -Path $finished -Value $tested

$model = Join-Path $tools "models\base.en"
if (-not (Test-Path (Join-Path $model "model.bin"))) {
    Write-Output "4 of 4. Getting the part that listens (about 150 MB)"
    $env:PYTHONWARNINGS = "ignore"; $env:HF_HUB_VERBOSITY = "error"; $env:HF_HUB_DISABLE_PROGRESS_BARS = "1"; $env:HF_HUB_DISABLE_SYMLINKS_WARNING = "1"; $env:HF_HUB_DISABLE_TELEMETRY = "1"
    & $py -c "import sys; from faster_whisper.utils import download_model; download_model('base.en', output_dir=sys.argv[1])" $model
    if ($LASTEXITCODE) { throw "The part that listens didn't download. Run this again." }
}
if (Test-Path $env:UV_CACHE_DIR) { Remove-Item -Recurse -Force $env:UV_CACHE_DIR }
& $py (Join-Path $here "video.py") ready
if ($LASTEXITCODE) { exit $LASTEXITCODE }
Write-Output "Use this Python from now on: $py"
