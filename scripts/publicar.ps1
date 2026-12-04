
# Publica o site: verifica os dados, copia site/ para docs/ e sobe o ?v= do CSS/JS.
# Uso: powershell -ExecutionPolicy Bypass -File scripts/publicar.ps1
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

# Sobe o ?v= de styles.css e app.js no index.html, para o visitante nao ver cache velho.
function Subir([string]$texto, [string]$arquivo) {
    $padrao = [regex]::Escape($arquivo) + '\?v=(\d+)'
    $m = [regex]::Match($texto, $padrao)
    if (-not $m.Success) { return $texto }
    $novo = '{0}?v={1}' -f $arquivo, ([int]$m.Groups[1].Value + 1)
    return $texto.Replace($m.Value, $novo)
}

Write-Host '== subindo versao do CSS/JS' -ForegroundColor Cyan
$html = Join-Path $raiz 'site/index.html'
$conteudo = Get-Content $html -Raw
$conteudo = Subir $conteudo 'styles.css'
$conteudo = Subir $conteudo 'app.js'
Set-Content -Path $html -Value $conteudo -NoNewline

Write-Host '== copiando site/ para docs/' -ForegroundColor Cyan
$docs = Join-Path $raiz 'docs'
New-Item -ItemType Directory -Force -Path $docs | Out-Null

# docs/ e gerado: limpar antes evita arquivo orfao (card antigo, imagem removida).
Get-ChildItem $docs -Force | Where-Object { $_.Name -ne 'CNAME' } | Remove-Item -Recurse -Force

Copy-Item (Join-Path $raiz 'site/*') $docs -Recurse -Force

Write-Host '== pronto' -ForegroundColor Green
