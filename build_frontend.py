#!/usr/bin/env python3
"""
Скрипт для сборки React фронтенда в статические файлы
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

def build_frontend():
    """Сборка React фронтенда"""
    print("=== Сборка React фронтенда ===")
    
    # Проверяем наличие Node.js
    if not run_command("node --version"):
        print("Ошибка: Node.js не установлен!")
        return False
    
    # Проверяем наличие npm
    if not run_command("npm --version"):
        print("Ошибка: npm не установлен!")
        return False
    
    # Устанавливаем зависимости
    print("Устанавливаю зависимости...")
    if not run_command("npm install"):
        print("Ошибка при установке зависимостей!")
        return False
    
    # Собираем проект
    print("Собираю React приложение...")
    if not run_command("npm run build"):
        print("Ошибка при сборке!")
        return False
    
    # Копируем собранные файлы в папку для PyInstaller
    build_dir = "build"
    static_dir = "static"
    
    if os.path.exists(static_dir):
        shutil.rmtree(static_dir)
    
    if os.path.exists(build_dir):
        shutil.copytree(build_dir, static_dir)
        print(f"Скопировал собранные файлы в {static_dir}")
    else:
        print("Ошибка: папка build не найдена!")
        return False
    
    return True

if __name__ == "__main__":
    if build_frontend():
        print("✅ Сборка фронтенда завершена успешно!")
    else:
        print("❌ Ошибка при сборке фронтенда!")
        sys.exit(1)



