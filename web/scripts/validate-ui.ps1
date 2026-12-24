param([switch]$UpdateVisuals)
$ErrorActionPreference = 'Stop'
$project = 'iac-ui-' + [guid]::NewGuid().ToString('N').Substring(0,12)
$compose = @('compose','-p',$project,'-f','compose.yaml','-f','compose.ui.yaml')
$previous = $env:UI_REPORT_DIR
Push-Location (Join-Path $PSScriptRoot '../..')
try {
    $env:UI_REPORT_DIR = "./build/validation/$project"
    New-Item -ItemType Directory -Path $env:UI_REPORT_DIR | Out-Null
    Write-Host "Reports: $env:UI_REPORT_DIR/html/index.html"
    # Inject a CDI alternative only into this disposable test image.
    $source = Get-Content -Raw -LiteralPath Dockerfile
    $copy = 'COPY web/tests/OutageAuthorizationService.java /app/src/main/java/org/jaalon/iacockpit/gateway/'
    if (-not $source.Contains('COPY . .')) { throw 'Application build context has changed' }
    $source.Replace('COPY . .', "COPY . .`n$copy") |
        Set-Content -Encoding Ascii -LiteralPath "$env:UI_REPORT_DIR/Dockerfile"
    docker @compose build app browser
    if ($LASTEXITCODE) { throw 'UI build failed' }
    docker @compose up -d --wait --wait-timeout 120 db app
    if ($LASTEXITCODE) {
        docker @compose logs --tail 60 app db
        throw 'Isolated application failed to start'
    }
    $run = @('run','--rm','--no-deps','-T')
    if ($UpdateVisuals) {
        $run += @('-v','./web/tests/e2e/visual:/tests/tests/e2e/visual','browser',
                  './node_modules/.bin/playwright','test','--grep','project list at','--update-snapshots=changed')
    } else {
        $run += 'browser'
    }
    docker @compose @run
    if ($LASTEXITCODE) { throw 'UI validation failed. See the HTML report.' }
} finally {
    docker @compose down --volumes --rmi local
    $cleanup = $LASTEXITCODE
    $env:UI_REPORT_DIR = $previous
    Pop-Location
    if ($cleanup) { throw "Cleanup failed for $project" }
}
