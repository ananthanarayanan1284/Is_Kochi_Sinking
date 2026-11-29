# Is Kochi Sinking? - one-time KoboToolbox setup (double-click KOBO_SETUP.bat).
# Asks for your Kobo API key, checks it, finds the ground report form, and stores the key ENCRYPTED for your Windows account
# only (in %APPDATA%\KochiKobo). The key is never shown, and nothing secret is written to the project folder.

$ErrorActionPreference = 'Stop'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$cfgDir = Join-Path $env:APPDATA 'KochiKobo'
New-Item -ItemType Directory -Force -Path $cfgDir | Out-Null

Write-Host ''
Write-Host '  Kochi ground sinking report - KoboToolbox alert setup'
Write-Host '  ----------------------------------------------------'
Write-Host '  Your API key is stored encrypted for your Windows account only. It is never shown.'
Write-Host ''
$server = Read-Host '  Kobo server (press Enter for kf.kobotoolbox.org; type eu.kobotoolbox.org if you use the EU server)'
if (-not $server) { $server = 'kf.kobotoolbox.org' }
$server = ($server.Trim() -replace '^https?://', '') -replace '/.*$', ''
$sec = Read-Host '  Paste your Kobo API key and press Enter' -AsSecureString
$bstr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($sec)
try { $key = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($bstr) } finally { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($bstr) }

try {
    $assets = Invoke-RestMethod -Uri "https://$server/api/v2/assets/?format=json&limit=300" -Headers @{ Authorization = "Token $key" } -TimeoutSec 60
} catch {
    Write-Host ''
    Write-Host '  Kobo did not accept this key (or the server name is wrong). Check the key and run KOBO_SETUP.bat again.'
    Read-Host '  Press Enter to close'; exit 1
}
$surveys = @($assets.results | Where-Object { $_.asset_type -eq 'survey' })
if (-not $surveys.Count) {
    Write-Host '  No forms in this account yet. Upload geonode_package\kobo\kochi_ground_report.xlsx in Kobo first (see README.md).'
    Read-Host '  Press Enter to close'; exit 1
}
$pick = @($surveys | Where-Object { $_.name -match 'kochi|sinking|ground' })
if ($pick.Count -ne 1) {
    Write-Host ''
    Write-Host '  Which form is the ground sinking report?'
    for ($i = 0; $i -lt $surveys.Count; $i++) { Write-Host ('   {0}. {1}' -f ($i + 1), $surveys[$i].name) }
    $n = [int](Read-Host '  Type its number')
    $pick = @($surveys[$n - 1])
}
$form = $pick[0]
Write-Host ''
Write-Host "  Form found: $($form.name)"
if (-not $form.deployment__active) {
    Write-Host '  WARNING: this form is NOT deployed yet, so nobody can send reports. In Kobo open the form and press DEPLOY.'
} else {
    Write-Host "  Deployed, with $($form.deployment__submission_count) report(s) so far."
}

$sec | ConvertFrom-SecureString | Set-Content -Path (Join-Path $cfgDir 'kobo_key.dat')
[ordered]@{ server = $server; asset_uid = $form.uid; asset_name = $form.name } | ConvertTo-Json |
    Set-Content -Path (Join-Path $cfgDir 'kobo_config.json') -Encoding UTF8
Write-Host '  Saved.'

$auto = Read-Host '  Start the alerts automatically every time Windows starts? (y/n)'
if ($auto -match '^[yY]') {
    $sh = New-Object -ComObject WScript.Shell
    $lnk = $sh.CreateShortcut((Join-Path ([Environment]::GetFolderPath('Startup')) 'Kochi Kobo alerts.lnk'))
    $lnk.TargetPath = Join-Path $here 'KOBO_WATCH.bat'
    $lnk.WorkingDirectory = $here
    $lnk.WindowStyle = 7
    $lnk.Save()
    Write-Host '  Added to Windows start-up (it starts minimised). To undo, delete "Kochi Kobo alerts" from shell:startup.'
}
Write-Host ''
Write-Host '  Done. Now double-click KOBO_WATCH.bat and keep its window open (it can be minimised).'
Read-Host '  Press Enter to close'
