# start.ps1
# Sobe Backend (FastAPI/Uvicorn) e Frontend (Vite) em janelas separadas.
# Inclui instalação de dependências e instalação automática dos modelos Argos (EN<->PT).

$ErrorActionPreference = "Stop"

$root     = Split-Path -Parent $MyInvocation.MyCommand.Path
$backend  = Join-Path $root "backend"
$frontend = Join-Path $root "frontend"

if (-not (Test-Path $backend))  { throw "Pasta backend não encontrada em: $backend" }
if (-not (Test-Path $frontend)) { throw "Pasta frontend não encontrada em: $frontend" }

Write-Host "==> Root:     $root"
Write-Host "==> Backend:  $backend"
Write-Host "==> Frontend: $frontend"

# -------------------------
# BACKEND
# -------------------------
$venvDir       = Join-Path $backend ".venv"
$venvActivate  = Join-Path $venvDir  "Scripts\Activate.ps1"
$reqFile       = Join-Path $backend "requirements.txt"
$installModels = Join-Path $backend "install_argos_models.py"

# marker DENTRO da .venv (se apagar a .venv, reset automático)
$backendMarker = Join-Path $venvDir ".installed"

# scripts auxiliares
$scriptsDir    = Join-Path $backend "scripts"
$checkDepsPy   = Join-Path $scriptsDir "check_backend_deps.py"
$argosCountPy  = Join-Path $scriptsDir "argos_count.py"
$argosStatusPy = Join-Path $scriptsDir "argos_status.py"

if (-not (Test-Path $scriptsDir)) {
    New-Item -ItemType Directory -Path $scriptsDir -Force | Out-Null
}

# cria/atualiza check_backend_deps.py
@"
import importlib.util, sys
mods = ["uvicorn", "fastapi", "pydantic", "argostranslate"]
missing = [m for m in mods if importlib.util.find_spec(m) is None]
if missing:
    print("MISSING:", ",".join(missing))
    sys.exit(1)
print("OK")
"@ | Set-Content -Path $checkDepsPy -Encoding UTF8 -Force

@"
from argostranslate import translate
print(len(translate.get_installed_languages()))
"@ | Set-Content -Path $argosCountPy -Encoding UTF8 -Force

@"
from argostranslate import translate
langs = translate.get_installed_languages()
print("InstalledCount=", len(langs))
print("InstalledLanguages=", ",".join([l.code for l in langs]))
"@ | Set-Content -Path $argosStatusPy -Encoding UTF8 -Force

# cria venv se não existir
if (-not (Test-Path $venvActivate)) {
    Write-Host "==> Criando venv do backend..."
    Push-Location $backend
    python -m venv .venv
    Pop-Location
}

# monta script da janela do backend como "literal here-string" (SEM expansão de $)
$backendCmd = @'
Set-Location "__BACKEND__"
& "__VENV_ACTIVATE__"

# garante que estamos usando o Python DA VENV (evita alias/VSCode REPL)
$py = (Get-Command python).Path
if (-not (Test-Path $py)) {
  throw ("Python da venv não encontrado: {0}" -f $py)
}

function Try-PipUpgrade {
  try {
    & $py -m pip install --upgrade pip --disable-pip-version-check | Out-Host
  } catch {
    Write-Host "AVISO: Falhou ao atualizar o pip (seguindo com o pip atual)."
  }
}

function EnsurePip {
  & $py -m pip --version *> $null
  if ($LASTEXITCODE -ne 0) {
    Write-Host "==> Pip parece corrompido/indisponível. Executando ensurepip..."
    & $py -m ensurepip --upgrade
  }
}

# 1) garante dependências (se marker não existe OU se imports falham)
$needInstall = $false

if (!(Test-Path "__BACKEND_MARKER__")) {
  $needInstall = $true
} else {
  & $py "__CHECK_DEPS__"
  if ($LASTEXITCODE -ne 0) { $needInstall = $true }
}

if ($needInstall) {
  Write-Host "==> Instalando/atualizando dependências do backend..."
  EnsurePip
  Try-PipUpgrade

  & $py -m pip install -r "__REQ_FILE__" --disable-pip-version-check --no-warn-script-location

  New-Item -ItemType File -Path "__BACKEND_MARKER__" -Force | Out-Null
} else {
  Write-Host "==> Dependências do backend OK (marker + imports OK)."
}

# 2) verifica/instala modelos Argos
Write-Host "==> Verificando idiomas Argos instalados..."
& $py "__ARGOS_STATUS__"

$installedCountRaw = (& $py "__ARGOS_COUNT__" 2>$null)
$installedCount = ($installedCountRaw | Out-String).Trim()
if (-not $installedCount) { $installedCount = "0" }

if ($installedCount -eq "0") {
  if (Test-Path "__INSTALL_MODELS__") {
    Write-Host "==> Instalando modelos Argos (pt<->en)..."
    & $py "__INSTALL_MODELS__"
  } else {
    Write-Host "AVISO: install_argos_models.py não encontrado. Tradução Argos pode falhar sem modelos."
  }
} else {
  Write-Host "==> Modelos Argos já detectados (count=$installedCount). Pulando instalação."
}

# 3) sobe API
Write-Host "==> Subindo backend em http://127.0.0.1:8001 ..."
& $py -m uvicorn app.main:app --host 127.0.0.1 --port 8001 --reload --log-level info
'@

# injeta caminhos nos placeholders
$backendCmd = $backendCmd.
  Replace("__BACKEND__", $backend).
  Replace("__VENV_ACTIVATE__", $venvActivate).
  Replace("__REQ_FILE__", $reqFile).
  Replace("__INSTALL_MODELS__", $installModels).
  Replace("__BACKEND_MARKER__", $backendMarker).
  Replace("__CHECK_DEPS__", $checkDepsPy).
  Replace("__ARGOS_STATUS__", $argosStatusPy).
  Replace("__ARGOS_COUNT__", $argosCountPy)

Start-Process powershell -ArgumentList "-NoExit", "-Command", $backendCmd

# -------------------------
# FRONTEND
# -------------------------
$frontendCmd = @'
Set-Location "__FRONTEND__"

if (!(Test-Path "node_modules")) {
  Write-Host "==> Instalando dependências do frontend (npm install)..."
  npm install
} else {
  Write-Host "==> node_modules já existe. Pulando npm install."
}

Write-Host "==> Subindo frontend em http://localhost:5173 ..."
npm run dev
'@

$frontendCmd = $frontendCmd.Replace("__FRONTEND__", $frontend)

Start-Process powershell -ArgumentList "-NoExit", "-Command", $frontendCmd

Write-Host ""
Write-Host "✅ Backend:  http://127.0.0.1:8001/docs"
Write-Host "✅ Frontend: http://localhost:5173"
Write-Host ""
Write-Host "Para parar: feche as duas janelas ou pressione CTRL+C em cada uma."
