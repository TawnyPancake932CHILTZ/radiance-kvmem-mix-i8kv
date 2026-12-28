param([switch]$NoBrowser)
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
$OutputEncoding = [System.Text.UTF8Encoding]::new($false)
$lab = Split-Path -Parent $PSScriptRoot
$venvPython = Join-Path $lab 'venv\Scripts\python.exe'
$consoleScript = Join-Path $lab 'console-kvmem\qwen4_console.py'
$consolePid = Join-Path $lab 'logs\kvmem-console.pid'
$consoleOut = Join-Path $lab 'logs\kvmem-console.stdout.log'
$consoleErr = Join-Path $lab 'logs\kvmem-console.stderr.log'

# Enables the KVMem observer issue-ahead fast path for workers started from this console.
# console-kvmem\qwen4_console.py also sets this for the worker process.
$env:RAD_KVMEM_PIPE = '1'

function Test-KvmemConsole {
    try {
        $response = Invoke-WebRequest -UseBasicParsing -Uri 'http://127.0.0.1:18653/api/ping' -TimeoutSec 2
        return $response.StatusCode -eq 200
    } catch {
        return $false
    }
}

if (-not (Test-KvmemConsole)) {
    if (Test-Path -LiteralPath $consolePid) {
        $old = (Get-Content -LiteralPath $consolePid -Raw).Trim()
        if ($old -match '^\d+$' -and (Get-Process -Id ([int]$old) -ErrorAction SilentlyContinue)) {
            Stop-Process -Id ([int]$old) -Force -ErrorAction SilentlyContinue
        }
    }
    $p = Start-Process -FilePath $venvPython -ArgumentList @($consoleScript) -WorkingDirectory $lab -WindowStyle Hidden -RedirectStandardOutput $consoleOut -RedirectStandardError $consoleErr -PassThru
    Set-Content -LiteralPath $consolePid -Value $p.Id -Encoding ascii
    for ($i = 0; $i -lt 50; $i++) {
        Start-Sleep -Milliseconds 200
        if (Test-KvmemConsole) { break }
    }
}

if (-not (Test-KvmemConsole)) {
    throw 'KVMem 网页控制台未能启动，请检查 H:\radiance-kvmem\logs\kvmem-console.stderr.log'
}

Write-Host 'KVMem 网页控制台已启动（模型由网页按钮控制）'
Write-Host '控制台：http://127.0.0.1:18653/'
Write-Host 'Worker API：http://127.0.0.1:18652/v1'
Write-Host '当前启动环境：RAD_KVMEM_PIPE=1（observer issue-ahead 快路径）'
Write-Host '点击网页中的“启动服务”加载模型；加载约需 50–70 秒。'
Write-Host '浏览器将自动打开；如果没打开，请手动访问上面的控制台地址。'
if (-not $NoBrowser) { Start-Process 'http://127.0.0.1:18653/' }
