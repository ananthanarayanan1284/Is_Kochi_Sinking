# Final check as an anonymous visitor: everything public, right counts, right numbers.
$b = 'http://localhost'
$ds = Invoke-RestMethod "$b/api/v2/datasets?page_size=100" -TimeoutSec 30
"datasets: $($ds.total) (expected 19: 18 + kerala_district_boundary)"
$maps = Invoke-RestMethod "$b/api/v2/maps" -TimeoutSec 30
"maps: $($maps.total) -> $(($maps.maps | ForEach-Object { "$($_.pk): $($_.title)" }) -join ' | ')"
$apps = Invoke-RestMethod "$b/api/v2/geoapps" -TimeoutSec 30
"geoapps: $($apps.total) -> $(($apps.geoapps | ForEach-Object { "$($_.pk) $($_.resource_type): $($_.title)" }) -join ' | ')"
$docs = Invoke-RestMethod "$b/api/v2/documents" -TimeoutSec 30
"documents: $($docs.total)"
$bad = @($ds.datasets | Where-Object { $_.title -like '*_ *' })
"titles with underscore damage: $($bad.Count)"
$nostyle = @($ds.datasets | Where-Object { $_.alternate -like 'geonode:kochi*' -or $_.alternate -eq 'geonode:ernakulam_district' } | Where-Object { -not $_.abstract })
"project layers without an abstract: $($nostyle.Count)"
$w = 'version=1.0.0&service=WFS&request=GetFeature&outputFormat=application/json&propertyName=area_km2'
$z = Invoke-RestMethod "$b/geoserver/ows?$w&typeName=geonode:kochi_risk_zones_confirmed" -TimeoutSec 60
$sum = ($z.features | ForEach-Object { $_.properties.area_km2 } | Measure-Object -Sum).Sum
"confirmed zones served by GeoServer: $($z.features.Count) polygons, $([Math]::Round($sum, 3)) km2 (expected 363, 24.518)"
$w2 = 'version=1.0.0&service=WFS&request=GetFeature&outputFormat=application/json&propertyName=name,med_mm,cum_end&CQL_FILTER=' + [uri]::EscapeDataString("name LIKE 'Edakochi%'")
$e = Invoke-RestMethod "$b/geoserver/ows?$w2&typeName=geonode:kochi_areas" -TimeoutSec 60
"Edakochi: median $($e.features[0].properties.med_mm), total $($e.features[0].properties.cum_end) (expected -11.14, -91)"
foreach ($p in '/catalogue/#/map/20', '/catalogue/#/map/21', '/catalogue/#/geostory/28', '/catalogue/#/dashboard/29') {
    $r = Invoke-WebRequest "$b$p" -UseBasicParsing -TimeoutSec 30
    "$p -> $($r.StatusCode)"
}
