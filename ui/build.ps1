param(
  [string]$TemplateOut = "",
  [string]$PreviewEditionJson = "",
  [string]$PreviewHtmlOut = ""
)

$ErrorActionPreference = "Stop"

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$repoRoot = Split-Path -Parent $scriptDir
if (-not $TemplateOut) {
  $TemplateOut = Join-Path $repoRoot "radar\templates\atlas_broadsheet.html"
}

$buildDir = Join-Path $env:LOCALAPPDATA "novo-nexo-ui-build"
if (-not (Test-Path $buildDir)) {
  New-Item -ItemType Directory -Path $buildDir -Force | Out-Null
}

# Copia arquivos de origem para a pasta local fora do Google Drive
Copy-Item -Path (Join-Path $scriptDir "index.html") -Destination $buildDir -Force
Copy-Item -Path (Join-Path $scriptDir "vite.config.js") -Destination $buildDir -Force
$destSrc = Join-Path $buildDir "src"
if (Test-Path $destSrc) {
  Remove-Item -Path $destSrc -Recurse -Force
}
Copy-Item -Path (Join-Path $scriptDir "src") -Destination $destSrc -Recurse -Force

# Instala dependências locais apenas se ainda não existirem
if (-not (Test-Path (Join-Path $buildDir "node_modules"))) {
  Write-Host "Instalando dependências em $buildDir..."
  Copy-Item -Path (Join-Path $scriptDir "package.json") -Destination $buildDir -Force
  Push-Location $buildDir
  npm install
  if ($LASTEXITCODE -ne 0) { throw "Falha ao instalar dependências npm." }
  Pop-Location
}

Write-Host "Compilando template Atlas Broadsheet (React + Tailwind offline)..."
Push-Location $buildDir
npm run build
if ($LASTEXITCODE -ne 0) { throw "Falha no build Vite." }
Pop-Location

$distHtmlPath = Join-Path $buildDir "dist\index.html"
if (-not (Test-Path $distHtmlPath)) {
  throw "Arquivo compilado não encontrado: $distHtmlPath"
}

$html = [System.IO.File]::ReadAllText($distHtmlPath, [System.Text.Encoding]::UTF8)
if (-not $html.Contains("__EDITION_JSON__")) {
  throw "Placeholder __EDITION_JSON__ não encontrado no HTML compilado."
}

$tplDir = Split-Path -Parent $TemplateOut
if (-not (Test-Path $tplDir)) {
  New-Item -ItemType Directory -Path $tplDir -Force | Out-Null
}

[System.IO.File]::WriteAllText($TemplateOut, $html, [System.Text.UTF8Encoding]::new($false))
$tplSize = [Math]::Round((Get-Item $TemplateOut).Length / 1KB, 1)
Write-Host "OK: Template compilado salvo em $TemplateOut ($tplSize KB)"

# Preview opcional direto com um JSON específico
if ($PreviewEditionJson -and $PreviewHtmlOut) {
  $rawJson = [System.IO.File]::ReadAllText($PreviewEditionJson, [System.Text.Encoding]::UTF8)
  $safeJson = $rawJson.Replace("</script", "<\/script").Replace("<!--", "<\!--")
  $finalHtml = $html.Replace("__EDITION_JSON__", $safeJson)
  $outDir = Split-Path -Parent $PreviewHtmlOut
  if (-not (Test-Path $outDir)) {
    New-Item -ItemType Directory -Path $outDir -Force | Out-Null
  }
  [System.IO.File]::WriteAllText($PreviewHtmlOut, $finalHtml, [System.Text.UTF8Encoding]::new($false))
  $outSize = [Math]::Round((Get-Item $PreviewHtmlOut).Length / 1KB, 1)
  Write-Host "OK: Preview HTML gerado em $PreviewHtmlOut ($outSize KB)"
}
