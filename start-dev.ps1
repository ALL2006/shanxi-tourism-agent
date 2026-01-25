# 智能启动脚本 - 自动选择可用端口
# 使用方法: .\start-dev.ps1 [backend|frontend|all]

param(
    [Parameter(Position=0)]
    [ValidateSet("backend", "frontend", "all", "stop")]
    [string]$Target = "all"
)

# 获取项目根目录（脚本所在目录）
$RootDir = $PSScriptRoot

# 导入端口配置
$PortConfigScript = Join-Path $RootDir "backend\app\config\ports.py"

function Get-PortConfig {
    $result = python -c "import sys; sys.path.insert(0, r'$RootDir\backend'); from app.config.ports import get_available_port_config; config = get_available_port_config(); print(f'{config[\"backend\"]},{config[\"frontend\"]}')"
    $parts = $result.Split(',')
    return @{
        Backend = [int]$parts[0]
        Frontend = [int]$parts[1]
    }
}

function Stop-AllProcesses {
    Write-Host "🛑 停止所有前后端进程..." -ForegroundColor Yellow

    # 停止后端进程
    Get-Process | Where-Object {
        $_.ProcessName -eq "python" -and
        $_.MainWindowTitle -match "uvicorn"
    } | Stop-Process -Force -ErrorAction SilentlyContinue

    # 停止前端进程 (node)
    Get-Process | Where-Object {
        $_.ProcessName -eq "node" -and
        $_.MainWindowTitle -match "vite"
    } | Stop-Process -Force -ErrorAction SilentlyContinue

    Write-Host "✅ 所有进程已停止" -ForegroundColor Green
}

function Start-Backend {
    $config = Get-PortConfig
    $BackendDir = Join-Path $RootDir "backend"

    Write-Host ""
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host "🚀 启动后端服务器" -ForegroundColor Cyan
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host "端口: $($config.Backend)" -ForegroundColor Green
    Write-Host "目录: $BackendDir" -ForegroundColor Gray
    Write-Host ""

    Set-Location $BackendDir
    $Env:PYTHONUNBUFFERED = "1"
    python -m uvicorn app.main:app --host 0.0.0.0 --port $config.Backend --reload
}

function Start-Frontend {
    $config = Get-PortConfig
    $FrontendDir = Join-Path $RootDir "frontend"

    Write-Host ""
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host "🚀 启动前端开发服务器" -ForegroundColor Cyan
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host "端口: $($config.Frontend)" -ForegroundColor Green
    Write-Host "目录: $FrontendDir" -ForegroundColor Gray
    Write-Host ""

    Set-Location $FrontendDir

    # 更新 .env 文件中的端口配置
    $EnvFile = Join-Path $FrontendDir ".env"
    $EnvContent = Get-Content $EnvFile -Raw
    $EnvContent = $EnvContent -replace 'VITE_API_BASE_URL=http://localhost:\d+', "VITE_API_BASE_URL=http://localhost:$($config.Backend)"
    $EnvContent | Set-Content $EnvFile -NoNewline

    # 更新 vite.config.ts 中的代理端口
    $ViteConfig = Join-Path $FrontendDir "vite.config.ts"
    $ViteContent = Get-Content $ViteConfig -Raw
    $ViteContent = $ViteContent -replace "target: 'http://localhost:\d+',", "target: 'http://localhost:$($config.Backend)',"
    $ViteContent | Set-Content $ViteConfig -NoNewline

    npm run dev
}

function Start-All {
    $config = Get-PortConfig

    Write-Host ""
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host "🚀 启动前后端服务" -ForegroundColor Cyan
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host "后端端口: $($config.Backend)" -ForegroundColor Green
    Write-Host "前端端口: $($config.Frontend)" -ForegroundColor Green
    Write-Host ""

    # 更新前端配置文件
    $FrontendDir = Join-Path $RootDir "frontend"
    $EnvFile = Join-Path $FrontendDir ".env"
    $EnvContent = Get-Content $EnvFile -Raw
    $EnvContent = $EnvContent -replace 'VITE_API_BASE_URL=http://localhost:\d+', "VITE_API_BASE_URL=http://localhost:$($config.Backend)"
    $EnvContent | Set-Content $EnvFile -NoNewline

    $ViteConfig = Join-Path $FrontendDir "vite.config.ts"
    $ViteContent = Get-Content $ViteConfig -Raw
    $ViteContent = $ViteContent -replace "target: 'http://localhost:\d+',", "target: 'http://localhost:$($config.Backend)',"
    $ViteContent | Set-Content $ViteConfig -NoNewline

    # 启动后端（后台）
    $BackendDir = Join-Path $RootDir "backend"
    Start-Process -FilePath "python" -ArgumentList "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", $config.Backend, "--reload" -WorkingDirectory $BackendDir -WindowStyle Minimized

    Write-Host "✅ 后端已启动 (端口: $($config.Backend))" -ForegroundColor Green

    # 启动前端
    Set-Location $FrontendDir
    npm run dev
}

# 主逻辑
switch ($Target) {
    "stop" {
        Stop-AllProcesses
    }
    "backend" {
        Start-Backend
    }
    "frontend" {
        Start-Frontend
    }
    "all" {
        Start-All
    }
}
