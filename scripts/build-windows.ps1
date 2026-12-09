param([switch]$Installer, [switch]$Sign)
$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')
function Check-Exit { if ($LASTEXITCODE -ne 0) { throw "Comando fallido: $LASTEXITCODE" } }
function Sign-File($Path) {
    if (-not $env:REDCOM_SIGN_THUMBPRINT) { throw 'Falta REDCOM_SIGN_THUMBPRINT' }
    & signtool.exe sign /sha1 $env:REDCOM_SIGN_THUMBPRINT /fd SHA256 /tr http://timestamp.digicert.com /td SHA256 $Path
    Check-Exit
    & signtool.exe verify /pa /v $Path
    Check-Exit
}
python -m unittest discover -s tests -v
Check-Exit
python -m PyInstaller --clean --noconfirm RedcomApp.spec
Check-Exit
if ($Sign) { Sign-File 'dist\RedcomApp\RedcomApp.exe' }
if ($Installer) {
    $iscc = Join-Path ${env:ProgramFiles(x86)} 'Inno Setup 6\ISCC.exe'
    if (-not (Test-Path $iscc)) { throw 'Instalar Inno Setup 6 primero' }
    & $iscc 'packaging\RedcomApp.iss'
    Check-Exit
    if ($Sign) { Sign-File 'release\RedcomApp-Setup.exe' }
}
New-Item -ItemType Directory -Force release | Out-Null
Compress-Archive -Path 'dist\RedcomApp' -DestinationPath 'release\RedcomApp-portable.zip' -Force
Get-ChildItem release -File | Where-Object Name -ne 'SHA256SUMS.txt' | ForEach-Object {
    "$((Get-FileHash $_.FullName -Algorithm SHA256).Hash.ToLower())  $($_.Name)"
} | Set-Content release\SHA256SUMS.txt -Encoding ascii
