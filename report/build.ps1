# Build report/Report.pdf: pdflatex -> bibtex -> pdflatex -> pdflatex.
# Run from anywhere: powershell -ExecutionPolicy Bypass -File report/build.ps1
$ErrorActionPreference = 'Stop'
Push-Location $PSScriptRoot
try {
    $tex = @('-interaction=nonstopmode', '-halt-on-error', '-file-line-error', '-synctex=1', 'Report.tex')
    pdflatex @tex | Out-Null; if ($LASTEXITCODE) { throw 'pdflatex pass 1 failed: see Report.log' }
    bibtex Report | Out-Null; if ($LASTEXITCODE) { throw 'bibtex failed: see Report.blg' }
    pdflatex @tex | Out-Null; if ($LASTEXITCODE) { throw 'pdflatex pass 2 failed: see Report.log' }
    pdflatex @tex | Out-Null; if ($LASTEXITCODE) { throw 'pdflatex pass 3 failed: see Report.log' }

    $warnings = Select-String -Path Report.log -Pattern 'undefined|Overfull \\hbox' | Select-Object -ExpandProperty Line
    $todos = (Select-String -Path 'sections\*.tex', 'Report.tex' -Pattern '\\todo\{|\\tbd' | Measure-Object).Count
    Write-Host "Built $PSScriptRoot\Report.pdf"
    if ($warnings) { Write-Host "Log warnings:"; $warnings | ForEach-Object { Write-Host "  $_" } }
    Write-Host "Open placeholders (\todo / \tbd): $todos  (must be 0 before submitting)"
}
finally { Pop-Location }
