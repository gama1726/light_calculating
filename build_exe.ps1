# PowerShell скрипт для создания exe-файла
Write-Host "========================================" -ForegroundColor Green
Write-Host "Создание exe-файла калькулятора" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green

Write-Host ""
Write-Host "1. Сборка React фронтенда..." -ForegroundColor Yellow
python build_frontend.py
if ($LASTEXITCODE -ne 0) {
    Write-Host "Ошибка при сборке фронтенда!" -ForegroundColor Red
    Read-Host "Нажмите Enter для выхода"
    exit 1
}

Write-Host ""
Write-Host "2. Установка PyInstaller..." -ForegroundColor Yellow
pip install pyinstaller
if ($LASTEXITCODE -ne 0) {
    Write-Host "Ошибка при установке PyInstaller!" -ForegroundColor Red
    Read-Host "Нажмите Enter для выхода"
    exit 1
}

Write-Host ""
Write-Host "3. Создание exe-файла..." -ForegroundColor Yellow
pyinstaller --onefile --windowed --name="Калькулятор_Электроснабжения" --add-data="static;static" --hidden-import=uvicorn.lifespan.on --hidden-import=uvicorn.lifespan.off --hidden-import=uvicorn.protocols.websockets.auto --hidden-import=uvicorn.protocols.http.auto --hidden-import=uvicorn.protocols.websockets.websockets_impl --hidden-import=uvicorn.protocols.http.h11_impl --hidden-import=uvicorn.protocols.http.httptools_impl --hidden-import=uvicorn.loops.auto --hidden-import=uvicorn.loops.asyncio --hidden-import=uvicorn.loops.uvloop --hidden-import=uvicorn.logging --hidden-import=uvicorn.access --hidden-import=uvicorn.middleware.proxy_headers --hidden-import=uvicorn.middleware.debug --hidden-import=uvicorn.middleware.message_logger main_exe.py

if ($LASTEXITCODE -ne 0) {
    Write-Host "Ошибка при создании exe!" -ForegroundColor Red
    Read-Host "Нажмите Enter для выхода"
    exit 1
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "✅ Exe-файл создан успешно!" -ForegroundColor Green
Write-Host "📁 Файл: dist\Калькулятор_Электроснабжения.exe" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Read-Host "Нажмите Enter для выхода"



