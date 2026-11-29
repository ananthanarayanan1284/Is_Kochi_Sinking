param([int]$Minutes = 2, [switch]$Once, [string]$TestFile, [string]$StateDir)
# Is Kochi Sinking? - watch the KoboToolbox form for new ground reports.
# Every few minutes it fetches new reports, shows a Windows notification for each one, and adds them to the GeoNode main map
# (layer "Ground reports from residents"), together with what the satellite measured at that spot.
# The Kobo API key is read from the encrypted file made by KOBO_SETUP.bat. It is never shown or written anywhere else.
# Close this window to stop watching.

$ErrorActionPreference = 'Stop'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$cfgDir = Join-Path $env:APPDATA 'KochiKobo'
if (-not $StateDir) { $StateDir = Join-Path $here 'state' }
$stateFile = Join-Path $StateDir 'progress.json'
$mapUrl = 'http://localhost/catalogue/#/map/20'
$container = 'django4geonode_project'
$dockerExe = (Get-Command docker -ErrorAction SilentlyContinue).Source
if (-not $dockerExe) { $dockerExe = 'C:\Users\anant\AppData\Local\Programs\DockerDesktop\resources\bin\docker.exe' }

# Choice labels, as in geonode_package/kobo/kochi_ground_report.xlsx
$PROBLEM = @{ crack_wall = 'Crack in a building wall'; crack_floor = 'Crack or sinking in a floor'; tilt = 'Building, wall or post tilting';
              door = 'Door or window starts to jam'; crack_road = 'Crack or dip in a road or compound wall'; water_rain = 'Waterlogging after rain';
              water_tide = 'Flooding at high tide'; well = 'Change in well water (level or salt)' }
$SINCE = @{ lt1 = 'Less than 1 year'; y1_3 = '1 to 3 years'; y3_5 = '3 to 5 years'; gt5 = 'More than 5 years'; dk = "Don't know" }
$SEVERITY = @{ minor = 'Minor'; moderate = 'Moderate'; severe = 'Severe' }
$WORSE = @{ yes = 'Yes'; no = 'No'; dk = "Don't know" }

function Log([string]$msg) { Write-Host ('[{0}] {1}' -f (Get-Date -Format 'dd MMM HH:mm'), $msg) }

function Read-Config {
    if ($TestFile) { return [pscustomobject]@{ server = 'test'; asset_uid = 'test'; asset_name = 'test file' } }
    $cfgFile = Join-Path $cfgDir 'kobo_config.json'
    $keyFile = Join-Path $cfgDir 'kobo_key.dat'
    if (-not (Test-Path $cfgFile) -or -not (Test-Path $keyFile)) { Log 'Not set up yet: run KOBO_SETUP.bat first.'; Read-Host 'Press Enter to close'; exit 1 }
    $cfg = Get-Content -Raw $cfgFile | ConvertFrom-Json
    $sec = Get-Content $keyFile | ConvertTo-SecureString
    $bstr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($sec)
    try { $k = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($bstr) } finally { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($bstr) }
    $cfg | Add-Member -NotePropertyName key -NotePropertyValue $k
    return $cfg
}

function Get-Reports($cfg, [long]$after) {
    if ($TestFile) {
        $all = (Get-Content -Raw -Encoding UTF8 $TestFile | ConvertFrom-Json).results
    } else {
        $q = [uri]::EscapeDataString('{"_id":{"$gt":' + $after + '}}')
        $url = "https://$($cfg.server)/api/v2/assets/$($cfg.asset_uid)/data/?format=json&limit=500&query=$q"
        $all = @()
        while ($url) {
            $r = Invoke-RestMethod -Uri $url -Headers @{ Authorization = "Token $($cfg.key)" } -TimeoutSec 60
            $all += @($r.results)
            $url = $r.next
        }
    }
    return @($all | Where-Object { [long]$_._id -gt $after } | Sort-Object { [long]$_._id })
}

function Convert-Report($s) {
    $lat = $null; $lon = $null
    if ($s._geolocation -and @($s._geolocation).Count -eq 2 -and $null -ne $s._geolocation[0]) {
        $lat = [double]$s._geolocation[0]; $lon = [double]$s._geolocation[1]
    } elseif ($s.location) {
        $p = ([string]$s.location).Trim() -split '\s+'; $lat = [double]$p[0]; $lon = [double]$p[1]
    }
    if ($null -eq $lat) { return $null }
    $prob = $PROBLEM[[string]$s.problem]
    if ([string]$s.problem -eq 'other') { $prob = 'Other: ' + [string]$s.problem_other }
    if (-not $prob) { $prob = [string]$s.problem }
    $when = [datetime]::SpecifyKind([datetime]::Parse([string]$s._submission_time, [Globalization.CultureInfo]::InvariantCulture), 'Utc').ToLocalTime()
    $notes = ([string]$s.notes).Trim()
    if (-not $notes) { $notes = 'No extra notes.' }
    if ($notes.Length -gt 500) { $notes = $notes.Substring(0, 500) + '...' }
    $photo = 'none'
    if ($s.photo) { $photo = 'yes' }
    $sev = [string]$s.severity
    $sevTxt = $SEVERITY[$sev]; if (-not $sevTxt) { $sevTxt = $sev }
    $sinceTxt = $SINCE[[string]$s.since]; if (-not $sinceTxt) { $sinceTxt = [string]$s.since }
    $worseTxt = $WORSE[[string]$s.worse]; if (-not $worseTxt) { $worseTxt = [string]$s.worse }
    return [ordered]@{ kobo_id = [long]$s._id; submitted = $when.ToString('dd MMM yyyy HH:mm', [Globalization.CultureInfo]::InvariantCulture)
                       problem = $prob; severity = $sevTxt; sev = $sev; since = $sinceTxt; worse = $worseTxt; notes = $notes; photo = $photo
                       lat = $lat; lon = $lon }
}

