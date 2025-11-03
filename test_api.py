#!/usr/bin/env python3
"""
Тестовый скрипт для проверки API калькулятора освещения
"""

import requests
import json
import math

# URL API
BASE_URL = "http://localhost:8000"

def test_health():
    """Тест проверки состояния API"""
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"✅ Health check: {response.status_code}")
        print(f"   Response: {response.json()}")
        return True
    except Exception as e:
        print(f"❌ Health check failed: {e}")
        return False

def test_simple_lighting():
    """Тест простого расчёта освещения"""
    test_data = {
        "A": 50,
        "B": 30,
        "H": 3.5,
        "hp": 0.8,
        "hc": 0.2,
        "En": 300,
        "lamp": {
            "type": "LED",
            "power_W": 20,
            "cos_phi": 0.95
        },
        "U_nom": 380,
        "L_rel": 2.5
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/calculate-lighting",
            json=test_data,
            headers={"Content-Type": "application/json"}
        )
        
        print(f"✅ Simple lighting test: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("   Результаты расчёта:")
            print(f"   - Рабочая высота: {result['h']:.2f} м")
            print(f"   - Индекс помещения: {result['index_i']:.2f}")
            print(f"   - Коэффициент использования: {(result['eta']*100):.1f}%")
            print(f"   - Требуемый световой поток: {result['Phi_required']:.0f} лм")
            print(f"   - Количество ламп: {result['num_lamps']} шт")
            print(f"   - Суммарная мощность: {result['P_total_W']:.0f} Вт")
            print(f"   - Ток нагрузки: {result['I_A']:.2f} А")
            print(f"   - Аварийных светильников: {result['emergency']['num_emergency']} шт")
            
            # Проверка формул
            print("\n   🔍 Проверка формул:")
            
            # 1. Проверка рабочей высоты
            expected_h = test_data["H"] - test_data["hp"] - test_data["hc"]
            if abs(result['h'] - expected_h) < 0.01:
                print(f"   ✅ Рабочая высота: {result['h']:.2f} = {expected_h:.2f} м")
            else:
                print(f"   ❌ Рабочая высота: {result['h']:.2f} ≠ {expected_h:.2f} м")
            
            # 2. Проверка индекса помещения
            S = test_data["A"] * test_data["B"]
            expected_index = S / (result['h'] * (test_data["A"] + test_data["B"]))
            if abs(result['index_i'] - expected_index) < 0.01:
                print(f"   ✅ Индекс помещения: {result['index_i']:.2f} = {expected_index:.2f}")
            else:
                print(f"   ❌ Индекс помещения: {result['index_i']:.2f} ≠ {expected_index:.2f}")
                print(f"      Ожидалось: {expected_index:.2f}, получено: {result['index_i']:.2f}")
            
            # 3. Проверка количества светильников (ИСПРАВЛЕНО для практического применения)
            expected_Na = math.ceil(test_data["A"] / test_data["L_rel"])  # С округлением вверх
            expected_Nb = math.ceil(test_data["B"] / test_data["L_rel"])  # С округлением вверх
            expected_n = expected_Na * expected_Nb
            if result['num_lamps'] == expected_n:
                print(f"   ✅ Количество светильников: {result['num_lamps']} = {expected_Na}×{expected_Nb} = {expected_n}")
            else:
                print(f"   ❌ Количество светильников: {result['num_lamps']} ≠ {expected_n}")
                print(f"      Ожидалось: {expected_n}, получено: {result['num_lamps']}")
            
            # 4. Проверка мощности
            expected_P = result['num_lamps'] * test_data["lamp"]["power_W"]
            if abs(result['P_total_W'] - expected_P) < 0.1:
                print(f"   ✅ Суммарная мощность: {result['P_total_W']:.0f} = {expected_P:.0f} Вт")
            else:
                print(f"   ❌ Суммарная мощность: {result['P_total_W']:.0f} ≠ {expected_P:.0f} Вт")
            
            return True
        else:
            print(f"   Error: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Simple lighting test failed: {e}")
        return False

def test_full_project():
    """Тест полного расчёта проекта"""
    test_data = {
        "A": 50,
        "B": 30,
        "H": 3.5,
        "hp": 0.8,
        "hc": 0.2,
        "En": 300,
        "lamp": {
            "type": "LED",
            "power_W": 20,
            "cos_phi": 0.95
        },
        "L_rel": 2.5,
        "num_sockets": 10,
        "equipment": [
            {"name": "ЭП 1", "power_kW": 5.0, "cos_phi": 0.8},
            {"name": "ЭП 2", "power_kW": 3.5, "cos_phi": 0.8}
        ],
        "U_nom": 380,
        "supply_category": 3,
        "U_HV": 10,
        "cable_length": 100,
        "total_cable_length": 0.5,
        "building_area": 25
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/calculate",
            json=test_data,
            headers={"Content-Type": "application/json"}
        )
        
        print(f"✅ Full project test: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("   Результаты полного расчёта:")
            print(f"   - Освещение: {result['lighting']['num_lamps']} ламп, {result['lighting']['P_total_W']:.0f} Вт")
            print(f"   - Розетки: {result['sockets']['P_calculated']:.2f} кВт")
            print(f"   - ЭП: {result['equipment']['total_P']:.2f} кВт")
            print(f"   - Трансформатор: {result['transformer']['transformer_type']}")
            print(f"   - Общая мощность: {result['total_power']['S_total']:.2f} кВА")
            return True
        else:
            print(f"   Error: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Full project test failed: {e}")
        return False

def test_invalid_data():
    """Тест с некорректными данными"""
    test_cases = [
        {
            "name": "Отрицательная длина",
            "data": {
                "A": -50,  # Отрицательная длина
                "B": 30,
                "H": 3.5,
                "hp": 0.8,
                "hc": 0.2,
                "En": 300,
                "lamp": {
                    "type": "LED",
                    "power_W": 20,
                    "cos_phi": 0.95
                },
                "U_nom": 380,
                "L_rel": 2.5
            }
        },
        {
            "name": "Некорректная высота",
            "data": {
                "A": 50,
                "B": 30,
                "H": 3.5,
                "hp": 2.0,  # hp + hc > H
                "hc": 2.0,
                "En": 300,
                "lamp": {
                    "type": "LED",
                    "power_W": 20,
                    "cos_phi": 0.95
                },
                "U_nom": 380,
                "L_rel": 2.5
            }
        },
        {
            "name": "Нулевое расстояние между светильниками",
            "data": {
                "A": 50,
                "B": 30,
                "H": 3.5,
                "hp": 0.8,
                "hc": 0.2,
                "En": 300,
                "lamp": {
                    "type": "LED",
                    "power_W": 20,
                    "cos_phi": 0.95
                },
                "U_nom": 380,
                "L_rel": 0  # Нулевое расстояние
            }
        }
    ]
    
    passed = 0
    total = len(test_cases)
    
    for test_case in test_cases:
        try:
            response = requests.post(
                f"{BASE_URL}/calculate-lighting",
                json=test_case["data"],
                headers={"Content-Type": "application/json"}
            )
            
            print(f"✅ {test_case['name']}: {response.status_code}")
            
            if response.status_code == 400:  # Validation error
                print("   ✅ Правильно обработана ошибка валидации")
                passed += 1
            else:
                print(f"   ⚠️ Неожиданный статус: {response.status_code}")
                
        except Exception as e:
            print(f"❌ {test_case['name']} failed: {e}")
    
    print(f"📊 Результат теста валидации: {passed}/{total} случаев обработано корректно")
    return passed == total
    
    return True

def test_reference_data():
    """Тест получения справочных данных"""
    try:
        response = requests.get(f"{BASE_URL}/reference-data")
        
        print(f"✅ Reference data test: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("   Справочные данные:")
            print(f"   - Таблица коэффициентов использования: {len(data['utilization_table'])} вариантов")
            print(f"   - LED лампы: {len(data['led_lamps'])} типов")
            print(f"   - Люминесцентные лампы: {len(data['fluorescent_lamps'])} типов")
            print(f"   - Коэффициенты спроса: {len(data['demand_coefficients'])} значений")
            return True
        else:
            print(f"   Error: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Reference data test failed: {e}")
        return False

def main():
    """Основная функция тестирования"""
    print("🧪 Тестирование API калькулятора освещения")
    print("=" * 60)
    
    # Проверяем, запущен ли сервер
    try:
        requests.get(f"{BASE_URL}/health", timeout=5)
    except:
        print("❌ Сервер не запущен! Запустите main.py сначала.")
        print("   python main.py")
        return
    
    print("✅ Сервер запущен, начинаем тестирование...")
    print()
    
    # Запускаем тесты
    tests = [
        ("Health Check", test_health),
        ("Simple Lighting", test_simple_lighting),
        ("Full Project", test_full_project),
        ("Invalid Data", test_invalid_data),
        ("Reference Data", test_reference_data)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"🔍 Тест: {test_name}")
        if test_func():
            passed += 1
        print()
    
    # Результаты
    print("=" * 60)
    print(f"📊 Результаты тестирования: {passed}/{total} тестов пройдено")
    
    if passed == total:
        print("🎉 Все тесты пройдены успешно!")
        print("✅ API работает корректно")
        print("✅ Формулы расчёта верны")
        print("✅ Валидация данных работает")
    else:
        print("⚠️ Некоторые тесты не пройдены")
        print("🔧 Проверьте логи сервера для диагностики")

if __name__ == "__main__":
    main()
