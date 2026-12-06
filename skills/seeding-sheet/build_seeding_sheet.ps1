# 시딩 관리 시트(.xlsx)를 설치된 Microsoft Excel로 만든다. 외부 설치 없음.
# 사용 예:
#   powershell -ExecutionPolicy Bypass -File build_seeding_sheet.ps1 -Product "원더 베지 쥬시 트리트먼트 에센스" `
#     -Tiers "T1 속건조 공감러|#속건조 #건성피부루틴 #세안후당김|10;T2 비건 신뢰자|#비건화장품 #클린뷰티 #성분리뷰|4;T3 화장 전 루틴러|#메이크업전스킨케어 #화장잘먹는법|8" `
#     -Out "C:\Users\Admin\OneDrive\바탕 화면\시딩_관리.xlsx" -Sample
param(
  [Parameter(Mandatory=$true)][string]$Product,
  [Parameter(Mandatory=$true)][string]$Tiers,          # "티어명|해시태그|명수;..."
  [Parameter(Mandatory=$true)][string]$Out,
  [string]$Brand = "허스텔러",
  [string]$Account = "@herstellerbeauty",
  [string]$Sample2 = "젤크림 샘플",                      # 함께 보내는 것 (편지·문구에 들어감)
  [switch]$Sample                                       # 예시 계정·상태를 채울지
)
$ErrorActionPreference = 'Stop'
function BGR($hex){ $h=$hex.TrimStart('#'); [int]("0x"+$h.Substring(4,2)+$h.Substring(2,2)+$h.Substring(0,2)) }
$GREEN=BGR '#E2EBDB'; $YEL=BGR '#FFF4CC'; $RED=BGR '#F6D5CF'; $DEEP=BGR '#34452F'; $TIER=BGR '#E8EFE3'

$tierList = @(); foreach ($t in $Tiers.Split(';')) { if (-not $t.Trim()) { continue }; $p = $t.Split('|'); $tierList += ,@($p[0].Trim(), $p[1].Trim(), [int]$p[2].Trim()) }
if ($tierList.Count -eq 0) { throw "Tiers 형식: 티어명|해시태그|명수;..." }

