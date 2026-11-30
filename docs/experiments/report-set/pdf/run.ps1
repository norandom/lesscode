# report-set task 7.4: the PDF of the set of six by command with a real browser, on Windows with the
# installed Edge and on Linux once in a container with Chromium and without a network. Then the text
# of both PDFs is held against what the page shows for paper. Writes <out>\result.json.
#
#   pwsh docs/experiments/report-set/pdf/run.ps1 -Out D:\BuildArtifacts\lesscode\report-set-group7\7.4 `
#        -Core D:\BuildArtifacts\lesscode-cargo-test\debug\lesscode-core.exe
#
# PLAYWRIGHT_BROWSERS_PATH must name the browsers of verification/ (for the page record only).
param([Parameter(Mandatory)][string]$Out, [Parameter(Mandatory)][string]$Core)
$ErrorActionPreference = 'Stop'
$here = $PSScriptRoot
$repo = Resolve-Path "$here\..\..\..\.."
if (Test-Path $Out) { throw "$Out is there already; name a new directory" }
New-Item -ItemType Directory $Out | Out-Null
$seen = [ordered]@{ began = (Get-Date).ToString('o'); revision = (git -C $repo rev-parse --short HEAD) }

# ---- What the page shows for paper
node "$here\page-record.mjs" $Out | Out-Host
$page = Get-Content "$Out\page-record.json" -Raw | ConvertFrom-Json

# ---- Windows: the command finds the browser itself
$t0 = Get-Date
$said = & $Core step set-pdf "$repo\native\page\set-six.json" --out "$Out\set-six-windows.pdf" 2>&1 | ForEach-Object { "$_" }
$code = $LASTEXITCODE
$took = ((Get-Date) - $t0).TotalSeconds
Start-Sleep -Seconds 1
$edge = (Get-Command msedge -ErrorAction SilentlyContinue).Source
if (-not $edge) { $edge = "${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe" }
$seen.windows = [ordered]@{
  exit = $code; seconds = [math]::Round($took, 2); said = $said
  browser = $edge; version = (Get-Item $edge).VersionInfo.ProductVersion
  left_beside = @(Get-ChildItem $Out -Force -Filter '.set-six-windows.pdf.*' | ForEach-Object Name)
}

# ---- Linux: build, then print without a network; the text of both PDFs
$env:OUT_DIR = $Out
$compose = "$here\compose.yaml"
$t0 = Get-Date
docker compose -f $compose run --rm build 2>&1 | Select-Object -Last 3 | Out-Host
$seen.linux_build = [ordered]@{ exit = $LASTEXITCODE; seconds = [math]::Round(((Get-Date) - $t0).TotalSeconds) }
docker compose -f $compose build print 2>&1 | Select-Object -Last 2 | Out-Host
docker compose -f $compose run --rm print 2>&1 | Out-Host
$seen.linux = [ordered]@{
  exit = $LASTEXITCODE
  chromium = (Get-Content "$Out\linux-chromium.txt" -Raw).Trim()
  set_pdf = Get-Content "$Out\linux-set-pdf.json" -Raw | ConvertFrom-Json
  said = @(Get-Content "$Out\linux-set-pdf.out") + @(Get-Content "$Out\linux-set-pdf.err")
  real_tests_exit = (Get-Content "$Out\linux-real-tests.exit" -Raw).Trim()
  real_tests = @(Select-String -Path "$Out\linux-real-tests.log" -Pattern '^test |test result|printed the set|processes of the browser|skipped' | ForEach-Object { $_.Line })
}
docker compose -f $compose down --volumes --rmi local 2>&1 | Out-Host

# ---- What the text of each PDF holds
$seen.pdf = [ordered]@{}
foreach ($system in 'windows', 'linux') {
  $name = "set-six-$system"
  if (-not (Test-Path "$Out\$name.txt")) { $seen.pdf[$system] = 'no text: the PDF or its text is missing'; continue }
  # Two readings: laid out as on the sheet (tables), and in reading order (captions).
  $plain = (Get-Content "$Out\$name.plain.txt" -Raw) -replace '\s+', ' '
  $text = ((Get-Content "$Out\$name.txt" -Raw) -replace '\s+', ' ') + ' ' + $plain
  $wanted = @{}; foreach ($d in $page.drawings) { foreach ($l in $d.labels) { $wanted[$l] = 1 + [int]$wanted[$l] } }
  $seldom = @($wanted.Keys | Where-Object { ([regex]::Matches($plain, '(?<![\w/])' + [regex]::Escape($_) + '(?!\w)')).Count -lt $wanted[$_] })
  $seen.pdf[$system] = [ordered]@{
    pages = [int](((Get-Content "$Out\$name.info") -match '^Pages:' | Select-Object -First 1) -replace '\D', '')
    bytes = (Get-Item "$Out\$name.pdf").Length
    producer = ((Get-Content "$Out\$name.info") -match '^(Producer|Creator):') -join '; '
    drawings = $page.drawings.Count
    captions_in_the_pdf = @($page.drawings | Where-Object { $text.Contains($_.said) }).Count
    captions_up_to_their_last_word = @($page.drawings | Where-Object { $text.Contains(($_.said -replace ' \S+$', '')) }).Count
    function_counts_in_the_pdf = @($page.drawings | Where-Object { $text -match [regex]::Escape(($_.said -split ',')[0]) }).Count
    rim_names = [ordered]@{ distinct = $wanted.Count; on_the_rims = ($wanted.Values | Measure-Object -Sum).Sum; found_too_seldom = $seldom }
    controls_in_the_pdf = @($page.controls | Where-Object { $text.Contains($_) })
    folded = @($page.folded | ForEach-Object { [ordered]@{ summary = $_.summary; in_the_pdf = $text.Contains($_.summary) } })
    per_function = @($page.per_function | ForEach-Object { $f = $_.functions; [ordered]@{ rows = $f.Count; in_the_pdf = @($f | Where-Object { $text.Contains($_) }).Count } })
    title_in_the_pdf = $text.Contains($page.title)
  }
}
$seen.ended = (Get-Date).ToString('o')
$seen | ConvertTo-Json -Depth 8 | Set-Content "$Out\result.json"
"written: $Out\result.json"
