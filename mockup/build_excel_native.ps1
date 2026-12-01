$ErrorActionPreference = 'Stop'
$project = Split-Path $PSScriptRoot -Parent
$source = Join-Path $PSScriptRoot 'G1_5_Mapper_Mockup_EN.xlsx'
$target = Join-Path $PSScriptRoot 'G1_5_Mapper_Excel.xlsx'
$excel = $null
$book = $null
try {
    $excel = New-Object -ComObject Excel.Application
    $excel.Visible = $false
    $excel.DisplayAlerts = $false
    $excel.AskToUpdateLinks = $false
    $excel.AutomationSecurity = 3
    $book = $excel.Workbooks.Open($source, 0, $true)
    foreach ($name in @('New OCL', 'New OCL Fields', 'New OCL Notes')) {
        $book.Worksheets.Item($name).Delete()
    }
    $inputSheet = $book.Worksheets.Add()
    $inputSheet.Name = 'OCL Import'
    $rawSheet = $book.Worksheets.Add()
    $rawSheet.Name = 'OCL PDF Raw'
    $review = $book.Worksheets.Add()
    $review.Name = 'OCL Review'
    foreach ($sheet in @($inputSheet, $rawSheet, $review)) {
        $sheet.Cells.Font.Name = 'Calibri'
        $sheet.Cells.Font.Size = 11
        $sheet.Columns.Item('A:A').ColumnWidth = 28
        $sheet.Columns.Item('B:B').ColumnWidth = 70
        $sheet.Columns.Item('C:F').ColumnWidth = 30
        $sheet.Rows.Item(1).RowHeight = 36
        $sheet.Range('A1:F1').Interior.Color = 4008980
        $sheet.Range('A1:F1').Font.Color = 16777215
        $sheet.Range('A1:F1').Font.Size = 20
        $sheet.Range('A1:F1').Font.Bold = $true
    }
    $inputSheet.Range('A1').Value2 = 'Orderchecklist in Excel importieren'
    $inputSheet.Range('A3').Value2 = '1. PDF-Pfad in B5 eintragen (vollstaendiger lokaler Pfad, ohne Anfuehrungszeichen).'
    $inputSheet.Range('A4').Value2 = '2. In Excel: Daten > Alle aktualisieren. Ergebnisse erscheinen unter OCL PDF Raw.'
    $inputSheet.Range('A5').Value2 = 'PDF-Dateipfad'
    $inputSheet.Range('B5').NumberFormat = '@'
    $inputSheet.Range('B5').Interior.Color = 14408667
    $book.Names.Add('OCLPdfPath', "='OCL Import'!`$B`$5") | Out-Null
    $inputSheet.Range('A7').Value2 = '3. Erkannte Inhalte pruefen und bestaetigte Werte unter OCL Review erfassen.'
    $inputSheet.Range('A9').Value2 = 'Importstatus'
    $inputSheet.Range('B9').Formula = '=IF(B5="","PDF-Pfad eintragen; danach Daten > Alle aktualisieren.",IF(B5<>''OCL PDF Raw''!A6,"PDF geaendert: Daten > Alle aktualisieren.",''OCL PDF Raw''!F6))'
    $inputSheet.Range('A11').Value2 = 'Wichtig: PDF-Tabellentext ist keine bestaetigte Formularauswahl.'
    $inputSheet.Range('A12').Value2 = 'Scans, Checkboxen und nicht gedruckte Formularwerte manuell pruefen. Kein OCR.'
    $inputSheet.Range('A13').Value2 = 'Neue Datei: alte Pruefwerte in OCL Review leeren; keine automatische Auftrags- oder BOM-Zuordnung.'
    $inputSheet.Range('A14').Value2 = 'Voraussetzung: Excel Desktop fuer Windows mit PDF-Connector (Power Query).'
    $inputSheet.Hyperlinks.Add($inputSheet.Range('A16'), '', "'OCL PDF Raw'!A1", '', 'Importierte PDF-Inhalte ansehen') | Out-Null
    $inputSheet.Hyperlinks.Add($inputSheet.Range('A17'), '', "'OCL Review'!A1", '', 'Werte fachlich pruefen') | Out-Null
    $inputSheet.Hyperlinks.Add($inputSheet.Range('A18'), '', "'START'!A1", '', 'Zurueck zu START') | Out-Null
    $rawSheet.Range('A1').Value2 = 'PDF-Inhalte / unbestaetigte Rohdaten'
    $rawSheet.Range('A2').Value2 = 'Der Status und Quellpfad beziehen sich auf die letzte abgeschlossene Aktualisierung.'
    $query = @'
let
    Source = Excel.CurrentWorkbook(){[Name="OCLPdfPath"]}[Content],
    Path = Text.Trim(Text.From(Source{0}[Column1] ?? "")),
    Columns = {"SourcePDF", "PDFSection", "Kind", "Row", "ExtractedText", "Status"},
    Attempt = try Pdf.Tables(File.Contents(Text.Trim(Text.From(Excel.CurrentWorkbook(){[Name="OCLPdfPath"]}[Content]{0}[Column1] ?? ""))), [Implementation="1.3"]),
    Sections = if Path = "" or Attempt[HasError] then #table({}, {}) else Table.SelectRows(Attempt[Value], each [Kind] = "Table"),
    Rows = List.Combine(List.Transform(Table.ToRecords(Sections), (pdfSection) =>
        List.Transform(List.Positions(Table.ToRows(pdfSection[Data])), (i) =>
            {Path, pdfSection[Id], pdfSection[Kind], i + 1,
             Text.Combine(List.Transform(Table.ToRows(pdfSection[Data]){i}, each if _ = null then "" else Text.From(_)), " | "),
             "REVIEW REQUIRED - table text only"}))),
    Output = if Path = "" then #table(Columns, {{Path, "", "", null, "", "NO PDF - enter path on OCL Import and refresh"}})
        else if Attempt[HasError] then #table(Columns, {{Path, "", "", null, "", "IMPORT ERROR - check file and PDF connector"}})
        else if List.IsEmpty(Rows) then #table(Columns, {{Path, "", "", null, "", "NO TABLES - scan or unsupported layout; manual review required"}})
        else #table(Columns, Rows)
in
    Output
'@
    $book.Queries.Add('OCL_PDF_Import', $query) | Out-Null
    $connection = 'OLEDB;Provider=Microsoft.Mashup.OleDb.1;Data Source=$Workbook$;Location=OCL_PDF_Import;Extended Properties=""'
    $list = $rawSheet.ListObjects.Add(0, $connection, $null, 1, $rawSheet.Range('A5'))
    $list.Name = 'ExcelNativeOCLRaw'
    $list.QueryTable.CommandType = 2
    $list.QueryTable.CommandText = 'SELECT * FROM [OCL_PDF_Import]'
    $list.QueryTable.BackgroundQuery = $false
    $list.QueryTable.RefreshOnFileOpen = $false
    $list.QueryTable.Refresh($false) | Out-Null
    $rawSheet.Columns.Item('E:E').ColumnWidth = 95
    $rawSheet.Columns.Item('F:F').ColumnWidth = 60
    $rawSheet.UsedRange.WrapText = $true
    $review.Range('A1').Value2 = 'Orderchecklist / fachliche Pruefung'
    $review.Range('A2').Value2 = 'Eingabeblatt: Werte werden manuell bestaetigt. Vor einer neuen PDF vorherige Werte leeren.'
    $headers = @('Feld', 'Bestaetigter Wert', 'Quell-PDF', 'PDF-Seite / Abschnitt', 'Pruefstatus', 'Notiz', 'Quellenabgleich')
    for ($c = 0; $c -lt $headers.Count; $c++) { $review.Cells.Item(5, $c + 1).Value2 = $headers[$c] }
    $fields = @('unit_model', 'order_date', 'quantity', 'packaging', 'control_panel_language', 'user_manual_language', 'destination_country', 'installation_country', 'transport_method', 'steam_feeding', 'technical_area', 'generator_purge', 'prion_cycle', 'altitude', 'electrical_connection_position', 'electrical_supply_position', 'compressed_air_position', 'steam_supply_position', 'blow_off', 'blow_off_collection', 'softened_water', 'remote_steam_generator', 'visual_level', 'eco2', 'jacket_316l', 'polishing', 'remote_vacuum_pump', 'vessel_316ti', 'vacuum_pump_frame', 'pressure_reducer', 'barcode', 'conveyors', 'ncg_sensor', 'validation', 'iq_oq_fat')
    $review.Range('A6:F40').NumberFormat = '@'
    for ($i = 0; $i -lt $fields.Count; $i++) {
        $review.Cells.Item(6 + $i, 1).Value2 = $fields[$i]
        $review.Cells.Item(6 + $i, 5).Value2 = 'UNREVIEWED'
        $r = 6 + $i
        $review.Cells.Item($r, 7).Formula = "=IF(B$r="""",""OPEN"",IF(OR(C$r<>'OCL Import'!`$B`$5,C$r<>'OCL PDF Raw'!`$A`$6),""SOURCE MISMATCH"",IF(E$r=""CONFIRMED"",""CONFIRMED"",""REVIEW REQUIRED"")))"
    }
    $review.Columns.Item('G:G').ColumnWidth = 30
    $reviewTable = $review.ListObjects.Add(1, $review.Range('A5:G40'), $null, 1)
    $reviewTable.Name = 'OCLManualReview'
    $separator = $excel.International(5)
    $review.Range('E6:E40').Validation.Add(3, 1, 1, "UNREVIEWED${separator}CONFIRMED${separator}UNCLEAR")
    $start = $book.Worksheets.Item('START')
    $start.Range('D13').Hyperlinks.Delete()
    $start.Hyperlinks.Add($start.Range('D13'), '', "'OCL Import'!A1", '', 'Neue Orderchecklist in Excel importieren') | Out-Null
    $start.Activate()
    $savePath = Join-Path $PSScriptRoot ('native-' + [guid]::NewGuid().ToString('N') + '.xlsx')
    $book.SaveAs($savePath, 51)
    Write-Output "Created: $target"
    Write-Output "Queries: $($book.Queries.Count); sheets: $($book.Worksheets.Count); initial import rows: $($list.ListRows.Count)"
    $book.Close($false)
    $book = $null
    Move-Item -LiteralPath $savePath -Destination $target -Force
} finally {
    if ($null -ne $book) { $book.Close($false) }
    if ($null -ne $excel) { $excel.Quit(); [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($excel) }
    [GC]::Collect()
    [GC]::WaitForPendingFinalizers()
}
