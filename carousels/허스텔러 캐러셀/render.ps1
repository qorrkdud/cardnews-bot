# Usage: powershell -File render.ps1 -Data "output\<제품>\carousel.json"
# Renders cover A, cover B and shared body pages to PNG (1080x1350) next to the JSON.
param([Parameter(Mandatory)][string]$Data)
$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot
$json = Get-Item (Resolve-Path $Data)
$dir = $json.DirectoryName
$c = [IO.File]::ReadAllText($json.FullName, [Text.Encoding]::UTF8) | ConvertFrom-Json
$tpl = [IO.File]::ReadAllText((Join-Path $root 'template\card.html'), [Text.Encoding]::UTF8)
$edge = @("${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe", "$env:ProgramFiles\Microsoft\Edge\Application\msedge.exe") | ? { Test-Path $_ } | Select-Object -First 1
if (-not $edge) { throw 'Microsoft Edge not found' }

$total = 1 + @($c.pages).Count
$jobs = @()
foreach ($v in 'A', 'B') {
  $cv = $c.covers.$v
  $jobs += @{ name = "01_cover_$v"; d = @{ no = "01 / 0$total"; title = $cv.title; sub = $cv.sub; caption = $cv.caption; cover = $true; style = $cv.style; accent = $c.accent; tag = $c.tag; chips = $c.chips; image = $(if ($cv.image) { $cv.image } else { $c.image }) } }
}
$i = 2
foreach ($p in $c.pages) {
  $jobs += @{ name = ('{0:D2}_page' -f $i); d = @{ no = "0$i / 0$total"; title = $p.title; sub = $p.sub; caption = $p.caption; cta = $p.cta; layout = $p.layout; points = $p.points; steps = $p.steps; big = $p.big; check = $p.check; compare = $p.compare; bubble = $p.bubble; routine = $p.routine; review = $p.review; qa = $p.qa; ingr = $p.ingr; price = $p.price; accent = $c.accent; product = $c.image; image = $c.image } }
  $i++
}

$tmp = Join-Path $dir '_render'
New-Item -ItemType Directory -Force $tmp | Out-Null
foreach ($j in $jobs) {
  $img = $j.d.image
  if ($img -and -not ($img -match '^(https?:|data:)')) { $j.d.image = ([Uri](Join-Path $dir $img)).AbsoluteUri }
  if ($j.d.product) { $j.d.product = $j.d.image }
  $data = ($j.d | ConvertTo-Json -Compress -Depth 5)
  $html = $tpl.Replace('<script>', "<script>window.DATA=$data;`n")
  $hp = Join-Path $tmp "$($j.name).html"
  [IO.File]::WriteAllText($hp, $html, (New-Object Text.UTF8Encoding $false))
  $out = Join-Path $dir "$($j.name).png"
  $profile = Join-Path $env:TEMP 'hersteller-carousel-edge'
  $args2 = @('--headless=new', '--disable-gpu', '--hide-scrollbars', "--user-data-dir=`"$profile`"", '--window-size=1080,1350', '--virtual-time-budget=4000', "--screenshot=`"$out`"", ([Uri]$hp).AbsoluteUri)
  Start-Process -FilePath $edge -ArgumentList $args2 -Wait -WindowStyle Hidden -RedirectStandardError (Join-Path $tmp 'edge.log')
  if (Test-Path $out) { "saved $out" } else { "FAILED $($j.name)" }
}
Remove-Item -Recurse -Force $tmp