function Test-GeoNode {
    $ErrorActionPreference = 'Continue'
    $st = & $dockerExe ps --filter "name=$container" --format '{{.Status}}' 2>$null
    return ($LASTEXITCODE -eq 0 -and "$st" -like 'Up*')
}

function Send-ToGeoNode($reports) {
    $ErrorActionPreference = 'Continue'
    $json = ConvertTo-Json -InputObject @($reports) -Depth 4 -Compress
    $b64 = [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($json))
    $py = (Get-Content -Raw (Join-Path $here 'kobo_to_geonode.py')).Replace('__DATA__', $b64)
    $out = $py | & $dockerExe exec -i $container python - 2>$null
    $res = @{}
    foreach ($line in @($out)) {
        if ("$line" -like 'RESULT *') { $o = "$line".Substring(7) | ConvertFrom-Json; $res[[long]$o.kobo_id] = $o }
    }
    return $res
}

function Show-Toast([string]$title, [string]$body) {
    try {
        [void][Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime]
        [void][Windows.Data.Xml.Dom.XmlDocument, Windows.Data.Xml.Dom.XmlDocument, ContentType = WindowsRuntime]
        $e = { param($t) [Security.SecurityElement]::Escape($t) }
        $xml = '<toast activationType="protocol" launch="' + (& $e $mapUrl) + '"><visual><binding template="ToastGeneric"><text>' +
               (& $e $title) + '</text><text>' + (& $e $body) + '</text></binding></visual><actions><action content="Open the map" ' +
               'activationType="protocol" arguments="' + (& $e $mapUrl) + '"/></actions></toast>'
        $doc = New-Object Windows.Data.Xml.Dom.XmlDocument
        $doc.LoadXml($xml)
        $appId = '{1AC14E77-02E7-4E5D-B744-2EB1AE5198B7}\WindowsPowerShell\v1.0\powershell.exe'
        [Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier($appId).Show([Windows.UI.Notifications.ToastNotification]::new($doc))
    } catch {
        [console]::Beep(880, 300)
        Log "ALERT: $title - $body"
    }
}

# ---- main ----
$cfg = Read-Config
if (-not (Test-Path $StateDir)) { New-Item -ItemType Directory -Path $StateDir | Out-Null }
if (Test-Path $stateFile) { $state = Get-Content -Raw $stateFile | ConvertFrom-Json }
else { $state = [pscustomobject]@{ last_alerted = [long]-1; last_mapped = [long]-1; last_check = '' } }
Log "Watching '$($cfg.asset_name)' every $Minutes min. New reports pop up here and go on the main map. Close this window to stop."

while ($true) {
    try {
        $from = [Math]::Min([long]$state.last_alerted, [long]$state.last_mapped)
        $reps = @(Get-Reports $cfg $from | ForEach-Object { Convert-Report $_ } | Where-Object { $_ })
        $res = @{}
        $toMap = @($reps | Where-Object { $_.kobo_id -gt [long]$state.last_mapped })
        if ($toMap.Count) {
            if (Test-GeoNode) {
                $res = Send-ToGeoNode $toMap
                $done = @($toMap | Where-Object { $res.ContainsKey([long]$_.kobo_id) })
                if ($done.Count -eq $toMap.Count) {
                    $state.last_mapped = ($toMap | ForEach-Object { $_.kobo_id } | Measure-Object -Maximum).Maximum
                    Log "$($done.Count) report(s) added to the GeoNode main map."
                } else { Log 'GeoNode did not accept every report; will try again next time.' }
            } else { Log "GeoNode is not running: $($toMap.Count) report(s) will be put on the map once it is (START_GEONODE.bat)." }
        }
        $toAlert = @($reps | Where-Object { $_.kobo_id -gt [long]$state.last_alerted })
        if ($toAlert.Count) {
            if ([long]$state.last_alerted -lt 0 -and $toAlert.Count -gt 3) {
                Show-Toast "$($toAlert.Count) earlier ground reports" 'All reports sent so far are now on the GeoNode main map (purple dots).'
                Log "$($toAlert.Count) earlier reports found on the first run."
            } else {
                foreach ($r in $toAlert) {
                    $o = $res[[long]$r.kobo_id]
                    if ($o) { $where = "near $($o.area)"; $sat = "Satellite here: $($o.insar)" }
                    else { $where = ('at {0:N4} N, {1:N4} E' -f $r.lat, $r.lon); $sat = 'Satellite value: added when GeoNode runs' }
                    Show-Toast "New ground report: $($r.problem)" "$($r.severity), $where. $sat. Since: $($r.since)."
                    Log "NEW report $($r.kobo_id): $($r.problem) | $($r.severity) | $where | $sat"
                }
            }
            $state.last_alerted = ($toAlert | ForEach-Object { $_.kobo_id } | Measure-Object -Maximum).Maximum
        }
        $state.last_check = (Get-Date).ToString('s')
        $state | ConvertTo-Json | Set-Content -Path $stateFile -Encoding UTF8
    } catch {
        $m = $_.Exception.Message
        if ($m -match '401|403|Unauthorized|Forbidden') { $m = 'Kobo did not accept the API key. Run KOBO_SETUP.bat again.' }
        Log "Check failed: $m"
    }
    if ($Once) { break }
    Start-Sleep -Seconds (60 * $Minutes)
}
