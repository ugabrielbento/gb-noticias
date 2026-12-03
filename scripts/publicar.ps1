
# Publica o site: verifica os dados, copia site/ para docs/ e sobe o ?v= do CSS/JS.
# Uso: pwsh scripts/publicar.ps1
# Se a verificacao falhar, nada e copiado.

$ErrorActionPreference = 'Stop'
$raiz = Split-Path -Parent $PSScriptRoot
Set-Location $raiz

Write-Host '== verificando dados' -ForegroundColor Cyan
uv run python scripts/verificar.py
if ($LASTEXITCODE -ne 0) {
    Write-Host 'Dados invalidos. Nada foi publicado.' -ForegroundColor Red
    exit 1
}

Write-Host '== subindo versao do CSS/JS' -ForegroundColor Cyan
$html = Join-Path $raiz 'site/index.html'
$conteudo = Get-Content $html -Raw
$conteudo = [regex]::Replace($conteudo, 'styles\.css\?v=(\d+)', {
    param($m) 'styles.css?v=' + ([int]$m.Groups[1].Value + 1)
})
$conteudo = [regex]::Replace($conteudo, 'app\.js\?v=(\d+)', {
    param($m) 'app.js?v=' + ([int]$m.Groups[1].Value + 1)
})
Set-Content $html $conteudo -NoNewline

Write-Host '== copiando site/ para docs/' -ForegroundColor Cyan
$docs = Join-Path $raiz 'docs'
New-Item -ItemType Directory -Force -Path $docs | Out-Null
Copy-Item (Join-Path $raiz 'site/*') $docs -Recurse -Force

Write-Host '== pronto' -ForegroundColor Green
