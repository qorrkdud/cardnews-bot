# 표지 제목 후보를 작은 예시 이미지 한 장으로 보여준다.
# Usage: powershell -ExecutionPolicy Bypass -File preview.ps1 -Data "output\<제품명>\candidates.json"
# candidates.json: { "image": "product.jpg", "caption": "...", "tag": "원더 베지 라인", "chips": ["특징1","특징2","특징3"], "A": ["제목1","제목2","제목3"], "B": ["...","...","..."] }
# 결과: 같은 폴더에 candidates.png (위 줄 A1~A3, 아래 줄 B1~B3, 각 칸 아래 번호·디자인)
# 후보마다 표지 디자인이 다르다: A = 라벨+칩(hero) / 그린 띠(band) / 좌우 분할(split), B = 말풍선(ask) / band / split
param([Parameter(Mandatory)][string]$Data, [string]$Style = '')  # -Style hero|ask|band|split|plain: 모든 후보를 이 디자인으로
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
$root = $PSScriptRoot
$json = Get-Item (Resolve-Path $Data); $dir = $json.DirectoryName
$c = [IO.File]::ReadAllText($json.FullName, [Text.Encoding]::UTF8) | ConvertFrom-Json
$tpl = [IO.File]::ReadAllText((Join-Path $root 'template\card.html'), [Text.Encoding]::UTF8)
$edge = @("${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe", "$env:ProgramFiles\Microsoft\Edge\Application\msedge.exe") | ? { Test-Path $_ } | Select-Object -First 1
$tmp = Join-Path $dir '_preview'; New-Item -ItemType Directory -Force $tmp | Out-Null
$img = ([Uri](Join-Path $dir $c.image)).AbsoluteUri
$cells = @()
$STY = @{ A = @('hero', 'band', 'split'); B = @('ask', 'band', 'split') }
$SNM = @{ hero = '라벨+칩'; ask = '말풍선'; band = '그린 띠'; split = '좌우 분할'; plain = '제품만' }
foreach ($v in 'A', 'B') {
  $n = 1
  foreach ($t in $c.$v) {
    $d = @{ no = '01 / 04'; title = $t; caption = $c.caption; image = $img; cover = $true; accent = $c.accent; style = $(if ($Style) { $Style } else { $STY[$v][$n - 1] }); tag = $c.tag; chips = $c.chips } | ConvertTo-Json -Compress -Depth 4
    $hp = Join-Path $tmp "$v$n.html"; $png = Join-Path $tmp "$v$n.png"
    [IO.File]::WriteAllText($hp, $tpl.Replace('<script>', "<script>window.DATA=$d;`n"), (New-Object Text.UTF8Encoding $false))
    Start-Process -FilePath $edge -ArgumentList @('--headless=new', '--disable-gpu', '--hide-scrollbars', "--user-data-dir=`"$env:TEMP\hersteller-carousel-edge`"", '--window-size=1080,1350', '--virtual-time-budget=4000', "--screenshot=`"$png`"", ([Uri]$hp).AbsoluteUri) -Wait -WindowStyle Hidden -RedirectStandardError (Join-Path $tmp 'edge.log')
    $cells += @{ label = "$v$n"; png = $png; sty = $(if ($Style) { $SNM[$Style] } else { $SNM[$STY[$v][$n - 1]] }) }
    $n++
  }
}
# contact sheet: 3 columns, 2 rows, small thumbnails with labels
$w = 324; $h = 405; $lab = 44; $gap = 16
$cols = 3; $rows = [math]::Ceiling($cells.Count / $cols)
$sheet = New-Object Drawing.Bitmap ($cols * $w + ($cols + 1) * $gap), ($rows * ($h + $lab) + ($rows + 1) * $gap)
$g = [Drawing.Graphics]::FromImage($sheet); $g.Clear([Drawing.Color]::White); $g.InterpolationMode = 'HighQualityBicubic'
$font = New-Object Drawing.Font 'Malgun Gothic', 16, ([Drawing.FontStyle]::Bold)
$brush = New-Object Drawing.SolidBrush ([Drawing.Color]::FromArgb(70, 99, 63))
for ($i = 0; $i -lt $cells.Count; $i++) {
  $x = $gap + ($i % $cols) * ($w + $gap); $y = $gap + [math]::Floor($i / $cols) * ($h + $lab + $gap)
  $im = [Drawing.Image]::FromFile($cells[$i].png); $g.DrawImage($im, $x, $y, $w, $h); $im.Dispose()
  $g.DrawRectangle((New-Object Drawing.Pen ([Drawing.Color]::FromArgb(220, 225, 215))), $x, $y, $w, $h)
  $g.DrawString("표지 $($cells[$i].label.Substring(0,1)) · 후보 $($cells[$i].label.Substring(1)) · $($cells[$i].sty)", $font, $brush, $x + 4, $y + $h + 8)
}
$out = Join-Path $dir 'candidates.png'; $sheet.Save($out, [Drawing.Imaging.ImageFormat]::Png); $g.Dispose(); $sheet.Dispose()
Remove-Item -Recurse -Force $tmp
"saved $out"
