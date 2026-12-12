param([switch]$Installer, [switch]$Sign, [switch]$SkipBuild, [string]$InnoSetupPath)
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
if ($Installer) {
    $candidates = @($InnoSetupPath)
    $cmd = Get-Command ISCC.exe -ErrorAction SilentlyContinue
    if ($cmd) { $candidates += $cmd.Source }
    foreach ($root in @($env:ProgramFiles, ${env:ProgramFiles(x86)}, "$env:LOCALAPPDATA\Programs")) {
        if ($root -and (Test-Path $root)) {
            $candidates += @(Get-ChildItem $root -Directory -Filter 'Inno Setup*' -ErrorAction SilentlyContinue | ForEach-Object { Join-Path $_.FullName 'ISCC.exe' })
        }
    }
    foreach ($key in @('HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\*','HKLM:\SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\*','HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\*')) {
        $candidates += @(Get-ItemProperty $key -ErrorAction SilentlyContinue | Where-Object { $_.DisplayName -like 'Inno Setup*' -and $_.InstallLocation } | ForEach-Object { Join-Path $_.InstallLocation 'ISCC.exe' })
    }
    $iscc = $candidates | Where-Object { $_ -and (Test-Path $_ -PathType Leaf) } | Select-Object -First 1
    if (-not $iscc) { throw 'No se encontro ISCC.exe. Indicar su ruta con -InnoSetupPath.' }
    Write-Host "Inno Setup: $iscc"
}
if (-not $SkipBuild) {
    python -m unittest discover -s tests -v
    Check-Exit
    python -m PyInstaller --clean --noconfirm RedcomApp.spec
    Check-Exit
} elseif (-not (Test-Path 'dist\RedcomApp\RedcomApp.exe' -PathType Leaf)) {
    throw 'No existe una compilacion previa en dist\RedcomApp.'
}
if ($Sign) { Sign-File 'dist\RedcomApp\RedcomApp.exe' }
if ($Installer) {
    & $iscc 'packaging\RedcomApp.iss'
    Check-Exit
    if ($Sign) { Sign-File 'release\RedcomApp-Setup.exe' }
}
New-Item -ItemType Directory -Force release | Out-Null
Compress-Archive -Path 'dist\RedcomApp' -DestinationPath 'release\RedcomApp-portable.zip' -Force
Get-ChildItem release -File | Where-Object Name -ne 'SHA256SUMS.txt' | ForEach-Object {
    "$((Get-FileHash $_.FullName -Algorithm SHA256).Hash.ToLower())  $($_.Name)"
} | Set-Content release\SHA256SUMS.txt -Encoding ascii
