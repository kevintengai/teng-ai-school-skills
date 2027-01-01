# Turns one of the pages into a PDF, next to it. It uses the browser that's already on the computer.
#   powershell -NoProfile -ExecutionPolicy Bypass -File pdf.ps1 "C:\their folder\price-list.html"
param([Parameter(Mandatory = $true)][string]$page)
$ErrorActionPreference = "Stop"
if ($PSVersionTable.PSVersion.Major -le 5) { $env:PSModulePath = "$env:ProgramFiles\WindowsPowerShell\Modules;$env:SystemRoot\System32\WindowsPowerShell\v1.0\Modules" }
if (-not (Test-Path -LiteralPath $page)) { Write-Output "I can't find $page."; exit 1 }
$page = (Resolve-Path -LiteralPath $page).ProviderPath
$pdf = [IO.Path]::ChangeExtension($page, ".pdf")
$browser = foreach ($root in ${env:ProgramFiles(x86)}, $env:ProgramFiles, $env:LOCALAPPDATA) {
    foreach ($app in "Microsoft\Edge\Application\msedge.exe", "Google\Chrome\Application\chrome.exe", "BraveSoftware\Brave-Browser\Application\brave.exe") {
        if ($root -and (Test-Path -LiteralPath (Join-Path $root $app))) { Join-Path $root $app }
    }
}
$browser = $browser | Select-Object -First 1
if (-not $browser) { Write-Output "I can't find Edge, Chrome or Brave. Open the page, press Ctrl and P, and choose Save as PDF."; exit 1 }
if (Test-Path -LiteralPath $pdf) {
    try { Remove-Item -LiteralPath $pdf } catch { Write-Output "$(Split-Path -Leaf $pdf) is open in another window. Close it, and run this again."; exit 1 }
}
$own = Join-Path ([IO.Path]::GetTempPath()) ("teng-pdf-" + [guid]::NewGuid().ToString("N"))
$ask = "--headless=new", "--disable-gpu", "--no-first-run", "--no-pdf-header-footer", "--window-size=1296,1600", "--virtual-time-budget=8000", "--user-data-dir=`"$own`"", "--print-to-pdf=`"$pdf`"", "`"$(([Uri]$page).AbsoluteUri)`""
$run = Start-Process -FilePath $browser -ArgumentList $ask -PassThru -WindowStyle Hidden
for ($i = 0; $i -lt 120 -and -not ($run.HasExited -and (Test-Path -LiteralPath $pdf)); $i++) { Start-Sleep -Milliseconds 500; if ($run.HasExited -and $i -gt 20) { break } }
if (-not $run.HasExited) { $run.Kill() }
Start-Sleep -Milliseconds 300
Remove-Item -Recurse -Force -LiteralPath $own -ErrorAction SilentlyContinue
if (Test-Path -LiteralPath $pdf) { Write-Output "Done. $pdf" } else { Write-Output "The PDF didn't save. Open the page, press Ctrl and P, and choose Save as PDF."; exit 1 }