$xl = New-Object -ComObject Excel.Application; $xl.Visible = $false; $xl.DisplayAlerts = $false
try {
  $wb = $xl.Workbooks.Add(); while ($wb.Worksheets.Count -lt 3) { [void]$wb.Worksheets.Add([Type]::Missing, $wb.Worksheets.Item($wb.Worksheets.Count)) }
  $ws = $wb.Worksheets.Item(1); $ws.Name = '크리에이터 리스트'
  $wc = $wb.Worksheets.Item(2); $wc.Name = '연락 문구'
  $wset = $wb.Worksheets.Item(3); $wset.Name = '설정'

  # ---- 설정 (드롭다운 값) ----
  $lists = [ordered]@{ '연락 채널'=@('이메일','DM'); '연락 상태'=@('연락 전','연락 완료','1차 수락','팔로업 후 수락','거절'); '업로드 여부'=@('업로드 완료','사용 중','팔로업 미응답'); '리그램 동의'=@('동의','스토리만','폼 미제출'); '티어'=@($tierList | % { $_[0] }) }
  $c = 1; $ranges = @{}
  foreach ($k in $lists.Keys) { $wset.Cells.Item(1,$c).Value2 = $k; $i = 2; foreach ($v in $lists[$k]) { $wset.Cells.Item($i,$c).Value2 = $v; $i++ }
    $col = [char](64+$c); $ranges[$k] = "=설정!`$$col`$2:`$$col`$$($i-1)"; $c++ }
  $wset.Cells.Item(10,1).Value2 = '드롭다운 값 목록 · 여기 값을 바꾸면 리스트의 선택지도 바뀝니다'
  $h = $wset.Range('A1:E1'); $h.Font.Bold = $true; $h.Interior.Color = $DEEP; $h.Font.Color = 16777215; [void]$wset.Columns('A:E').AutoFit()

  # ---- 크리에이터 리스트 ----
  $head = 'No','티어','계정','팔로워','해시태그','연락 채널','연락 상태','발송일','업로드 여부','리그램 동의','조회수','저장+공유','저장·공유율','메모'
  for ($i=0;$i -lt $head.Count;$i++){ $ws.Cells.Item(1,$i+1).Value2 = $head[$i] }
  $hr = $ws.Range('A1:N1'); $hr.Font.Bold = $true; $hr.Font.Color = 16777215; $hr.Interior.Color = $DEEP; $hr.HorizontalAlignment = -4108; $hr.RowHeight = 26
  $r = 2; $n = 1; $stC = $lists['연락 상태']; $upC = $lists['업로드 여부']; $rgC = $lists['리그램 동의']
  foreach ($t in $tierList) { for ($k=1; $k -le $t[2]; $k++) {
      $ws.Cells.Item([int]$r,1).Value2 = [double]$n; $ws.Cells.Item([int]$r,2).Value2 = [string]$t[0]; $ws.Cells.Item([int]$r,5).Value2 = [string]$t[1]
      if ($Sample) { $ws.Cells.Item($r,3).Value2 = [string]('@sample_t' + ($tierList.IndexOf($t)+1) + '_' + ('{0:D2}' -f $k))
        $ws.Cells.Item($r,4).Value2 = [double](Get-Random -Minimum 1000 -Maximum 10000)
        $ws.Cells.Item($r,6).Value2 = @('이메일','DM')[$k % 2]; $ws.Cells.Item($r,7).Value2 = @('1차 수락','1차 수락','팔로업 후 수락')[$k % 3]
        $ws.Cells.Item($r,8).Value2 = '2027-01-18'; $ws.Cells.Item($r,9).Value2 = @('업로드 완료','사용 중','사용 중','팔로업 미응답')[$k % 4]; $ws.Cells.Item($r,10).Value2 = @('동의','동의','스토리만','폼 미제출')[$k % 4]
        if ($ws.Cells.Item($r,9).Value2 -eq '업로드 완료') { $v = Get-Random -Minimum 1500 -Maximum 9000; $ws.Cells.Item($r,11).Value2 = [double]$v; $ws.Cells.Item($r,12).Value2 = [double][int]($v * (Get-Random -Minimum 6 -Maximum 14) / 1000) } }
      else { $ws.Cells.Item($r,7).Value2 = '연락 전' }
      $ws.Cells.Item($r,13).Formula = "=IF(K$r="""","""",L$r/K$r)"
      $r++; $n++ } }
  $last = $r - 1
  $ws.Range("B2:B$last").Interior.Color = $TIER; $ws.Range("B2:B$last").Font.Bold = $true
  $ws.Range("M2:M$last").NumberFormat = '0.00%'; $ws.Range("D2:D$last").NumberFormat = '#,##0'; $ws.Range("K2:L$last").NumberFormat = '#,##0'
  $ws.Range("H2:H$last").NumberFormat = 'yyyy-mm-dd'

  # 드롭다운
  $map = @{ 'F'='연락 채널'; 'G'='연락 상태'; 'I'='업로드 여부'; 'J'='리그램 동의'; 'B'='티어' }
  foreach ($col in $map.Keys) { $rg = $ws.Range("${col}2:${col}$last"); $rg.Validation.Delete(); [void]$rg.Validation.Add(3,1,1,$ranges[$map[$col]]); $rg.Validation.IgnoreBlank = $true }

  # 상태별 색상 (조건부 서식)
  function Add-Color($rng, $text, $color) { $fc = $rng.FormatConditions.Add(1, 3, "=""$text"""); $fc.Interior.Color = $color }
  $I = $ws.Range("I2:I$last"); Add-Color $I '업로드 완료' $GREEN; Add-Color $I '사용 중' $YEL; Add-Color $I '팔로업 미응답' $RED
  $J = $ws.Range("J2:J$last"); Add-Color $J '동의' $GREEN; Add-Color $J '스토리만' $YEL; Add-Color $J '폼 미제출' $RED
  $G = $ws.Range("G2:G$last"); Add-Color $G '거절' $RED
  $M = $ws.Range("M2:M$last"); $fc = $M.FormatConditions.Add(1, 7, "=0.01"); $fc.Font.Color = (BGR '#2E7D32'); $fc = $M.FormatConditions.Add(1, 6, "=0.01"); $fc.Font.Color = (BGR '#C62828')

  $widths = 5,16,20,9,34,9,14,12,13,11,9,9,11,34; for ($i=0;$i -lt $widths.Count;$i++){ $ws.Columns.Item($i+1).ColumnWidth = $widths[$i] }
  $ws.Range("A1:N$last").Borders.Color = (BGR '#E3E6DC'); $ws.Range("A2:A$last").HorizontalAlignment = -4108; $ws.Range("F2:L$last").HorizontalAlignment = -4108
  $ws.Activate(); $xl.ActiveWindow.SplitRow = 1; $xl.ActiveWindow.SplitColumn = 3; $xl.ActiveWindow.FreezePanes = $true

  # ---- 연락 문구 ----
  $wc.Cells.Item(1,1).Value2 = "[예시] 크리에이터 연락 문구 · {중괄호}는 크리에이터마다 바꿔 넣는 부분"; $wc.Cells.Item(1,1).Font.Bold = $true
  $hh = '순서','타이밍','채널','문구'; for ($i=0;$i -lt 4;$i++){ $wc.Cells.Item(3,$i+1).Value2 = $hh[$i] }
  $h2 = $wc.Range('A3:D3'); $h2.Font.Bold = $true; $h2.Font.Color = 16777215; $h2.Interior.Color = $DEEP
  $msgs = @(
    @('① 첫 연락','D+0','이메일',"제목: [$Brand] {크리에이터명}님께 $Product 을(를) 보내드리고 싶어요`n`n안녕하세요, $Brand 마케팅팀 OOO입니다.`n{크리에이터명}님의 {콘텐츠}를 보고, {선정 이유} 연락드려요.`n{크리에이터명}님께 $Product 본품과 $Sample2 을(를) 보내드리고 싶어요.`n써보시고 마음에 드실 때만 소개해 주세요.`n괜찮으실 때 편하게 답장 주세요.`n`n$Brand 마케팅팀 OOO 드림 $Account"),
    @('② 첫 연락','D+0','DM',"안녕하세요 {크리에이터명}님, $Brand 마케팅팀 OOO입니다. {콘텐츠} 보고 연락드려요!`n{선정 이유} $Product 을(를) 보내드리고 싶어요.`n써보시고 마음에 드실 때만 소개해 주세요. 괜찮으실 때 편하게 답장 주세요. OOO 드림"),
    @('③ 미응답 팔로업','D+7','이메일·DM',"안녕하세요 {크리에이터명}님, $Brand 마케팅팀 OOO입니다.`n지난주 드린 제안 혹시 확인하셨을까요? 부담 갖지 말고 편하게 답 주세요.`n이번엔 어렵다면 그렇게 말씀해 주셔도 괜찮아요. OOO 드림"),
    @('④ 리그램 동의 요청','수락 직후','이메일·DM',"{크리에이터명}님, 함께해 주셔서 감사해요!`n아래 구글 폼에 배송지와 피부타입을 남겨 주세요. {구글 폼 링크}`n폼에는 리그램 동의 항목이 있어요. 올려주신 콘텐츠를 출처(@계정) 표기와 함께 $Brand 공식 인스타그램 피드·스토리에 6개월간 공유하는 데 동의하는 내용이에요.`n동의하지 않으셔도 제품은 그대로 보내드리고, 동의 후에도 언제든 철회하실 수 있어요.`n게시하실 때는 캡션 첫 줄에 '#제품제공 $Brand'와 유료 광고 라벨을 부탁드려요. OOO 드림"),
    @('⑤ 발송 2주 팔로업','D+21','이메일·DM',"{크리에이터명}님, 2주 동안 써보시니 어떠셨어요?`n{사용 팁 한 줄}`n올려주시게 되면 $Account 를 태그해 주세요. 공식 계정에 소개할게요.`n업로드는 부담 갖지 않으셔도 괜찮아요. OOO 드림"),
    @('⑥ 리그램 전 알림','업로드 확인 후','DM',"{크리에이터명}님, 올려주신 영상 잘 봤어요. 정말 감사해요!`n{날짜}에 $Brand 공식 계정에 출처와 함께 소개드려도 될까요? OOO 드림")
  )
  $rr = 4; foreach ($m in $msgs) { for ($i=0;$i -lt 4;$i++){ $wc.Cells.Item($rr,$i+1).Value2 = $m[$i] }; $rr++ }
  $wc.Columns.Item(1).ColumnWidth = 18; $wc.Columns.Item(2).ColumnWidth = 14; $wc.Columns.Item(3).ColumnWidth = 11; $wc.Columns.Item(4).ColumnWidth = 90
  $wc.Range("D4:D$($rr-1)").WrapText = $true; $wc.Range("A4:C$($rr-1)").VerticalAlignment = -4160; $wc.Range("A3:D$($rr-1)").Borders.Color = (BGR '#E3E6DC')

  $ws.Activate(); $ws.Range('A1').Select() | Out-Null
  $dir = Split-Path $Out -Parent; if ($dir -and -not (Test-Path $dir)) { New-Item -ItemType Directory -Force $dir | Out-Null }
  if (Test-Path $Out) { Remove-Item $Out -Force }
  $wb.SaveAs($Out, 51); $wb.Close($false)
  "만들었어요: $Out (크리에이터 $($last-1)명, 탭 3개)"
} finally { $xl.Quit(); [void][Runtime.InteropServices.Marshal]::ReleaseComObject($xl) }
