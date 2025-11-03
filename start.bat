@echo off
echo Запуск калькулятора освещения...
echo.

echo 1. Запуск FastAPI backend...
start "Backend" cmd /k "python main.py"

echo 2. Ожидание запуска backend...
timeout /t 3 /nobreak >nul

echo 3. Запуск React frontend...
start "Frontend" cmd /k "npm start"

echo.
echo Приложение запущено!
echo Backend: http://localhost:8000
echo Frontend: http://localhost:3000
echo.
echo Нажмите любую клавишу для закрытия...
pause >nul













