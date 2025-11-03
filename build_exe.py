#!/usr/bin/env python3
"""
Скрипт для создания exe-файла приложения
"""
import os
import subprocess
import sys
import shutil

def run_command(command, cwd=None):
    """Выполнить команду в shell"""
    print(f"Выполняю: {command}")
    result = subprocess.run(command, shell=True, cwd=cwd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"Ошибка: {result.stderr}")
        return False
    print(f"Успешно: {result.stdout}")
    return True

def install_pyinstaller():
    """Установка PyInstaller"""
    print("=== Установка PyInstaller ===")
    return run_command("pip install pyinstaller")

def build_exe():
    """Создание exe-файла"""
    print("=== Создание exe-файла ===")
    
    # Команда PyInstaller
    cmd = [
        "pyinstaller",
        "--onefile",  # Один exe файл
        "--windowed",  # Без консоли (для GUI)
        "--name=Калькулятор_Электроснабжения",
        "--add-data=static;static",  # Включаем статические файлы
        "--hidden-import=uvicorn.lifespan.on",
        "--hidden-import=uvicorn.lifespan.off", 
        "--hidden-import=uvicorn.protocols.websockets.auto",
        "--hidden-import=uvicorn.protocols.http.auto",
        "--hidden-import=uvicorn.protocols.websockets.websockets_impl",
        "--hidden-import=uvicorn.protocols.http.h11_impl",
        "--hidden-import=uvicorn.protocols.http.httptools_impl",
        "--hidden-import=uvicorn.loops.auto",
        "--hidden-import=uvicorn.loops.asyncio",
        "--hidden-import=uvicorn.loops.uvloop",
        "--hidden-import=uvicorn.logging",
        "--hidden-import=uvicorn.access",
        "--hidden-import=uvicorn.middleware.proxy_headers",
        "--hidden-import=uvicorn.middleware.debug",
        "--hidden-import=uvicorn.middleware.message_logger",
        "main_exe.py"
    ]
    
    return run_command(" ".join(cmd))

def main():
    """Основная функция"""
    print("🔧 Создание exe-файла для калькулятора электроснабжения")
    
    # 1. Сборка фронтенда
    print("\n1️⃣ Сборка React фронтенда...")
    if not run_command("python build_frontend.py"):
        print("❌ Ошибка при сборке фронтенда!")
        return False
    
    # 2. Установка PyInstaller
    print("\n2️⃣ Установка PyInstaller...")
    if not install_pyinstaller():
        print("❌ Ошибка при установке PyInstaller!")
        return False
    
    # 3. Создание exe
    print("\n3️⃣ Создание exe-файла...")
    if not build_exe():
        print("❌ Ошибка при создании exe!")
        return False
    
    print("\n✅ Exe-файл создан успешно!")
    print("📁 Файл находится в папке: dist/Калькулятор_Электроснабжения.exe")
    return True

if __name__ == "__main__":
    if main():
        print("\n🎉 Готово! Теперь можно запускать exe-файл.")
    else:
        print("\n💥 Произошла ошибка при создании exe-файла.")
        sys.exit(1)



