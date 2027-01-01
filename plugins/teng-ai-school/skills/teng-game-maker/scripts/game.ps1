# The game tool for Windows. Nothing to install: it uses the browser that's already here (Edge, Chrome or Brave).
#   check <folder>        make it, let it play itself, print what it found, and save checks\screens.png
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
param([string]$Do = 'help', [string]$Folder = '.', [string]$More = '')
$ErrorActionPreference = 'Stop'
try { [Console]::OutputEncoding = New-Object Text.UTF8Encoding $false } catch { }
$utf8 = New-Object Text.UTF8Encoding $false
$engine = Join-Path (Split-Path $PSScriptRoot -Parent) 'assets\engine'
if (-not (Test-Path -LiteralPath $Folder)) { Write-Output "There's no folder at $Folder."; exit 1 }
$dir = (Resolve-Path -LiteralPath $Folder).ProviderPath.TrimEnd('\')
$game = Join-Path $dir 'game.js'; $page = Join-Path $dir 'index.html'
function Get-Text($path) { [IO.File]::ReadAllText($path, $utf8) }
function Set-Text($path, $text) { [IO.File]::WriteAllText($path, $text, $utf8) }

function Get-Pictures {
  $all = Join-Path $dir 'pictures'; if (-not (Test-Path -LiteralPath $all)) { return '' }
  $kinds = @{ '.png' = 'image/png'; '.jpg' = 'image/jpeg'; '.jpeg' = 'image/jpeg'; '.webp' = 'image/webp'; '.gif' = 'image/gif'; '.svg' = 'image/svg+xml' }; $bits = @()
  foreach ($f in Get-ChildItem -LiteralPath $all -File | Sort-Object Name) {
    $kind = $kinds[$f.Extension.ToLower()]; if (-not $kind) { continue }
    if ($f.Length -gt 1500KB) { Write-Output "LEFT OUT $($f.Name): it's $([math]::Round($f.Length / 1MB, 1)) MB. Make it smaller than 1.5 MB first." | Out-Host; continue }
    $bits += '"' + $f.Name.Replace('"', '') + '":"data:' + $kind + ';base64,' + [Convert]::ToBase64String([IO.File]::ReadAllBytes($f.FullName)) + '"'
  }
  if ($bits.Count) { return '<script>window.PICTURES={' + ($bits -join ',') + '}</script>' } else { return '' }
}
# Every version that passed the check is kept as "3.js", and order.txt lists the ones they've seen, oldest first. Nothing is ever deleted.
$old = Join-Path $dir 'older versions'; $log = Join-Path $old 'order.txt'; $address = "\bonline\s*:\s*(['""``])[^'""``]*\1\s*,?"
function Get-Plain([string]$t) { return (($t -replace $address, '') -replace '\s+', ' ').Trim() }   # the address it's online at isn't a change anybody would notice
function Get-Versions { if (Test-Path -LiteralPath $old) { @(Get-ChildItem -LiteralPath $old -Filter '*.js' | Where-Object { $_.BaseName -match '^\d+$' } | ForEach-Object { [pscustomobject]@{ n = [int]$_.BaseName; path = $_.FullName; text = Get-Plain (Get-Text $_.FullName) } } | Sort-Object n) } }
function Get-Seen { if (Test-Path -LiteralPath $log) { @([IO.File]::ReadAllLines($log) | Where-Object { $_ -match '^\d+$' } | ForEach-Object { [int]$_ }) } }
function Save-Version([bool]$seen) {   # gives back the number of this version
  $all = @(Get-Versions); $now = Get-Plain (Get-Text $game); $same = $all | Where-Object { $_.text -ceq $now } | Select-Object -Last 1
  if ($same) { $n = $same.n } else { New-Item -ItemType Directory $old -Force | Out-Null; $n = 1; if ($all.Count) { $n = $all[-1].n + 1 }; Copy-Item -LiteralPath $game -Destination (Join-Path $old "$n.js") }
  if ($seen) { $list = @(Get-Seen); if (-not $list.Count -or $list[-1] -ne $n) { Set-Text $log ((($list + $n) -join "`n") + "`n") } }; return $n
}
function Show-It([string]$what) { if (-not (Test-Path -LiteralPath $what)) { Write-Output "There's no $(Split-Path $what -Leaf) yet. Make it first."; return }; if (-not $env:GAME_NO_SCREEN) { Invoke-Item -LiteralPath $what }; Write-Output "Opened $what" }
function Make-Game([string]$to = $page, [string]$about = '') {
  if (-not (Test-Path -LiteralPath $game)) { Write-Output "There's no game.js in $dir yet." | Out-Host; exit 1 }
  $top = Get-Text (Join-Path $engine 'top.html'); $pics = @(Get-Pictures)[-1]
  if ($about) { $top = $top.Replace('<title>My game</title>', '').Replace('<!--about-->', $about) }
  Set-Text $to ($top.Replace('<!--pictures-->', $pics) + (Get-Text $game) + (Get-Text (Join-Path $engine 'bottom.html')))
}
function Find-Browser {
  if ($env:GAME_BROWSER) { return $env:GAME_BROWSER }
  foreach ($root in $env:ProgramFiles, ${env:ProgramFiles(x86)}, $env:LOCALAPPDATA) { if ($root) { foreach ($p in 'Google\Chrome\Application\chrome.exe', 'Microsoft\Edge\Application\msedge.exe', 'BraveSoftware\Brave-Browser\Application\brave.exe') { $f = Join-Path $root $p; if (Test-Path -LiteralPath $f) { return $f } } } }
}
$work = Join-Path ([IO.Path]::GetTempPath()) ('game-' + [Guid]::NewGuid().ToString('N')); $script:runs = 0
function Start-Look([string]$hash, [string[]]$more) {
  $script:runs++; $me = Join-Path $work "$script:runs"; New-Item -ItemType Directory $me -Force | Out-Null
  $list = @('--headless=new', '--disable-gpu', '--disable-breakpad', '--disable-crash-reporter', '--no-first-run', '--no-default-browser-check', '--hide-scrollbars', '--mute-audio', "`"--user-data-dir=$me\p`"") + $more + "`"$(([Uri]$page).AbsoluteUri)#$hash`""
  $p = Start-Process -FilePath $browser -ArgumentList $list -PassThru -WindowStyle Hidden -RedirectStandardOutput "$me\out.txt" -RedirectStandardError "$me\err.txt"; $null = $p.Handle; return @{ p = $p; out = "$me\out.txt" }
}
function Wait-Look($run, [int]$seconds = 45) {
  if (-not $run.p.WaitForExit($seconds * 1000)) { try { $run.p.Kill() } catch { }; return '' }
  $f = [IO.File]::Open($run.out, 'Open', 'Read', 'ReadWrite,Delete'); $r = New-Object IO.StreamReader($f, $utf8); $t = $r.ReadToEnd(); $r.Close(); return $t
}
function Read-Part([string]$html, [string]$id) { if ($html -match "(?s)<pre id=`"$id`">(.*?)</pre>") { return [Net.WebUtility]::HtmlDecode($matches[1]).Trim() } else { return '' } }
function Need-Browser { $script:browser = Find-Browser; if (-not $script:browser) { Write-Output 'NO BROWSER FOUND. I need Edge, Chrome or Brave. Open index.html in your own browser tool with #check at the end of the address, and read the page.' | Out-Host; exit 3 } }
function Check-Game {
  Need-Browser; $out = Join-Path $dir 'checks'; New-Item -ItemType Directory $out -Force | Out-Null; $png = Join-Path $out 'screens.png'; if (Test-Path -LiteralPath $png) { Remove-Item -LiteralPath $png }
  $a = Start-Look 'check' @('--dump-dom'); $b = Start-Look 'check' @('--window-size=1500,1500', "`"--screenshot=$png`""); $report = Read-Part (Wait-Look $a) 'report'; $null = Wait-Look $b
  if (-not $report) { Write-Output "THE CHECK DIDN'T FINISH. Open index.html with #check at the end of the address and look at the page." | Out-Host; return $false }
  Write-Output $report | Out-Host; Write-Output '' | Out-Host; if (Test-Path -LiteralPath $png) { Write-Output "PICTURES: $png" | Out-Host } else { Write-Output "The pictures didn't come out. Use your own browser tool on index.html#check." | Out-Host }; $good = $report -notmatch 'TO FIX'; if ($good) { $null = Save-Version $false }; return $good
}
try {
  switch ($Do) {
    'make' { Make-Game; Write-Output "Made $page" }
    'check' { Make-Game; $null = Check-Game }
    'send' {
      Make-Game; if (-not (Check-Game)) { Write-Output ''; Write-Output 'NOT READY TO SEND. Fix those first.'; exit 2 }
      $send = Join-Path $dir 'send'; New-Item -ItemType Directory $send -Force | Out-Null; $jpg = Join-Path $send 'share.jpg'
      $a = Start-Look 'head' @('--dump-dom'); $b = Start-Look 'share' @('--window-size=1200,630', "`"--screenshot=$jpg`""); $about = Read-Part (Wait-Look $a) 'head'; $null = Wait-Look $b
      Make-Game (Join-Path $send 'index.html') $about; $zip = Join-Path $dir 'game.zip'; if (Test-Path -LiteralPath $zip) { Remove-Item -LiteralPath $zip }; try { Add-Type -AssemblyName System.IO.Compression.FileSystem; [IO.Compression.ZipFile]::CreateFromDirectory($send, $zip) } catch { }
      Write-Output ''; Write-Output "READY TO SEND: $send"; Get-ChildItem -LiteralPath $send | ForEach-Object { Write-Output ("  {0}  {1} KB" -f $_.Name, [math]::Ceiling($_.Length / 1KB)) }; if (Test-Path -LiteralPath $zip) { Write-Output "For itch.io: $zip" }
    }
    'sign' { Make-Game; Need-Browser; $pdf = Join-Path $dir 'sign.pdf'; $null = Wait-Look (Start-Look 'sign' @('--no-pdf-header-footer', "`"--print-to-pdf=$pdf`"")) 60; if (Test-Path -LiteralPath $pdf) { $see = Join-Path $dir 'checks'; New-Item -ItemType Directory $see -Force | Out-Null; $see = Join-Path $see 'sign.png'; $stick = Join-Path $dir 'sticker.png'; $a = Start-Look 'sign' @('--window-size=816,1056', "`"--screenshot=$see`""); $b = Start-Look 'sticker' @('--window-size=1500,1500', "`"--screenshot=$stick`""); $null = Wait-Look $a; $null = Wait-Look $b; Write-Output "SIGN: $pdf"; Write-Output "STICKER: $stick"; Write-Output "To look at the sign yourself: $see"; if ((Get-Text $game) -notmatch '\bonline\s*:\s*[''"`]https?:') { Write-Output "There's no code on it yet. Put the game's public address in online: in game.js first." } } else { Write-Output "The sign didn't come out. Open index.html#sign and print it from there." } }
    'back' {
      if (-not (Test-Path -LiteralPath $game)) { Write-Output "There's no game.js in $dir yet."; exit 1 }
      $here = Save-Version $false; $all = @(Get-Versions); $list = @(Get-Seen); $to = 0
      if ($More) { $to = [int]($More -replace '\D', '') } else {
        while ($list.Count -and $list[-1] -eq $here) { $list = @($list | Select-Object -SkipLast 1) }
        if (-not $list.Count) { Write-Output "There's no older version to go back to."; exit 1 }; $to = $list[-1]; Set-Text $log (($list -join "`n") + "`n")
      }
      $pick = $all | Where-Object { $_.n -eq $to } | Select-Object -First 1; if (-not $pick) { Write-Output "There's no version $to. These are kept: $(($all | ForEach-Object { $_.n }) -join ', ')"; exit 1 }
      $text = Get-Text $pick.path; $now = [regex]::Match((Get-Text $game), $address)   # if it's online by now, the older one is too
      if ($now.Success) { $was = [regex]::Match($text, $address); if ($was.Success) { $text = $text.Remove($was.Index, $was.Length) }; $start = [regex]::Match($text, 'GAME\s*=\s*\{'); if ($start.Success) { $text = $text.Insert($start.Index + $start.Length, "`n  " + $now.Value.TrimEnd(',', ' ') + ',') } }
      Set-Text $game $text; Make-Game; Write-Output "Back to version $to. Nothing was deleted. To undo this: back, the folder, then $here."; if (Test-Path -LiteralPath (Join-Path $dir 'send')) { Write-Output "The send folder, the sign and what's online didn't change." }
    }
    'versions' {
      $now = ''; if (Test-Path -LiteralPath $game) { $now = Get-Plain (Get-Text $game) }; $list = @(Get-Seen); $was = $null
      foreach ($v in @(Get-Versions)) {
        $bits = @("version $($v.n)", (Get-Item -LiteralPath $v.path).LastWriteTime.ToString('MMM d, h:mm tt')); if ($v.text -match "\blook\s*:\s*'([^']+)'") { $bits += $matches[1] }; if ($v.text -match "\bwalker\s*:\s*\{?\s*(thing\s*:\s*)?'([^']+)'") { $bits += "with a $($matches[2])" }; if ($v.text -match '\blevels\s*:') { $bits += 'more than one level' }
        $lines = @((Get-Text $v.path) -split "`n" | ForEach-Object { $_.Trim() } | Where-Object { $_ -and $_ -notmatch $address }); if ($was) { $new = $lines | Where-Object { $was -cnotcontains $_ } | Select-Object -First 1; $gone = $was | Where-Object { $lines -cnotcontains $_ } | Select-Object -First 1; if ($new) { $bits += 'new: ' + $new.Substring(0, [math]::Min(70, $new.Length)).TrimEnd(',') } elseif ($gone) { $bits += 'without: ' + $gone.Substring(0, [math]::Min(70, $gone.Length)).TrimEnd(',') } }; $was = $lines
        if ($list -contains $v.n) { $bits += 'they saw it' }; if ($v.text -ceq $now) { $bits += 'THIS IS THE ONE THEY HAVE NOW' }; Write-Output ($bits -join ', ')
      }
    }
    'open' {
      if ($More -eq 'sign') { Show-It (Join-Path $dir 'sign.pdf') } elseif ($More -eq 'send') { Show-It (Join-Path $dir 'send') } elseif ($More -eq 'sticker') { Show-It (Join-Path $dir 'sticker.png') } elseif ($More -match '^\d+$') {
        $one = Join-Path $old "$More.js"; if (-not (Test-Path -LiteralPath $one)) { Write-Output "There's no version $More."; exit 1 }; $keepGame = $game; $game = $one; $to = Join-Path $old "version $More.html"; Make-Game $to; $game = $keepGame; Show-It $to; Write-Output "They're only looking. Their game is still the one they had."
      } else { Make-Game; $null = Save-Version $true; Show-It $page }
    }
    'looks' { Show-It (Join-Path (Split-Path $engine -Parent) 'looks.jpg') }
    default { Write-Output 'Use: check, open, back, versions, looks, send, sign or make, then the folder.' }
  }
} finally { if (Test-Path -LiteralPath $work) { Start-Sleep -Milliseconds 200; Remove-Item -LiteralPath $work -Recurse -Force -ErrorAction SilentlyContinue } }
