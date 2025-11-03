"""
Версия main.py для создания exe-файла
Включает обслуживание статических файлов React приложения
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from typing import Literal, List, Optional
import math
import os
import sys
import webbrowser
import threading
import time
from fastapi.responses import JSONResponse

# Определяем путь к статическим файлам
if getattr(sys, 'frozen', False):
    # Если приложение запущено как exe
    BASE_DIR = os.path.dirname(sys.executable)
else:
    # Если приложение запущено как скрипт
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

STATIC_DIR = os.path.join(BASE_DIR, "static")

app = FastAPI(title="Калькулятор электроснабжения производственного цеха", version="2.0.0")

# Настройка CORS для взаимодействия с React фронтендом
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # В продакшене указать конкретные домены
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Таблица коэффициентов использования светового потока (из методических указаний, таблица 1)
UTILIZATION_TABLE = {
    # ρп=50%, ρс=50%, ρр=10%
    (50, 50, 10): {
        0.5: 11, 0.6: 14, 0.7: 16, 0.8: 18, 0.9: 20, 1.0: 22, 1.1: 24,
        1.25: 26, 1.5: 29, 1.75: 31, 2.0: 33, 2.25: 35, 2.5: 36,
        3.0: 39, 3.5: 40, 4.0: 42, 5.0: 44
    },
    # ρп=50%, ρс=30%, ρр=10%
    (50, 30, 10): {
        0.5: 9, 0.6: 11, 0.7: 13, 0.8: 16, 0.9: 18, 1.0: 20, 1.1: 21,
        1.25: 24, 1.5: 26, 1.75: 29, 2.0: 31, 2.25: 33, 2.5: 34,
        3.0: 36, 3.5: 39, 4.0: 40, 5.0: 42
    }
}

# Таблица светового потока светодиодных ламп (из методических указаний, таблица 2)
LED_LAMPS = {
    2: 250, 3: 250, 4: 400, 5: 400, 8: 700, 10: 900, 12: 1200,
    15: 1200, 18: 1800, 20: 2500, 30: 2500
}

# Таблица светового потока люминесцентных ламп (из методических указаний, таблица 3)
FLUORESCENT_LAMPS = {
    15: 630, 20: 980, 30: 1740, 40: 2480, 80: 4320
}

# Pydantic модели для валидации данных
class LampData(BaseModel):
    type: Literal["LED", "Люминесцентная"]
    power_W: float = Field(gt=0, description="Мощность лампы в ваттах")
    cos_phi: float = Field(gt=0, le=1, description="Коэффициент мощности")

class EquipmentData(BaseModel):
    name: str
    power_kW: float = Field(gt=0, description="Номинальная мощность в кВт")
    cos_phi: float = Field(gt=0, le=1, description="Коэффициент мощности")

# Простая модель для совместимости с фронтендом
class SimpleLightingRequest(BaseModel):
    A: float = Field(gt=0, description="Длина помещения в метрах")
    B: float = Field(gt=0, description="Ширина помещения в метрах")
    H: float = Field(gt=0, description="Высота помещения в метрах")
    hp: float = Field(ge=0, description="Высота подвеса светильников в метрах")
    hc: float = Field(ge=0, description="Высота рабочей поверхности в метрах")
    En: float = Field(gt=0, description="Нормативная освещённость в люксах")
    lamp: LampData
    U_nom: float = Field(gt=0, description="Номинальное напряжение в вольтах")
    L_rel: float = Field(gt=0, description="Относительная длина между светильниками")

class ProjectRequest(BaseModel):
    # Параметры помещения
    A: float = Field(gt=0, description="Длина помещения в метрах")
    B: float = Field(gt=0, description="Ширина помещения в метрах")
    H: float = Field(gt=0, description="Высота помещения в метрах")
    hp: float = Field(ge=0, description="Высота подвеса светильников в метрах")
    hc: float = Field(ge=0, description="Высота рабочей поверхности в метрах")
    En: float = Field(gt=0, description="Нормативная освещённость в люксах")
    
    # Параметры освещения
    lamp: LampData
    L_rel: float = Field(gt=0, description="Относительная длина между светильниками")
    
    # Розеточная сеть
    num_sockets: int = Field(ge=0, description="Количество розеток")
    
    # Электроприёмники
    equipment: List[EquipmentData]
    
    # Электрические параметры
    U_nom: float = Field(gt=0, description="Номинальное напряжение в вольтах")
    
    # Параметры электроснабжения
    supply_category: int = Field(ge=1, le=3, description="Категория электроснабжения")
    U_HV: float = Field(gt=0, description="Напряжение высокой стороны, кВ")
    cable_length: float = Field(gt=0, description="Длина кабельной линии, м")
    total_cable_length: float = Field(gt=0, description="Суммарная длина кабельных линий, км")
    building_area: float = Field(gt=0, description="Площадь здания ТП, м²")

class LightingCalculation(BaseModel):
    h: float
    index_i: float
    eta: float
    Phi_required: float
    num_lamps: int  # Количество светильников (целое число)
    P_total_W: float
    Q_kvar: float
    S_kVA: float
    I_A: float
    emergency: dict

class SocketCalculation(BaseModel):
    P_installed: float
    P_calculated: float
    Q_calculated: float
    S_calculated: float
    I_calculated: float

class EquipmentCalculation(BaseModel):
    total_P: float
    total_Q: float
    total_S: float
    total_I: float
    equipment_details: List[dict]

class TransformerSelection(BaseModel):
    required_power: float
    selected_power: float
    transformer_type: str
    num_transformers: int
    load_factor: float

class ProjectResponse(BaseModel):
    lighting: LightingCalculation
    sockets: SocketCalculation
    equipment: EquipmentCalculation
    transformer: TransformerSelection
    total_power: dict

def get_utilization_coefficient(index_i: float, rho_ceiling: int = 50, rho_walls: int = 30, rho_floor: int = 10) -> float:
    """Получение коэффициента использования светового потока из таблицы"""
    key = (rho_ceiling, rho_walls, rho_floor)
    if key not in UTILIZATION_TABLE:
        key = (50, 30, 10)  # По умолчанию
    
    table = UTILIZATION_TABLE[key]
    
    # Находим ближайшее значение индекса
    closest_index = min(table.keys(), key=lambda x: abs(x - index_i))
    return table[closest_index] / 100  # Переводим из процентов в доли

def get_lamp_lumen(power_W: float, lamp_type: str) -> float:
    """Получение светового потока лампы по мощности"""
    if lamp_type == "LED":
        # Находим ближайшую мощность в таблице LED ламп
        closest_power = min(LED_LAMPS.keys(), key=lambda x: abs(x - power_W))
        return LED_LAMPS[closest_power]
    else:  # Люминесцентная
        closest_power = min(FLUORESCENT_LAMPS.keys(), key=lambda x: abs(x - power_W))
        return FLUORESCENT_LAMPS[closest_power]

def calculate_lighting_common(request) -> LightingCalculation:
    """Общая функция расчёта освещения"""
    
    # 1. Расчёт рабочей высоты (формула 3)
    h = request.H - request.hc - request.hp
    
    if h <= 0:
        raise HTTPException(status_code=400, detail="Некорректная высота: h <= 0")
    
    # 2. Расчёт индекса помещения (формула 2) - ИСПРАВЛЕНО
    S = request.A * request.B  # Площадь помещения
    index_i = S / (h * (request.A + request.B))
    
    # 3. Коэффициент использования светового потока из таблицы
    eta = get_utilization_coefficient(index_i)
    
    # 4. Расчёт требуемого светового потока (формула 1)
    Kz = 1.4  # Коэффициент запаса
    
    # Коэффициент минимальной освещённости
    if request.lamp.type == "LED":
        Z = 1.3
    else:  # Люминесцентная
        Z = 1.9
    
    Phi_required = request.En * Kz * S * Z / eta
    
    # 5. Расчёт количества светильников (ИСПРАВЛЕНО для практического применения)
    Na = math.ceil(request.A / request.L_rel)  # Количество светильников в ряду (округление вверх)
    Nb = math.ceil(request.B / request.L_rel)  # Количество рядов (округление вверх)
    n = Na * Nb  # Общее количество светильников
    
    # 6. Световой поток одной лампы (формула 5)
    lamp_lumen = get_lamp_lumen(request.lamp.power_W, request.lamp.type)
    Phi_lamp = Phi_required / n
    
    # 7. Суммарная мощность освещения (формула 6)
    P_total_W = n * request.lamp.power_W
    
    # 8. Реактивная мощность (формула 7)
    cos_phi = request.lamp.cos_phi
    tg_phi = math.sqrt(1 - cos_phi**2) / cos_phi
    Q_kvar = P_total_W * tg_phi / 1000
    
    # 9. Полная мощность (формула 8)
    S_kVA = math.sqrt((P_total_W/1000)**2 + Q_kvar**2)
    
    # 10. Сила тока (формула 9)
    I_A = S_kVA * 1000 / (math.sqrt(3) * request.U_nom)
    
    # 11. Аварийное освещение
    En_a = request.En * 0.05
    num_emergency = max(1, math.ceil(n * 0.05))
    
    return LightingCalculation(
        h=h,
        index_i=index_i,
        eta=eta,
        Phi_required=Phi_required,
        num_lamps=n,
        P_total_W=P_total_W,
        Q_kvar=Q_kvar,
        S_kVA=S_kVA,
        I_A=I_A,
        emergency={
            "En_a": En_a,
            "num_emergency": num_emergency
        }
    )

def calculate_lighting_simple(request: SimpleLightingRequest) -> LightingCalculation:
    """Простой расчёт освещения для совместимости"""
    return calculate_lighting_common(request)

def calculate_lighting(request: ProjectRequest) -> LightingCalculation:
    """Расчёт освещения согласно методическим указаниям"""
    return calculate_lighting_common(request)

def calculate_sockets(request: ProjectRequest) -> SocketCalculation:
    """Расчёт мощности розеточной сети (формула 10)"""
    
    # Коэффициент спроса в зависимости от количества розеток (из методических указаний, таблица 11)
    demand_coefficients = {
        1: 1.0, 2: 1.0, 3: 1.0, 4: 1.0, 5: 1.0,
        6: 0.8, 7: 0.8, 8: 0.8, 9: 0.8, 10: 0.8,
        11: 0.65, 12: 0.65, 13: 0.65, 14: 0.65, 15: 0.65,
        16: 0.6, 17: 0.6, 18: 0.6, 19: 0.6, 20: 0.6,
        21: 0.55, 22: 0.55, 23: 0.55, 24: 0.55, 25: 0.55,
        26: 0.5, 27: 0.5, 28: 0.5, 29: 0.5, 30: 0.5,
        31: 0.48, 32: 0.48, 33: 0.48, 34: 0.48, 35: 0.48,
        36: 0.45
    }
    
    P_installed = 1.2  # кВт на розетку
    Ks = demand_coefficients.get(request.num_sockets, 0.45)
    
    P_calculated = P_installed * request.num_sockets * Ks
    
    # cos φ = 0.9 для розеточной сети
    cos_phi = 0.9
    tg_phi = math.sqrt(1 - cos_phi**2) / cos_phi
    Q_calculated = P_calculated * tg_phi
    S_calculated = math.sqrt(P_calculated**2 + Q_calculated**2)
    I_calculated = S_calculated * 1000 / (math.sqrt(3) * request.U_nom)
    
    return SocketCalculation(
        P_installed=P_installed * request.num_sockets,
        P_calculated=P_calculated,
        Q_calculated=Q_calculated,
        S_calculated=S_calculated,
        I_calculated=I_calculated
    )

def calculate_equipment(request: ProjectRequest) -> EquipmentCalculation:
    """Расчёт мощности электроприёмников цеха"""
    
    Ks = 0.8  # Коэффициент спроса
    Krm = 0.95  # Коэффициент разновременности максимумов
    
    equipment_details = []
    total_P = 0
    total_Q = 0
    
    for eq in request.equipment:
        P_calculated = Ks * eq.power_kW
        cos_phi = eq.cos_phi
        tg_phi = math.sqrt(1 - cos_phi**2) / cos_phi
        Q_calculated = P_calculated * tg_phi
        
        equipment_details.append({
            "name": eq.name,
            "P_nominal": eq.power_kW,
            "P_calculated": P_calculated,
            "Q_calculated": Q_calculated,
            "cos_phi": cos_phi
        })
        
        total_P += P_calculated
        total_Q += Q_calculated
    
    # Полная мощность с учётом коэффициента разновременности (формула 16)
    total_S = Krm * math.sqrt(total_P**2 + total_Q**2)
    total_I = total_S * 1000 / (math.sqrt(3) * request.U_nom)
    
    return EquipmentCalculation(
        total_P=total_P,
        total_Q=total_Q,
        total_S=total_S,
        total_I=total_I,
        equipment_details=equipment_details
    )

def select_transformer(request: ProjectRequest, total_S: float) -> TransformerSelection:
    """Выбор трансформатора (формула 18)"""
    
    # Определение количества трансформаторов по категории электроснабжения
    if request.supply_category == 1:
        num_transformers = 2
        load_factor = 0.7
    elif request.supply_category == 2:
        num_transformers = 2
        load_factor = 0.75
    else:  # категория 3
        num_transformers = 1
        load_factor = 0.85
    
    required_power = total_S / (num_transformers * load_factor)
    
    # Стандартные мощности трансформаторов
    standard_powers = [25, 40, 63, 100, 160, 250, 400, 630, 1000, 1600, 2500]
    selected_power = min([p for p in standard_powers if p >= required_power])
    
    # Определение типа трансформатора
    if request.U_HV == 6:
        transformer_type = f"ТМ-{selected_power}/6"
    else:
        transformer_type = f"ТМ-{selected_power}/10"
    
    return TransformerSelection(
        required_power=required_power,
        selected_power=selected_power,
        transformer_type=transformer_type,
        num_transformers=num_transformers,
        load_factor=load_factor
    )

def calculate_complete_project(request: ProjectRequest) -> ProjectResponse:
    """Полный расчёт проекта электроснабжения"""
    
    # 1. Расчёт освещения
    lighting = calculate_lighting(request)
    
    # 2. Расчёт розеточной сети
    sockets = calculate_sockets(request)
    
    # 3. Расчёт электроприёмников
    equipment = calculate_equipment(request)
    
    # 4. Суммарная мощность
    total_S = lighting.S_kVA + sockets.S_calculated + equipment.total_S
    total_P = lighting.P_total_W/1000 + sockets.P_calculated + equipment.total_P
    total_Q = lighting.Q_kvar + sockets.Q_calculated + equipment.total_Q
    total_I = lighting.I_A + sockets.I_calculated + equipment.total_I
    
    # 5. Выбор трансформатора
    transformer = select_transformer(request, total_S)
    
    return ProjectResponse(
        lighting=lighting,
        sockets=sockets,
        equipment=equipment,
        transformer=transformer,
        total_power={
            "P_total": total_P,
            "Q_total": total_Q,
            "S_total": total_S,
            "I_total": total_I
        }
    )

# Подключаем статические файлы, если папка существует
if os.path.exists(STATIC_DIR):
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
    print(f"Подключены статические файлы из: {STATIC_DIR}")
else:
    print(f"Предупреждение: Папка статических файлов не найдена: {STATIC_DIR}")

@app.get("/")
async def serve_frontend():
    """Обслуживание главной страницы React приложения"""
    if os.path.exists(STATIC_DIR):
        index_file = os.path.join(STATIC_DIR, "index.html")
        if os.path.exists(index_file):
            return FileResponse(index_file)
    
    return {"message": "Калькулятор электроснабжения производственного цеха API", "version": "2.0.0"}

@app.post("/calculate", response_model=ProjectResponse)
async def calculate_project_endpoint(request: ProjectRequest):
    """Эндпоинт для полного расчёта проекта электроснабжения"""
    try:
        # Дополнительная валидация на сервере
        if request.hp + request.hc >= request.H:
            raise HTTPException(
                status_code=400, 
                detail="Сумма высот подвеса и рабочей поверхности не может быть больше или равна высоте помещения"
            )
        
        if request.L_rel <= 0:
            raise HTTPException(
                status_code=400, 
                detail="Расстояние между светильниками должно быть положительным числом"
            )
        
        result = calculate_complete_project(request)
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка расчёта: {str(e)}")

@app.post("/calculate-lighting", response_model=LightingCalculation)
async def calculate_lighting_only_endpoint(request: SimpleLightingRequest):
    """Эндпоинт для расчёта только освещения (совместимость)"""
    try:
        # Дополнительная валидация на сервере
        if request.hp + request.hc >= request.H:
            raise HTTPException(
                status_code=400, 
                detail="Сумма высот подвеса и рабочей поверхности не может быть больше или равна высоте помещения"
            )
        
        if request.L_rel <= 0:
            raise HTTPException(
                status_code=400, 
                detail="Расстояние между светильниками должно быть положительным числом"
            )
        
        result = calculate_lighting_simple(request)
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка расчёта освещения: {str(e)}")

@app.get("/health")
async def health_check():
    """Проверка состояния API"""
    return {"status": "healthy"}

@app.get("/reference-data")
async def get_reference_data():
    """Получение справочных данных"""
    return {
        "utilization_table": UTILIZATION_TABLE,
        "led_lamps": LED_LAMPS,
        "fluorescent_lamps": FLUORESCENT_LAMPS,
        "demand_coefficients": {
            1: 1.0, 2: 1.0, 3: 1.0, 4: 1.0, 5: 1.0,
            6: 0.8, 7: 0.8, 8: 0.8, 9: 0.8, 10: 0.8,
            11: 0.65, 12: 0.65, 13: 0.65, 14: 0.65, 15: 0.65,
            16: 0.6, 17: 0.6, 18: 0.6, 19: 0.6, 20: 0.6,
            21: 0.55, 22: 0.55, 23: 0.55, 24: 0.55, 25: 0.55,
            26: 0.5, 27: 0.5, 28: 0.5, 29: 0.5, 30: 0.5,
            31: 0.48, 32: 0.48, 33: 0.48, 34: 0.48, 35: 0.48,
            36: 0.45
        }
    }

def open_browser():
    """Открыть браузер через 2 секунды после запуска сервера"""
    time.sleep(2)
    webbrowser.open("http://localhost:8000")

if __name__ == "__main__":
    import uvicorn
    
    # Запускаем браузер в отдельном потоке
    browser_thread = threading.Thread(target=open_browser)
    browser_thread.daemon = True
    browser_thread.start()
    
    print("🚀 Запуск калькулятора электроснабжения...")
    print("📱 Приложение будет открыто в браузере автоматически")
    print("🔗 Адрес: http://localhost:8000")
    print("⏹️  Для остановки нажмите Ctrl+C")
    
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="info")



