@echo off
REM Скрипт для запуска всех docker-compose файлов
REM Использование: start-all.bat

echo.
echo ===================================================
echo       Запуск всех Docker контейнеров
echo ===================================================
echo.

set "PROJECT_ROOT=%~dp0"

REM Создаём общую сеть
echo [0/4] Создание общей сети 'airport-network'...
docker network create airport-network -d bridge 2>nul
echo OK

echo.
echo [1/4] Запуск Main App...
cd /d "%PROJECT_ROOT%"
docker-compose up -d
if %errorlevel% neq 0 (
    echo ERROR: Ошибка при запуске Main App
    pause
    exit /b 1
)

echo.
echo [2/4] Запуск MinIO...
cd /d "%PROJECT_ROOT%minio"
docker-compose up -d
if %errorlevel% neq 0 (
    echo ERROR: Ошибка при запуске MinIO
    pause
    exit /b 1
)

echo.
echo [3/4] Запуск Nginx...
cd /d "%PROJECT_ROOT%nginx"
docker-compose up -d
if %errorlevel% neq 0 (
    echo ERROR: Ошибка при запуске Nginx
    pause
    exit /b 1
)

echo.
echo [4/4] Запуск Oracle DB...
cd /d "%PROJECT_ROOT%oracle"
docker-compose up -d
if %errorlevel% neq 0 (
    echo ERROR: Ошибка при запуске Oracle DB
    pause
    exit /b 1
)

echo.
echo ===================================================
echo            Все сервисы запущены!
echo ===================================================
echo.

cd /d "%PROJECT_ROOT%"
docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"

pause
