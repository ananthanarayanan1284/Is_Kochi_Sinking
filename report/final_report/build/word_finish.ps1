param([string]$Docx, [string]$Pdf)
# Open the generated report in Word, update the table of contents and fields, save it, and export a PDF.
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
$doc = $null
try {
    $doc = $word.Documents.Open($Docx, $false, $false)
    foreach ($t in $doc.TablesOfContents) { $t.Update() | Out-Null }
    $doc.Fields.Update() | Out-Null
    $doc.Save()
    $doc.ExportAsFixedFormat($Pdf, 17)
    "saved and exported"
} catch {
    "Word error: $($_.Exception.Message)"
} finally {
    try { if ($doc) { $doc.Close([ref]0) } } catch {}
    try { $word.Quit() } catch {}
}
