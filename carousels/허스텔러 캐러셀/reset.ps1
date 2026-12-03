# 초기화: 만든 결과를 지우지 않고 output\_보관\ 으로 옮긴다 (필요하면 다시 꺼내 쓸 수 있음)
# Usage: powershell -ExecutionPolicy Bypass -File reset.ps1 -Product "원더 베지 하이드레이팅 젤 크림"   (그 제품만)
#        powershell -ExecutionPolicy Bypass -File reset.ps1 -All                          (모든 제품)
param([string]$Product = '', [switch]$All)
$ErrorActionPreference = 'Stop'
$out = Join-Path $PSScriptRoot 'output'
$arc = Join-Path $out '_보관'
New-Item -ItemType Directory -Force $arc | Out-Null
$stamp = Get-Date -Format 'yyyyMMdd_HHmm'
if ($All) { $targets = Get-ChildItem $out -Directory | ? { $_.Name -ne '_보관' } }
elseif ($Product) { $t = Join-Path $out $Product; if (-not (Test-Path $t)) { throw "없는 제품 폴더: $Product" }; $targets = @(Get-Item $t) }
else { throw '-Product "<제품명>" 또는 -All 을 지정하세요' }
foreach ($d in $targets) {
  $dest = Join-Path $arc "$($d.Name)_$stamp"
  Move-Item $d.FullName $dest
  "moved: $($d.Name) -> output\_보관\$($d.Name)_$stamp"
}
