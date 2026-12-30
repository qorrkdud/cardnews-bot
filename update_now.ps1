# GitHub 프로필(qorrkdud/qorrkdud) README의 Now 칸을 최신 게시물로 바꾸는 스크립트
# - 인스타그램: output\날짜_제목_제품 폴더 중 올리기_안내.md에 게시물 주소가 적힌(=게시 완료) 가장 최근 것
# - X: 바탕 화면\X 장바구니 첨삭 폴더에서 게시 시각이 지난 가장 최근 첨삭 이미지
# auto_push.ps1이 매일 밤 먼저 부릅니다. 직접 실행해도 됩니다.
#   -DryRun : GitHub에 올리지 않고 바뀔 README만 만들어 봅니다 (임시 폴더 경로를 알려 줌)
#   -At '2027-01-01 23:00' : 그 시각 기준으로 고르기 (시험용)
param([switch]$DryRun, [datetime]$At = (Get-Date))

$ErrorActionPreference = 'Continue'
$git = "C:\Program Files\Git\cmd\git.exe"
$log = Join-Path $PSScriptRoot "auto_push.log"
$stamp = Get-Date -Format "yyyy-MM-dd HH:mm"
function Write-Log($msg) {
    Add-Content -LiteralPath $log -Value "[$stamp] Now 칸: $msg" -Encoding UTF8
    Write-Output "Now 칸: $msg"
}
function Esc($s) { if ($null -eq $s) { return '' }; return ($s -replace '&', '&amp;' -replace '<', '&lt;' -replace '>', '&gt;') }

$desktop = Split-Path $PSScriptRoot -Parent
$xDir = Join-Path $desktop "X 장바구니 첨삭"
$now = $At
$inv = [Globalization.CultureInfo]::InvariantCulture

# 1) 인스타그램: 게시 완료된 가장 최근 카드뉴스
$ig = $null
$folders = Get-ChildItem -LiteralPath (Join-Path $PSScriptRoot "output") -Directory |
    Where-Object { $_.Name -match '^\d{4}-\d{2}-\d{2}_' } | Sort-Object Name -Descending
foreach ($f in $folders) {
    $guide = Join-Path $f.FullName "올리기_안내.md"
    $cover = Join-Path $f.FullName "01.png"
    if (-not ((Test-Path -LiteralPath $guide) -and (Test-Path -LiteralPath $cover))) { continue }
    $m = [regex]::Match((Get-Content -LiteralPath $guide -Raw -Encoding UTF8), 'https://www\.instagram\.com/weekly\.beauty\.recipe/(p|reel)/[A-Za-z0-9_-]+/?')
    if (-not $m.Success) { continue }
    $parts = $f.Name -split '_', 3
    $ig = @{ Date = [datetime]::ParseExact($parts[0], 'yyyy-MM-dd', $null); Title = $parts[1]; Product = $parts[2]; Url = $m.Value; Cover = $cover }
    break
}

# 2) X: 게시 시각이 지난 가장 최근 첨삭 이미지 (파일 이름: 날짜_시각_번호_제목.png)
$x = $null
if (Test-Path -LiteralPath $xDir) {
    foreach ($p in Get-ChildItem -LiteralPath $xDir -Filter *.png) {
        $m = [regex]::Match($p.Name, '^(\d{4}-\d{2}-\d{2})_(\d{4})_(\d+)_(.+)\.png$')
        if (-not $m.Success) { continue }
        $t = [datetime]::ParseExact("$($m.Groups[1].Value) $($m.Groups[2].Value)", 'yyyy-MM-dd HHmm', $null)
        if ($t -gt $now) { continue }
        if ($null -eq $x -or $t -gt $x.Time) { $x = @{ Time = $t; No = [int]$m.Groups[3].Value; Title = $m.Groups[4].Value; File = $p.FullName } }
    }
}
$note = ''
$noteFile = Join-Path $xDir "한줄소식.txt"
if (Test-Path -LiteralPath $noteFile) { $note = (Get-Content -LiteralPath $noteFile -Raw -Encoding UTF8).Trim() }

if (-not $ig -or -not $x) { Write-Log "게시 완료된 카드뉴스나 첨삭 이미지를 찾지 못해 그대로 뒀어요."; return }

