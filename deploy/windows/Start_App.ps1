$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
try {
    Write-Host 'VS08 Validator - local Windows app' -ForegroundColor Cyan
    $vs08Python = $null
    foreach ($vs08CommandName in @('py', 'python', 'python3')) {
        $vs08Command = Get-Command $vs08CommandName -ErrorAction SilentlyContinue
        if (-not $vs08Command) { continue }
        $vs08Arguments = @()
        if ($vs08CommandName -eq 'py') { $vs08Arguments += '-3' }
        $vs08Arguments += @('-c', 'import sys; sys.exit(2) if sys.version_info < (3, 11) else print(sys.executable)')
        try {
            $vs08Candidate = & $vs08Command.Source @vs08Arguments 2>$null
            if ($LASTEXITCODE -eq 0 -and $vs08Candidate -and (Test-Path -LiteralPath ([string]$vs08Candidate))) {
                $vs08Python = [string]$vs08Candidate
                break
            }
        } catch { continue }
    }
    if (-not $vs08Python) {
        throw 'Python 3.11 or newer was not found. Install Python for Windows from python.org (include the Python launcher), then run Start_App.cmd again. If company policy blocks installation, contact IT.'
    }
    $vs08Venv = Join-Path $PSScriptRoot '.venv'
    $vs08VenvPython = Join-Path $vs08Venv 'Scripts\python.exe'
    if (-not (Test-Path -LiteralPath $vs08VenvPython)) {
        Write-Host 'Creating a private Python environment in this folder...'
        & $vs08Python -m venv $vs08Venv
        if ($LASTEXITCODE -ne 0) { throw 'Could not create the Python environment. Extract the ZIP to a writable local folder and retry.' }
    }
    $vs08Requirements = Join-Path $PSScriptRoot 'requirements.txt'
    $vs08Hash = (Get-FileHash -LiteralPath $vs08Requirements -Algorithm SHA256).Hash
    $vs08Marker = Join-Path $vs08Venv 'requirements.sha256'
    $vs08Installed = Test-Path -LiteralPath $vs08Marker
    if ($vs08Installed) { $vs08Installed = (Get-Content -LiteralPath $vs08Marker -Raw).Trim() -eq $vs08Hash }
    if (-not $vs08Installed) {
        Write-Host 'Installing app packages. Internet access is required on the first start.'
        & $vs08VenvPython -m pip install -r $vs08Requirements
        if ($LASTEXITCODE -ne 0) { throw 'Package installation failed. Check internet access and the messages above. Your IT team may need to configure access to the Python package index.' }
        Set-Content -LiteralPath $vs08Marker -Value $vs08Hash -Encoding ascii
    }
    $vs08Port = $null
    foreach ($vs08TryPort in 8501..8510) {
        $vs08Probe = [System.Net.Sockets.TcpListener]::new([System.Net.IPAddress]::Loopback, $vs08TryPort)
        try { $vs08Probe.Start(); $vs08Port = $vs08TryPort; break } catch { continue } finally { $vs08Probe.Stop() }
    }
    if (-not $vs08Port) { throw 'Ports 8501-8510 are already in use. Close an existing app instance and retry.' }
    Write-Host "Opening http://localhost:$vs08Port" -ForegroundColor Green
    Write-Host 'Keep this window open while using the app. Press Ctrl+C to stop.'
    & $vs08VenvPython -m streamlit run (Join-Path $PSScriptRoot 'streamlit_app.py') --server.address=127.0.0.1 "--server.port=$vs08Port" --server.headless=false --browser.gatherUsageStats=false
    if ($LASTEXITCODE -ne 0) { throw 'The app stopped with an error. See the messages above.' }
} catch {
    Write-Host $_.Exception.Message -ForegroundColor Red
    exit 1
}
