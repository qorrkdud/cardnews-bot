# 포트폴리오 폴더를 http://localhost:8765/ 로 보여주는 간단한 로컬 서버 (Claude Code 브라우저 미리보기용)
$root = 'C:\Users\Admin\OneDrive\바탕 화면\아비브 인턴 지원'
$port = 8765
$l = New-Object Net.HttpListener
$l.Prefixes.Add("http://localhost:$port/")
$l.Start()
Write-Host "Serving $root at http://localhost:$port/"
$types = @{ '.html' = 'text/html; charset=utf-8'; '.pdf' = 'application/pdf'; '.png' = 'image/png'; '.jpg' = 'image/jpeg'; '.mp4' = 'video/mp4'; '.json' = 'application/json'; '.md' = 'text/markdown; charset=utf-8' }
while ($l.IsListening) {
  $ctx = $l.GetContext()
  try {
    $rel = [Uri]::UnescapeDataString($ctx.Request.Url.AbsolutePath.TrimStart('/'))
    if (-not $rel) { $rel = '백가영_아비브_포트폴리오_긴버전_제품확장.html' }
    if ($rel -eq 'tool') { $path = Join-Path $PSScriptRoot '아비브_캐러셀_도구.html' } elseif ($rel.StartsWith('out/')) { $path = [IO.Path]::GetFullPath((Join-Path (Join-Path $PSScriptRoot 'output') $rel.Substring(4))) } else { $path = [IO.Path]::GetFullPath((Join-Path $root $rel)) }
    if (($path.StartsWith($root) -or $rel -eq 'tool' -or $path.StartsWith((Join-Path $PSScriptRoot 'output'))) -and (Test-Path $path -PathType Leaf)) {
      $ext = [IO.Path]::GetExtension($path).ToLower()
      $ctx.Response.ContentType = $(if ($types[$ext]) { $types[$ext] } else { 'application/octet-stream' })
      $fs = [IO.File]::OpenRead($path); $ctx.Response.ContentLength64 = $fs.Length
      $fs.CopyTo($ctx.Response.OutputStream); $fs.Close()
    } else { $ctx.Response.StatusCode = 404 }
  } catch {} finally { try { $ctx.Response.Close() } catch {} }
}
