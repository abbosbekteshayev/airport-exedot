# Скрипт для запуска всех docker-compose файлов одновременно
# Использование: .\start-all.ps1

$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Write-Host "Starting all Docker containers..." -ForegroundColor Cyan

# Создаём общую сеть для всех сервисов
Write-Host "Creating shared network 'airport-network'..." -ForegroundColor Yellow
try {
    & docker network create airport-network -d bridge 2>$null
    Write-Host "Network created (or already exists)" -ForegroundColor Green
}
catch {
    Write-Host "Network may already exist" -ForegroundColor Yellow
}

# Массив с путями к docker-compose файлам
$composeFiles = @(
    @{ name = "Main App"; path = "$projectRoot"; file = "docker-compose.yml"; containerName = "my-python-app" },
    @{ name = "MinIO"; path = "$projectRoot\minio"; file = "docker-compose.yml"; containerName = "minio" },
    @{ name = "Redis"; path = "$projectRoot\redis"; file = "docker-compose.yml"; containerName = "redis" },
    @{ name = "Nginx"; path = "$projectRoot\nginx"; file = "docker-compose.yml"; containerName = "nginx" },
    @{ name = "Oracle DB"; path = "$projectRoot\oracle"; file = "docker-compose.yml"; containerName = "oracle-db" }
)

# --- Rebuild logic: if Dockerfile changed, rebuild app image ---
$dockerfilePath = Join-Path $projectRoot 'Dockerfile'
$hashFile = Join-Path $projectRoot '.dockerfile.hash'
if (Test-Path $dockerfilePath) {
    try {
        $currentHash = (Get-FileHash -Path $dockerfilePath -Algorithm SHA256).Hash
    }
    catch {
        Write-Host "Warning: unable to compute Dockerfile hash: $_" -ForegroundColor Yellow
        $currentHash = ""
    }
} else {
    $currentHash = ""
}

$prevHash = ""
if (Test-Path $hashFile) { $prevHash = Get-Content $hashFile -Raw }

if ($currentHash -ne $prevHash) {
    Write-Host "Dockerfile changed or no previous build detected — rebuilding app image..." -ForegroundColor Cyan
    try {
        Push-Location $projectRoot
        & docker-compose build --no-cache my-python-app
        $buildExit = $LASTEXITCODE
        Pop-Location
        if ($buildExit -ne 0) {
            Write-Host "Docker image build failed (exit code $buildExit)." -ForegroundColor Red
        } else {
            Write-Host "Docker image built successfully." -ForegroundColor Green
            if ($currentHash) { Set-Content -Path $hashFile -Value $currentHash }
        }
    }
    catch {
        Write-Host "Error during build: $_" -ForegroundColor Red
        if (Test-Path $projectRoot) { Pop-Location } 
    }
} else {
    Write-Host "Dockerfile unchanged since last build — skipping rebuild." -ForegroundColor Cyan
}

# First, start the Main App synchronously to satisfy services that depend on it
$main = $composeFiles | Where-Object { $_.name -eq 'Main App' }
if ($main) {
    Write-Host "Starting Main App (synchronously)..." -ForegroundColor Yellow
    Push-Location $main.path
    & docker-compose up -d
    Pop-Location
    Write-Host "Main App started." -ForegroundColor Green
}

$jobs = @()

# Start remaining services in parallel (exclude Main App)
foreach ($service in $composeFiles | Where-Object { $_.name -ne 'Main App' }) {
    Write-Host "Starting $($service.name)..." -ForegroundColor Yellow
    $job = Start-Job -ScriptBlock {
        param($servicePath, $serviceName)
        try {
            Push-Location $servicePath
            & docker-compose up -d
            Write-Host "$serviceName started successfully" -ForegroundColor Green
            Pop-Location
        }
        catch {
            Write-Host "Error starting $serviceName : $_" -ForegroundColor Red
            Pop-Location
        }
    } -ArgumentList $service.path, $service.name
    $jobs += $job
}

# Ждём завершения всех задач
Write-Host "`nWaiting for all services to finish starting..." -ForegroundColor Cyan
$jobs | Wait-Job | Out-Null

# Выводим результаты
Write-Host "`nRun results:" -ForegroundColor Cyan
foreach ($job in $jobs) {
    $result = Receive-Job -Job $job
    Write-Host $result
}

# Очищаем завершённые задачи
$jobs | Remove-Job

Write-Host "`nAll services started." -ForegroundColor Green
Write-Host "`nActive containers:" -ForegroundColor Cyan
& docker ps --format 'table {{.Names}}\t{{.Status}}\t{{.Ports}}'

# --- Проверка состояния контейнеров и автоматический перезапуск ---
function Test-ContainerAndRestart {
    param(
        [Parameter(Mandatory=$true)] $service, 
        [int] $retries = 3,
        [int] $waitSeconds = 5
    )

    $container = $service.containerName
    for ($i = 0; $i -le $retries; $i++) {
        # Получаем статус и (если доступно) health
        $status = & docker inspect -f '{{.State.Status}}' $container 2>$null
        $health = & docker inspect -f '{{if .State.Health}}{{.State.Health.Status}}{{end}}' $container 2>$null

        if ($status -eq 'running' -and ([string]::IsNullOrEmpty($health) -or $health -eq 'healthy')) {
            Write-Host "$($service.name) ($container) is running and healthy." -ForegroundColor Green
            return $true
        }

        Write-Host "$($service.name) ($container) not healthy (status=$status, health=$health). Attempting restart ($i/$retries)..." -ForegroundColor Yellow
        try {
            Push-Location $service.path
            & docker-compose up -d
            Pop-Location
        }
        catch {
            Write-Host "Error while trying to start $($service.name): $_" -ForegroundColor Red
            if (Test-Path -Path $service.path) { Pop-Location }
        }

        Start-Sleep -Seconds $waitSeconds
    }

    Write-Host "Failed to make $($service.name) ($container) healthy after $retries retries." -ForegroundColor Red
    return $false
}

Write-Host "`nVerifying containers and restarting unhealthy ones if needed..." -ForegroundColor Cyan
$allOk = $true
foreach ($svc in $composeFiles) {
    $ok = Test-ContainerAndRestart -service $svc -retries 3 -waitSeconds 5
    if (-not $ok) { $allOk = $false }
}

if ($allOk) { Write-Host "All containers are running and healthy." -ForegroundColor Green }
else { Write-Host "Some containers failed to reach healthy state. Check logs for details." -ForegroundColor Red }
