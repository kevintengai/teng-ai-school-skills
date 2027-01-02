# Makes the book on Windows, with nothing to install. It does the same job as make_book.sh.
#
#   powershell -ExecutionPolicy Bypass -File make_book.ps1 cover "C:\my book folder"    a picture of the book with its cover, before a word is written
#   powershell -ExecutionPolicy Bypass -File make_book.ps1 plan  "C:\my book folder"    the whole plan on one page, from plan.txt
#   powershell -ExecutionPolicy Bypass -File make_book.ps1 check "C:\my book folder"    lays out the pages, lists what to fix, and saves every page as pictures and as one file to read
#   powershell -ExecutionPolicy Bypass -File make_book.ps1 all   "C:\my book folder"    everything above, plus the files to upload to Amazon
param([ValidateSet('cover', 'plan', 'check', 'all')][string]$What, [string]$Book)
$ErrorActionPreference = 'Stop'
if (-not $What -or -not $Book) { Write-Output 'Say what to make: cover, plan, check or all. Then the book folder.'; exit 1 }
if (-not (Test-Path -LiteralPath (Join-Path $Book 'book.txt'))) { Write-Output "There's no book.txt in `"$Book`"."; exit 1 }
$Book = (Resolve-Path -LiteralPath $Book).ProviderPath.TrimEnd('\'); $here = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$places = @(); foreach ($base in @($env:ProgramFiles, ${env:ProgramFiles(x86)}, $env:LOCALAPPDATA)) { if ($base) { $places += "$base\Google\Chrome\Application\chrome.exe", "$base\Microsoft\Edge\Application\msedge.exe", "$base\BraveSoftware\Brave-Browser\Application\brave.exe" } }
$browser = if ($env:BOOK_BROWSER) { $env:BOOK_BROWSER } else { $places | Where-Object { Test-Path -LiteralPath $_ } | Select-Object -First 1 }
if (-not $browser) { Write-Output "I need Chrome or Edge to make the book, and I can't find one on this computer."; exit 1 }
function Get-Address([string]$path) { 'file:///' + ((($path -replace '\\', '/') -split '/' | ForEach-Object { [uri]::EscapeDataString($_) -replace '%3A', ':' }) -join '/') }
$engine = (Get-Address $here) + '/assets/engine/maker.html'; $folder = [uri]::EscapeDataString((Get-Address $Book))
$tmp = Join-Path ([IO.Path]::GetTempPath()) ('book-' + [guid]::NewGuid().ToString('N').Substring(0, 8)); New-Item -ItemType Directory -Force $tmp | Out-Null; $script:n = 0
function Start-Maker([string]$mode, [string[]]$settings, [switch]$read) {
  $script:n++
  $list = @('--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check', '--allow-file-access-from-files', '--hide-scrollbars', '--disable-pdf-tagging', '--no-pdf-header-footer', '--mute-audio', "--user-data-dir=$tmp\p$($script:n)", '--virtual-time-budget=120000') + $settings + "$engine`?mode=$mode&book=$folder"
  $i = New-Object Diagnostics.ProcessStartInfo $browser, (($list | ForEach-Object { '"' + $_ + '"' }) -join ' ')
  $i.UseShellExecute = $false; $i.CreateNoWindow = $true; $i.RedirectStandardOutput = $true; $i.RedirectStandardError = $true
  $p = [Diagnostics.Process]::Start($i); if ($read) { $p | Add-Member -NotePropertyName Text -NotePropertyValue $p.StandardOutput.ReadToEndAsync() }; $p
}
function Wait-Maker($jobs) { foreach ($j in @($jobs)) { if ($j -and -not $j.WaitForExit(150000)) { try { $j.Kill() } catch {} } } }
function Get-Between($job) { $t = $job.Text.Result; $a = $t.IndexOf('=====BEGIN====='); $b = $t.IndexOf('=====END====='); if ($a -lt 0 -or $b -lt 0) { return '' }; $t.Substring($a + 15, $b - $a - 15).Trim().Replace('&lt;', '<').Replace('&gt;', '>').Replace('&amp;', '&') }
function Clear-Old([string]$file) { if (Test-Path -LiteralPath $file) { try { Remove-Item -LiteralPath $file -Force -ErrorAction Stop } catch { Write-Output "$(Split-Path -Leaf $file) is open in another window. Close it, then run this again."; exit 1 } } }
$checks = Join-Path $Book 'checks'; New-Item -ItemType Directory -Force $checks | Out-Null
function Start-Plan { if (Test-Path -LiteralPath (Join-Path $Book 'plan.txt')) { Start-Maker 'plan' @('--window-size=1600,1000', '--force-device-scale-factor=1.5', "--screenshot=$checks\my-plan.png") } } # it has the cover on it and the chapters that are written, so it's made again every time
try {
  if ($What -eq 'cover') {
    $pages = 60; if ((Test-Path -LiteralPath "$checks\report.txt") -and ([IO.File]::ReadAllText("$checks\report.txt") -match '(?m)^PAGES: (\d+)') -and [int]$Matches[1] -ge 24) { $pages = [int]$Matches[1] }
    $look = Start-Maker "cover-check&pages=$pages" @('--dump-dom') -read
    Wait-Maker @($look, (Start-Plan), (Start-Maker 'my-book' @('--window-size=1200,900', '--force-device-scale-factor=1.5', "--screenshot=$checks\my-book.png")), (Start-Maker "cover-see&pages=$pages" @('--window-size=1400,940', '--force-device-scale-factor=1.3', "--screenshot=$checks\cover.png")))
    Write-Output (Get-Between $look); Write-Output ''
    Write-Output 'checks/my-book.png is a picture of the book on a table. checks/cover.png is the whole cover, back and front.'; exit 0
  }
  if ($What -eq 'plan') {
    if (-not (Test-Path -LiteralPath (Join-Path $Book 'plan.txt'))) { Write-Output "There's no plan.txt in `"$Book`" yet."; exit 1 }
    $words = Start-Maker 'plan-check' @('--window-size=1600,1000', '--dump-dom') -read
    Wait-Maker @($words, (Start-Plan))
    Write-Output (Get-Between $words); Write-Output ''; Write-Output 'checks/my-plan.png is the whole plan on one page.'; exit 0
  }
  $job = Start-Maker 'report' @('--dump-dom') -read; Wait-Maker $job; $report = Get-Between $job
  [IO.File]::WriteAllText("$checks\report.txt", $report + "`n"); Write-Output $report
  if ($report -notmatch '(?m)^PAGES: (\d+)') { Write-Output "The book didn't come out. Read the lines above."; exit 1 }; $pages = [int]$Matches[1]
  Clear-Old "$checks\my pages.pdf"; Get-ChildItem -LiteralPath $checks -Filter 'pages-*.png' | Remove-Item -Force; $i = 1; $at = 1; $jobs = @((Start-Maker 'inside' @("--print-to-pdf=$checks\my pages.pdf")), (Start-Plan))
  while ($at -le $pages) { $jobs += Start-Maker "sheet&from=$at" @('--window-size=1500,1120', ("--screenshot=$checks\pages-{0:d2}.png" -f $i)); if ($jobs.Count -ge 5) { Wait-Maker $jobs; $jobs = @() }; if ($at -eq 1) { $at = 8 } else { $at += 8 }; $i++ }
  Wait-Maker $jobs; if ($i -eq 2) { Write-Output "`nchecks/pages-01.png shows every page. checks/my pages.pdf is the same pages, big enough to read." } else { Write-Output ("`nchecks/pages-01.png to pages-{0:d2}.png show every page, eight at a time. checks/my pages.pdf is the same pages, big enough to read." -f ($i - 1)) }
  if ($What -eq 'check') { exit 0 }
  $out = Join-Path $Book 'upload to amazon'; New-Item -ItemType Directory -Force $out | Out-Null
  foreach ($f in 'paperback-inside.pdf', 'paperback-cover.pdf', 'kindle-book.epub', 'kindle-cover.jpg') { Clear-Old (Join-Path $out $f) }; Copy-Item -LiteralPath "$checks\my pages.pdf" -Destination "$out\paperback-inside.pdf"
  $kindle = Start-Maker 'kindle' @('--dump-dom') -read
  Wait-Maker @(
    (Start-Maker 'my-book' @('--window-size=1200,900', '--force-device-scale-factor=1.5', "--screenshot=$checks\my-book.png")),
    (Start-Maker "cover-see&pages=$pages" @('--window-size=1400,940', '--force-device-scale-factor=1.3', "--screenshot=$checks\cover.png")), (Start-Maker 'kindle-cover' @('--window-size=1600,2560', "--screenshot=$out\kindle-cover.jpg")),
    (Start-Maker "cover-art&pages=$pages" @('--window-size=1900,1120', '--force-device-scale-factor=3.2', "--screenshot=$checks\cover-art.png")))
  Wait-Maker (Start-Maker "cover&pages=$pages" @("--print-to-pdf=$out\paperback-cover.pdf"))
  Wait-Maker $kindle; $k = Get-Between $kindle; if ($k -match '^(PROBLEMS|STOPPED)') { Write-Output "The Kindle book didn't come out:"; Write-Output $k } elseif ($k) { [IO.File]::WriteAllBytes("$out\kindle-book.epub", [Convert]::FromBase64String(($k -replace '\s', ''))) }
  Remove-Item -LiteralPath "$checks\cover-art.png" -Force -ErrorAction SilentlyContinue
  if ($report -match '(?m)^FIX THESE') { Write-Output "`nNOT READY TO UPLOAD YET. Fix the list under FIX THESE, then run this again. The files so far are in `"upload to amazon`"" } else { Write-Output "`nREADY TO UPLOAD, in the folder `"upload to amazon`"" }
  foreach ($f in 'paperback-inside.pdf', 'paperback-cover.pdf', 'kindle-book.epub', 'kindle-cover.jpg') { $x = Join-Path $out $f; if ((Test-Path -LiteralPath $x) -and (Get-Item -LiteralPath $x).Length -gt 0) { Write-Output "  $f  ($([math]::Floor((Get-Item -LiteralPath $x).Length / 1KB)) KB)" } else { Write-Output "  $f is MISSING" } }
} finally { Start-Sleep -Milliseconds 300; Remove-Item -LiteralPath $tmp -Recurse -Force -ErrorAction SilentlyContinue }
