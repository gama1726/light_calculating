@echo off
echo ========================================
echo Создание exe-файла калькулятора
echo ========================================

echo.
echo 1. Сборка React фронтенда...
python build_frontend.py
if errorlevel 1 (
    echo Ошибка при сборке фронтенда!
    pause
    exit /b 1
)

echo.
echo 2. Установка PyInstaller...
pip install pyinstaller
if errorlevel 1 (
    echo Ошибка при установке PyInstaller!
    pause
    exit /b 1
)

echo.
echo 3. Создание exe-файла...
pyinstaller --onefile --windowed --name="Калькулятор_Электроснабжения" --add-data="static;static" --hidden-import=uvicorn.lifespan.on --hidden-import=uvicorn.lifespan.off --hidden-import=uvicorn.protocols.websockets.auto --hidden-import=uvicorn.protocols.http.auto --hidden-import=uvicorn.protocols.websockets.websockets_impl --hidden-import=uvicorn.protocols.http.h11_impl --hidden-import=uvicorn.protocols.http.httptools_impl --hidden-import=uvicorn.loops.auto --hidden-import=uvicorn.loops.asyncio --hidden-import=uvicorn.loops.uvloop --hidden-import=uvicorn.logging --hidden-import=uvicorn.access --hidden-import=uvicorn.middleware.proxy_headers --hidden-import=uvicorn.middleware.debug --hidden-import=uvicorn.middleware.message_logger main_exe.py

if errorlevel 1 (
    echo Ошибка при создании exe!
    pause
    exit /b 1
)

echo.
echo ========================================
echo ✅ Exe-файл создан успешно!
echo 📁 Файл: dist\Калькулятор_Электроснабжения.exe
echo ========================================
pause



