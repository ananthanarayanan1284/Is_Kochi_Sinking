param(
    [string]$Url,
    [string]$OutPrefix,
    [string[]]$Eval = @(),       # JS to run before each screenshot; 'none' just shoots
    [int]$Load = 15,
    [int]$Settle = 7,
    [int]$W = 1500,
    [int]$H = 950
)
# Drives a throwaway headless Chrome through the DevTools protocol. The user's own browser profile is not touched.
$port = Get-Random -Minimum 9300 -Maximum 9900
$prof = Join-Path $env:TEMP ('gn_cdp_' + [guid]::NewGuid().ToString('N'))
$chrome = 'C:\Program Files\Google\Chrome\Application\chrome.exe'
$p = Start-Process -FilePath $chrome -PassThru -WindowStyle Hidden -ArgumentList @(
    '--headless=new', '--disable-gpu', '--hide-scrollbars', '--no-first-run', '--no-default-browser-check',
    "--remote-debugging-port=$port", "--user-data-dir=$prof", "--window-size=$W,$H", 'about:blank')
$page = $null
foreach ($i in 1..40) {
    Start-Sleep -Milliseconds 400
    try { $page = (Invoke-RestMethod "http://127.0.0.1:$port/json/list" -TimeoutSec 2) | Where-Object { $_.type -eq 'page' } | Select-Object -First 1 } catch {}
    if ($page) { break }
}
if (-not $page) { 'chrome did not start'; try { $p.Kill() } catch {}; return }

$ws = New-Object System.Net.WebSockets.ClientWebSocket
$ws.ConnectAsync([Uri]$page.webSocketDebuggerUrl, [Threading.CancellationToken]::None).Wait()
$script:id = 0
$script:errs = New-Object System.Collections.ArrayList

function Recv {
    $buf = New-Object byte[] 1048576
    $seg = New-Object System.ArraySegment[byte] -ArgumentList (, $buf)
    $ms = New-Object IO.MemoryStream
    do {
        $r = $ws.ReceiveAsync($seg, [Threading.CancellationToken]::None).Result
        $ms.Write($buf, 0, $r.Count)
    } while (-not $r.EndOfMessage)
    [Text.Encoding]::UTF8.GetString($ms.ToArray())
}

function Cdp([string]$method, $params = @{}) {
    $script:id++
    $json = @{ id = $script:id; method = $method; params = $params } | ConvertTo-Json -Depth 8 -Compress
    $b = [Text.Encoding]::UTF8.GetBytes($json)
    $seg = New-Object System.ArraySegment[byte] -ArgumentList (, $b)
    $ws.SendAsync($seg, 'Text', $true, [Threading.CancellationToken]::None).Wait()
    $want = '"id":' + $script:id + ','
    $want2 = '"id":' + $script:id + '}'
    while ($true) {
        $s = Recv
        if ($s.StartsWith('{"id":' + $script:id)) {
            if ($s.Length -gt 20000000) { return $s }
            return ($s | ConvertFrom-Json)
        }
        if ($s -match '"method":"Runtime.exceptionThrown"') { $m = [regex]::Match($s, '"description":"(.{0,420})'); [void]$script:errs.Add($(if ($m.Success) { $m.Groups[1].Value } else { $s.Substring(0, [Math]::Min(300, $s.Length)) })) }
    }
}

[void](Cdp 'Page.enable'); [void](Cdp 'Runtime.enable')
[void](Cdp 'Page.navigate' @{ url = $Url })
Start-Sleep -Seconds $Load
$n = 0
if ($Eval.Count -eq 0) { $Eval = @('none') }
foreach ($js in $Eval) {
    $n++
    if ($js -like 'click:*') {
        $xy = $js.Substring(6).Split(',')
        foreach ($type in 'mouseMoved','mousePressed','mouseReleased') {
            [void](Cdp 'Input.dispatchMouseEvent' @{ type = $type; x = [int]$xy[0]; y = [int]$xy[1]; button = $(if ($type -eq 'mouseMoved') { 'none' } else { 'left' }); clickCount = 1 })
        }
        Start-Sleep -Seconds $Settle
    } elseif ($js -ne 'none') {
        $r = Cdp 'Runtime.evaluate' @{ expression = $js; returnByValue = $true; awaitPromise = $true }
        $v = $r.result.result.value
        if ($null -ne $v) { "[$n] $v" }
        if ($r.result.exceptionDetails) { "[$n] JS error: $($r.result.exceptionDetails.text)" }
        Start-Sleep -Seconds $Settle
    }
    $shot = Cdp 'Page.captureScreenshot' @{ format = 'png' }
    $f = "$OutPrefix$n.png"
    [IO.File]::WriteAllBytes($f, [Convert]::FromBase64String($shot.result.data))
    "saved $f"
}
if ($script:errs.Count) { "page errors: $($script:errs.Count)"; $script:errs | Select-Object -First 3 }
try { $ws.Dispose() } catch {}
try { $p.Kill() } catch {}
Start-Sleep -Milliseconds 400
Remove-Item -Recurse -Force $prof -ErrorAction SilentlyContinue
