param([switch]$NoBrowser)
# Is Kochi Sinking? - reopen GeoNode.
# Starts Docker Desktop if needed, starts the GeoNode containers in order, waits until the site answers,
# then opens the main map. Safe to run when everything is already running. It never deletes anything.

$dockerExe = (Get-Command docker -ErrorAction SilentlyContinue).Source
if (-not $dockerExe) { $dockerExe = 'C:\Users\anant\AppData\Local\Programs\DockerDesktop\resources\bin\docker.exe' }
$desktop = @('C:\Users\anant\AppData\Local\Programs\DockerDesktop\Docker Desktop.exe',
             'C:\Program Files\Docker\Docker\Docker Desktop.exe') | Where-Object { Test-Path -LiteralPath $_ } | Select-Object -First 1
$site = 'http://localhost/'
$mainMap = 'http://localhost/catalogue/#/map/20'
$order = 'db4geonode_project', 'redis4geonode_project', 'memcached4geonode_project', 'gsconf4geonode_project',
         'geoserver4geonode_project', 'django4geonode_project', 'celery4geonode_project', 'nginx4geonode_project',
         'letsencrypt4geonode_project'

function Engine-Ready { $v = & $dockerExe info --format '{{.ServerVersion}}' 2>$null; return ($LASTEXITCODE -eq 0 -and $v) }

Write-Host 'Is Kochi Sinking? - starting GeoNode'

# 1. Docker Desktop
if (-not (Engine-Ready)) {
    if (-not $desktop) { Write-Host 'Docker Desktop is not installed where expected. Start it by hand, then run this again.'; exit 1 }
    Write-Host '1/3 Starting Docker Desktop...'
    Start-Process -FilePath $desktop
    $t0 = Get-Date
    while (-not (Engine-Ready)) {
        if (((Get-Date) - $t0).TotalSeconds -gt 300) { Write-Host 'Docker did not start within 5 minutes. Open Docker Desktop by hand, then run this again.'; exit 1 }
        Start-Sleep -Seconds 5
    }
} else { Write-Host '1/3 Docker is already running.' }

# 2. Containers, in dependency order
$running = @(& $dockerExe ps --filter 'name=4geonode_project' --format '{{.Names}}')
$started = 0
foreach ($c in $order) {
    if ($running -notcontains $c) { $null = & $dockerExe start $c; $started++ }
}
if ($started) { Write-Host "2/3 Started $started GeoNode containers." } else { Write-Host '2/3 GeoNode containers are already running.' }

# 3. Wait until GeoNode and GeoServer are healthy and the site answers
Write-Host '3/3 Waiting for GeoNode to answer (usually 1-2 minutes)...'
$t0 = Get-Date
while ($true) {
    $st = & $dockerExe ps --filter 'name=4geonode_project' --format '{{.Names}}|{{.Status}}'
    $healthy = ($st | Where-Object { $_ -like 'django*' -and $_ -like '*(healthy)*' }) -and ($st | Where-Object { $_ -like 'geoserver*' -and $_ -like '*(healthy)*' })
    $ok = $false
    if ($healthy) { try { $ok = (Invoke-WebRequest -UseBasicParsing -TimeoutSec 15 -Uri $site).StatusCode -eq 200 } catch {} }
    if ($ok) { break }
    if (((Get-Date) - $t0).TotalSeconds -gt 600) { Write-Host 'GeoNode did not answer within 10 minutes. Check the containers in Docker Desktop.'; exit 1 }
    Start-Sleep -Seconds 10
}
Write-Host "GeoNode is ready after $([int]((Get-Date) - $t0).TotalSeconds) s: $site"
Write-Host "  Main map:  $mainMap"
Write-Host '  Time map:  http://localhost/catalogue/#/map/21'
Write-Host '  GeoStory:  http://localhost/catalogue/#/geostory/28'
Write-Host '  Dashboard: http://localhost/catalogue/#/dashboard/29'
if (-not $NoBrowser) { Start-Process $mainMap }
