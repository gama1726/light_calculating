# Скрипт запуска калькулятора освещения
Write-Host "🚀 Запуск калькулятора освещения..." -ForegroundColor Green
Write-Host ""

# Проверка наличия Python
if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    Write-Host "❌ Python не найден! Установите Python 3.11+" -ForegroundColor Red
    exit 1
}

# Проверка наличия Node.js
if (-not (Get-Command node -ErrorAction SilentlyContinue)) {
    Write-Host "❌ Node.js не найден! Установите Node.js" -ForegroundColor Red
    exit 1
}

# Проверка наличия npm
if (-not (Get-Command npm -ErrorAction SilentlyContinue)) {
    Write-Host "❌ npm не найден! Установите npm" -ForegroundColor Red
    exit 1
}

Write-Host "✅ Все зависимости найдены" -ForegroundColor Green
Write-Host ""

# Установка Python зависимостей
Write-Host "📦 Установка Python зависимостей..." -ForegroundColor Yellow
pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Ошибка установки Python зависимостей" -ForegroundColor Red
    exit 1
}

# Установка Node.js зависимостей
Write-Host "📦 Установка Node.js зависимостей..." -ForegroundColor Yellow
npm install
if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Ошибка установки Node.js зависимостей" -ForegroundColor Red
    exit 1
}

Write-Host "✅ Все зависимости установлены" -ForegroundColor Green
Write-Host ""

# Запуск backend
Write-Host "🔧 Запуск FastAPI backend..." -ForegroundColor Cyan
Start-Process -FilePath "python" -ArgumentList "main.py" -WindowStyle Normal -PassThru

# Ожидание запуска backend
Write-Host "⏳ Ожидание запуска backend..." -ForegroundColor Yellow
Start-Sleep -Seconds 3

# Запуск frontend
Write-Host "🎨 Запуск React frontend..." -ForegroundColor Cyan
Start-Process -FilePath "npm" -ArgumentList "start" -WindowStyle Normal -PassThru

Write-Host ""
Write-Host "🎉 Приложение запущено!" -ForegroundColor Green
Write-Host "📍 Backend: http://localhost:8000" -ForegroundColor Blue
Write-Host "📍 Frontend: http://localhost:3000" -ForegroundColor Blue
Write-Host ""
Write-Host "Нажмите Ctrl+C для остановки..." -ForegroundColor Yellow

# Ожидание завершения
try {
    while ($true) {
        Start-Sleep -Seconds 1
    }
} catch {
    Write-Host ""
    Write-Host "👋 Завершение работы..." -ForegroundColor Yellow
}













