$ErrorActionPreference = 'Stop'
$excel = New-Object -ComObject Excel.Application
$excel.Visible = $false
$excel.DisplayAlerts = $false
$book = $null
try {
    $book = $excel.Workbooks.Add()
    $book.Worksheets.Item(1).Range('B5').Value2 = ''
    $book.Worksheets.Item(1).Name = 'Input'
    $book.Names.Add('OCLPdfPath', "=Input!`$B`$5") | Out-Null
    $outputSheet = $book.Worksheets.Add()
    $outputSheet.Name = 'Output'
    $script = Get-Content (Join-Path $PSScriptRoot 'build_excel_native.ps1') -Raw
    $formula = [regex]::Match($script, "(?s)\`$query = @'\r?\n(.*?)\r?\n'@").Groups[1].Value
    if (-not $formula) { throw 'No formula extracted' }
    $book.Queries.Add('TestImport', $formula) | Out-Null
    $list = $outputSheet.ListObjects.Add(0, 'OLEDB;Provider=Microsoft.Mashup.OleDb.1;Data Source=$Workbook$;Location=TestImport;Extended Properties=""', $null, 1, $outputSheet.Range('A1'))
    $list.QueryTable.CommandType = 2
    $list.QueryTable.CommandText = 'SELECT * FROM [TestImport]'
    $list.QueryTable.Refresh($false) | Out-Null
    if ($outputSheet.Range('F2').Value2 -notlike 'NO PDF*') { throw 'Blank input failed' }
    $project = Split-Path $PSScriptRoot -Parent
    $pdf = Join-Path $project '00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/21001397_21-000508_21004536.pdf'
    $book.Worksheets.Item('Input').Range('B5').Value2 = $pdf
    $list.QueryTable.Refresh($false) | Out-Null
    Write-Output "Real PDF rows: $($list.ListRows.Count); status: $($outputSheet.Range('F2').Value2)"
    if ($outputSheet.Range('F2').Value2 -notlike 'REVIEW REQUIRED*') { throw 'Real PDF import failed' }
    $book.Worksheets.Item('Input').Range('B5').Value2 = (Join-Path $project 'missing-checklist.pdf')
    $list.QueryTable.Refresh($false) | Out-Null
    if ($outputSheet.Range('F2').Value2 -notlike 'IMPORT ERROR*') { throw 'Missing file handling failed' }
    Write-Output 'PASS: empty path, real PDF, missing file'
    $book.Close($false)
    $book = $null
    $nativePath = Join-Path $PSScriptRoot 'G1_5_Mapper_Excel.xlsx'
    $book = $excel.Workbooks.Open($nativePath, 0, $true)
    if ($book.Worksheets.Count -ne 57 -or $book.Queries.Count -ne 1) { throw 'Native workbook structure failed' }
    $book.Worksheets.Item('OCL Import').Range('B5').Value2 = $pdf
    $book.Worksheets.Item('OCL PDF Raw').ListObjects.Item('ExcelNativeOCLRaw').QueryTable.Refresh($false) | Out-Null
    $review = $book.Worksheets.Item('OCL Review')
    $review.Range('B6').Value2 = 'VS 4/1'
    $review.Range('C6').Value2 = $pdf
    $review.Range('E6').Value2 = 'CONFIRMED'
    $excel.Calculate()
    if ($review.Range('G6').Value2 -ne 'CONFIRMED') { throw "Confirmation formula failed: $($review.Range('G6').Value2)" }
    $book.Worksheets.Item('OCL Import').Range('B5').Value2 = 'different.pdf'
    $excel.Calculate()
    if ($review.Range('G6').Value2 -ne 'SOURCE MISMATCH') { throw 'Stale source check failed' }
    Write-Output 'PASS: saved workbook reopened, PDF refreshed, confirmation and stale source formulas'
} finally {
    if ($book) { $book.Close($false) }
    $excel.Quit()
}
