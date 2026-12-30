# 매일 자동으로 GitHub에 올리는 스크립트
# 윈도우 작업 스케줄러가 매일 밤 실행합니다. 직접 실행해도 됩니다.
# 기록은 같은 폴더의 auto_push.log 에 남습니다 (GitHub에는 올라가지 않음).

Set-Location -LiteralPath $PSScriptRoot
$git = "C:\Program Files\Git\cmd\git.exe"
$log = Join-Path $PSScriptRoot "auto_push.log"
$now = Get-Date -Format "yyyy-MM-dd HH:mm"
$today = Get-Date -Format "yyyy-MM-dd"

function Write-Log($msg) {
    Add-Content -LiteralPath $log -Value "[$now] $msg" -Encoding UTF8
}

# GitHub 프로필(qorrkdud/qorrkdud)의 Now 칸을 게시 완료된 최신 카드뉴스·X 첨삭 이미지로 바꿉니다
# (update_now.ps1, 실패해도 아래 업로드는 계속합니다)
try { & (Join-Path $PSScriptRoot "update_now.ps1") | Out-Null } catch { Write-Log "Now 칸 갱신 실패: $_" }

# 다른 곳에 있는 작업물을 이 폴더로 복사해 와서 함께 올립니다 (원본은 건드리지 않음)
#   스킬 파일:      C:\Users\Admin\.claude\skills\<스킬>  → skills\<스킬>\
#                  아래 $projectSkills 에 적은 프로젝트 스킬도 → skills\<스킬>\
#   캐러셀 작업 폴더: 바탕 화면\○○ 캐러셀                   → carousels\○○ 캐러셀\
$desktop = Split-Path $PSScriptRoot -Parent
$projectSkills = @(
    (Join-Path $PSScriptRoot ".claude\skills\persona-analysis"),
    (Join-Path $desktop "11.12\.claude\skills\persona-cjm")
)
$syncs = @()
$skillDirs = @(Get-ChildItem -LiteralPath (Join-Path $env:USERPROFILE ".claude\skills") -Directory -ErrorAction SilentlyContinue | ForEach-Object { $_.FullName }) + $projectSkills
foreach ($d in $skillDirs) {
    $syncs += @{ From = $d; To = Join-Path $PSScriptRoot ("skills\" + (Split-Path $d -Leaf)) }
}
Get-ChildItem -LiteralPath $desktop -Directory -Filter "* 캐러셀" | ForEach-Object {
    $syncs += @{ From = $_.FullName; To = Join-Path $PSScriptRoot ("carousels\" + $_.Name) }
}
foreach ($s in $syncs) {
    if (Test-Path -LiteralPath $s.From) {
        robocopy $s.From $s.To /MIR /XD "_보관" /NFL /NDL /NJH /NJS /NP | Out-Null
        if ($LASTEXITCODE -ge 8) { Write-Log "복사 실패: $($s.From)" }
    }
}

& $git add -A 2>$null
& $git diff --cached --quiet
if ($LASTEXITCODE -eq 0) {
    # 새 변경은 없지만, 전에 올리기에 실패한 커밋이 남아 있으면 다시 올립니다
    $ahead = & $git rev-list --count "@{u}..HEAD" 2>$null
    if (-not $ahead -or [int]$ahead -eq 0) {
        Write-Log "바뀐 내용이 없어서 올리지 않았어요."
        exit 0
    }
    $count = "지난번에 못 올린"
} else {
    $count = (& $git diff --cached --name-only | Measure-Object -Line).Lines
    & $git commit -q -m "$today 자동 업로드 (파일 $count 개)" 2>$null
    if ($LASTEXITCODE -ne 0) {
        Write-Log "커밋 실패"
        exit 1
    }
}

$out = & $git push -q 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Log "올리기 실패: $out"
    exit 1
}
Write-Log "파일 $count 개를 GitHub에 올렸어요."