# 3) 프로필 저장소를 임시 폴더로 받기 (README와 assets\now만)
$tmp = Join-Path $env:TEMP ("now-profile-" + (Get-Random))
$name = & $git -C $PSScriptRoot config user.name
$mail = & $git -C $PSScriptRoot config user.email
try {
    & $git clone -q --depth 1 --filter=blob:none --sparse https://github.com/qorrkdud/qorrkdud.git $tmp
    if ($LASTEXITCODE -ne 0) { Write-Log "프로필 저장소를 받지 못했어요."; return }
    & $git -C $tmp sparse-checkout set assets/now
    $assets = Join-Path $tmp "assets\now"
    New-Item -ItemType Directory -Force -Path $assets | Out-Null

    $igImg = "ig-" + $ig.Date.ToString('yyyy-MM-dd') + ".png"
    $xImg = "x-" + $x.Time.ToString('yyyy-MM-dd') + "-" + $x.No.ToString('00') + ".png"
    Get-ChildItem -LiteralPath $assets -File | Where-Object { $_.Name -ne $igImg -and $_.Name -ne $xImg } | ForEach-Object { & $git -C $tmp rm -q -- ("assets/now/" + $_.Name) }
    Copy-Item -LiteralPath $ig.Cover -Destination (Join-Path $assets $igImg) -Force
    Copy-Item -LiteralPath $x.File -Destination (Join-Path $assets $xImg) -Force

    $latest = if ($ig.Date -gt $x.Time.Date) { $ig.Date } else { $x.Time.Date }
    $igRecent = Esc $ig.Title
    if ($ig.Product) { $igRecent += " — " + (Esc $ig.Product) }
    $igRecent += " (" + $ig.Date.ToString('M/d', $inv) + ")"
    $xRecent = "장바구니 첨삭 #" + $x.No + " " + (Esc $x.Title) + " (" + $x.Time.ToString('M/d', $inv) + ")"
    $noteHtml = if ($note) { "<br/>" + (Esc $note) } else { "" }

    $block = @"
<!-- NOW:START (cardnews-bot\update_now.ps1이 매일 밤 바꾸는 칸, 손으로 고치면 덮어써져요) -->
### Now

지금 직접 운영하고 있는 계정이에요. ($($latest.ToString('yyyy.MM.dd')) 기준, 매일 밤 최신 게시물로 바뀌어요)

<table>
<tr>
<td align="center" width="50%" valign="top">
<a href="$($ig.Url)"><img src="assets/now/$igImg" height="220"/></a>
<h3>인스타그램 @weekly.beauty.recipe</h3><p>피부 고민별 제품을 '고민·원리·재료·바르기' 레시피로 푸는 카드뉴스와 퀴즈형 릴스<br/>최근: $igRecent</p>
<img src="https://img.shields.io/badge/Card%20News-6E8466?style=flat-square"/> <img src="https://img.shields.io/badge/Reels-6E8466?style=flat-square"/> <img src="https://img.shields.io/badge/Since%202026.11-6E8466?style=flat-square"/>
<br/><br/>
<a href="https://www.instagram.com/weekly.beauty.recipe/"><img src="https://img.shields.io/badge/Instagram-6E8466?style=for-the-badge&logo=instagram&logoColor=white"/></a>
</td>
<td align="center" width="50%" valign="top">
<a href="https://x.com/weekly_recipe"><img src="assets/now/$xImg" height="220"/></a>
<h3>X @weekly_recipe</h3><p>인스타그램과 콘셉트를 나눈 채널. 올리브영 장바구니에서 겹치는 것·빠진 것·빼도 되는 것을 빨간 펜으로 짚는 '장바구니 첨삭'을 매일 낮 12:30에 연재하고, 저녁 9시에는 인스타 카드뉴스에 나온 성분 하나를 '오늘의 성분'으로 두세 줄 정리<br/>최근: $xRecent$noteHtml</p>
<img src="https://img.shields.io/badge/Cart%20Review-6E8466?style=flat-square"/> <img src="https://img.shields.io/badge/Ingredients-6E8466?style=flat-square"/> <img src="https://img.shields.io/badge/Since%202026.12-6E8466?style=flat-square"/>
<br/><br/>
<a href="https://x.com/weekly_recipe"><img src="https://img.shields.io/badge/X-6E8466?style=for-the-badge&logo=x&logoColor=white"/></a>
</td>
</tr>
</table>
<!-- NOW:END -->
"@
    $block = $block -replace "`r`n", "`n"

    $readme = Join-Path $tmp "README.md"
    $utf8 = New-Object System.Text.UTF8Encoding($false)
    $text = [System.IO.File]::ReadAllText($readme, $utf8)
    $rx = [regex]'(?s)<!-- NOW:START.*?<!-- NOW:END -->'
    if (-not $rx.IsMatch($text)) { Write-Log "README에서 Now 칸 표시(NOW:START)를 찾지 못했어요."; return }
    $text = $rx.Replace($text, { param($mm) $block }, 1)
    [System.IO.File]::WriteAllText($readme, $text, $utf8)

    & $git -C $tmp add -A -- README.md assets/now
    & $git -C $tmp diff --cached --quiet
    if ($LASTEXITCODE -eq 0) { Write-Log "바뀐 게 없어요 (인스타 $($ig.Date.ToString('M/d', $inv)), X #$($x.No))."; return }
    if ($DryRun) { Write-Output "DryRun: 올리지 않았어요. 확인할 폴더: $tmp"; $tmp = $null; return }

    & $git -C $tmp -c "user.name=$name" -c "user.email=$mail" commit -q -m "Now 칸 자동 갱신: 인스타 $($ig.Date.ToString('M/d', $inv)), X 첨삭 #$($x.No)"
    & $git -C $tmp push -q
    if ($LASTEXITCODE -ne 0) { Write-Log "프로필에 올리지 못했어요."; return }
    Write-Log "인스타 $($ig.Date.ToString('M/d', $inv)) 카드뉴스, X 첨삭 #$($x.No)로 바꿨어요."
}
finally {
    if ($tmp -and (Test-Path -LiteralPath $tmp)) { Remove-Item -LiteralPath $tmp -Recurse -Force -ErrorAction SilentlyContinue }
}
