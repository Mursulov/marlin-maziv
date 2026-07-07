# 📚 Документация по Интерфейсам Марлина

## 📖 Содержание

1. [Архитектура](#архитектура)
2. [Использование экрана](#использование-экрана)
3. [API веб-интерфейса](#api-веб-интерфейса)
4. [Примеры кода](#примеры-кода)
5. [Тестирование](#тестирование)

---

## Архитектура

```
┌─────────────────────────────────────────────────────┐
│         Marlin Printer Control System                │
├─────────────────────────────────────────────────────┤
│                                                     │
│  ┌──────────────────┐        ┌──────────────────┐  │
│  │  Веб-интерфейс   │        │ Локальный экран  │  │
│  │   (Flask API)    │◄──────►│  (LCD + Buttons) │  │
│  └──────────────────┘        └──────────────────┘  │
│         ▲                              ▲            │
│         │                              │            │
│         └──────────┬───────────────────┘            │
│                    │                                │
│           PrinterSerial (Serial Port)               │
│                    │                                │
│                    ▼                                │
│        ┌─────────────────────────┐                 │
│        │   Marlin Firmware       │                 │
│        │   (ATmega1284P Melzi)   │                 │
│        └─────────────────────────┘                 │
│                                                     │
└─────────────────────────────────────────────────────┘
```

---

## Использование Экрана

### 1️⃣ Запуск экрана (только тестирование)

```python
from screen_interface import PrinterScreenController

# Создать контроллер
screen = PrinterScreenController()

# Запустить экран
screen.start()

# Обновить статус
screen.update_status({
    'extruder_temp': 25.0,
    'bed_temp': 25.0,
})

# Остановить
screen.stop()
```

### 2️⃣ Управление температурой

```python
# Нагрев PLA
screen.preheat_pla()  # 200°C сопло, 60°C стол

# Нагрев ABS
screen.preheat_abs()  # 235°C сопло, 100°C стол

# Нагрев PETG
screen.preheat_petg() # 225°C сопло, 80°C стол

# Пользовательская температура
screen.set_target_temp(extruder=210, bed=70)
```

### 3️⃣ Движение осей

```python
# Подвести оси в начало
screen.home_all()

# Движение осей
screen.move_axis('X', 10)   # +10mm по X
screen.move_axis('X', -5)   # -5mm по X
screen.move_axis('Z', 0.2)  # +0.2mm по Z
```

### 4️⃣ Печать

```python
# Начать печать
screen.start_print('benchy.gcode')

# Пауза
screen.pause_print()

# Возобновить
screen.resume_print()

# Остановить
screen.stop_print()
```

### 5️⃣ Обработка нажатий кнопок

```python
from screen_interface import ButtonState

# Добавить обработчик для кнопки UP
def on_up_pressed():
    print("UP нажата!")

screen.button_handler.on_button('UP', ButtonState.PRESSED, on_up_pressed)

# Симулировать нажатие
screen.button_handler.press_button('UP')
time.sleep(0.1)
screen.button_handler.release_button('UP')
```

### 6️⃣ Читать текущий статус

```python
status = screen.status

print(f"Сопло: {status.extruder_temp}°C → {status.extruder_target}°C")
print(f"Стол: {status.bed_temp}°C → {status.bed_target}°C")
print(f"Позиция: X={status.position_x} Y={status.position_y} Z={status.position_z}")
print(f"Печать: {status.print_file} ({status.print_progress}%)")
print(f"Статус: {status.state.name}")
```

---

## API Веб-интерфейса

### Базовые сведения

```
Base URL: http://localhost:5000
Content-Type: application/json
```

### Состояние

#### `GET /api/status`

Получить общий статус принтера.

**Ответ:**
```json
{
    "connected": true,
    "temperature": {
        "extruder": 57.5,
        "extruder_target": 200,
        "bed": 25.9,
        "bed_target": 0
    },
    "endstops": {
        "x_min": "L",
        "y_min": "L",
        "z_min": "L"
    }
}
```

### Подключение

#### `POST /api/connect`

Подключиться к принтеру.

**Ответ:**
```json
{
    "success": true,
    "message": "Connected"
}
```

#### `POST /api/disconnect`

Отключиться от принтера.

**Ответ:**
```json
{
    "success": true
}
```

### Команды

#### `POST /api/command`

Отправить G-код команду.

**Запрос:**
```json
{
    "command": "M104 S200"
}
```

**Ответ:**
```json
{
    "success": true,
    "command": "M104 S200"
}
```

---

## API Экрана

### Нагрев

#### `POST /api/screen/preheat`

**Запрос:**
```json
{
    "material": "pla"
}
```

Материалы: `pla`, `abs`, `petg`

**Ответ:**
```json
{
    "success": true,
    "material": "pla"
}
```

### Движение

#### `POST /api/screen/move`

**Запрос:**
```json
{
    "axis": "x",
    "distance": 10
}
```

Оси: `x`, `y`, `z`

**Ответ:**
```json
{
    "success": true,
    "axis": "X",
    "distance": 10
}
```

### Статус экрана

#### `GET /api/screen/status`

**Ответ:**
```json
{
    "state": "IDLE",
    "extruder_temp": 25.0,
    "extruder_target": 0.0,
    "bed_temp": 25.0,
    "bed_target": 0.0,
    "position": {
        "x": 0.0,
        "y": 0.0,
        "z": 0.0
    },
    "print_progress": 0,
    "print_file": "",
    "is_printing": false
}
```

### Печать

#### `POST /api/screen/print`

**Запрос:**
```json
{
    "action": "start",
    "filename": "benchy.gcode"
}
```

Действия: `start`, `pause`, `resume`, `stop`

**Ответ:**
```json
{
    "success": true,
    "action": "start"
}
```

---

## Примеры Кода

### Пример 1: Полный цикл печати

```python
#!/usr/bin/env python3
from screen_interface import PrinterScreenController
import time

# Инициализация
screen = PrinterScreenController()
screen.start()

# 1. Подвести оси в начало
print("Homing...")
screen.home_all()
time.sleep(2)

# 2. Нагрев
print("Heating...")
screen.preheat_pla()
time.sleep(5)

# 3. Начать печать
print("Starting print...")
screen.start_print('benchy.gcode')

# Симулировать печать
for i in range(100):
    screen.status.print_progress = i
    screen.status.print_time = i * 60
    time.sleep(0.5)

# 4. Остановить печать
screen.stop_print()
screen.stop()

print("Done!")
```

### Пример 2: Веб-API запросы

```bash
# Получить статус
curl http://localhost:5000/api/status

# Подключиться
curl -X POST http://localhost:5000/api/connect

# Нагрев PLA
curl -X POST http://localhost:5000/api/screen/preheat \
  -H "Content-Type: application/json" \
  -d '{"material": "pla"}'

# Движение на 10mm по X
curl -X POST http://localhost:5000/api/screen/move \
  -H "Content-Type: application/json" \
  -d '{"axis": "x", "distance": 10}'

# Начать печать
curl -X POST http://localhost:5000/api/screen/print \
  -H "Content-Type: application/json" \
  -d '{"action": "start", "filename": "test.gcode"}'
```

### Пример 3: Python запросы

```python
import requests
import json

BASE_URL = "http://localhost:5000"

# 1. Получить статус
response = requests.get(f"{BASE_URL}/api/screen/status")
status = response.json()
print(f"Температура: {status['extruder_temp']}°C")

# 2. Нагреть
requests.post(f"{BASE_URL}/api/screen/preheat",
              json={"material": "pla"})

# 3. Начать печать
requests.post(f"{BASE_URL}/api/screen/print",
              json={"action": "start", "filename": "benchy.gcode"})

# 4. Отправить G-код
requests.post(f"{BASE_URL}/api/command",
              json={"command": "M104 S200"})
```

---

## Тестирование

### Интерактивное тестирование экрана

```bash
python3 screen_interface.py
```

Команды:
```
1 - PLA нагрев (200°C сопло, 60°C стол)
2 - ABS нагрев (235°C сопло, 100°C стол)
3 - Home (подвести оси в начало)
4 - Печать (начать печать benchy.gcode)
5 - Симулировать нагрев
q - Выход

up/down/select - Управление меню
```

### Запуск полного интерфейса

```bash
python3 printer_interface.py
```

Это запустит:
- ✓ Локальный экран (в терминале)
- ✓ Веб-сервер (http://localhost:5000)
- ✓ Serial connection (если есть принтер)

---

## Состояния PrinterState

```python
PrinterState.IDLE      # Ожидание
PrinterState.HEATING   # Нагрев перед печатью
PrinterState.PRINTING  # Печать активна
PrinterState.PAUSED    # Печать на паузе
PrinterState.COOLING   # Охлаждение после печати
PrinterState.ERROR     # Ошибка
```

---

## Кнопки

```
Доступные кнопки:

'UP'         - Вверх (меню, управление температурой)
'DOWN'       - Вниз (меню)
'LEFT'       - Влево (уменьшение значений)
'RIGHT'      - Вправо (увеличение значений)
'SELECT'     - Выбрать (нажать энкодер)
'BACK'       - Назад (выход из меню)
'ENCODER_CW' - Энкодер по часовой (вращение вправо)
'ENCODER_CCW'- Энкодер против часовой (вращение влево)
```

---

## Параметры TemperatureSettings

```python
@dataclass
class TemperatureSettings:
    pla_extruder: int = 200      # PLA сопло
    pla_bed: int = 60            # PLA стол
    abs_extruder: int = 235      # ABS сопло
    abs_bed: int = 100           # ABS стол
    petg_extruder: int = 225     # PETG сопло
    petg_bed: int = 80           # PETG стол
```

---

## Типы Меню

```python
MenuType.MAIN          # Главное меню
MenuType.TEMPERATURE   # Управление температурой
MenuType.MOVEMENT      # Управление движением
MenuType.SD_CARD       # SD карта (файлы)
MenuType.SETTINGS      # Настройки принтера
MenuType.INFO          # Информация о системе
```

---

## Устранение проблем

### Экран не обновляется
- Проверить `screen.running` флаг
- Убедиться, что `screen.start()` вызван
- Проверить размер terminal (минимум 80x24)

### Нет подключения к принтеру
- Проверить USB кабель
- Проверить правильный COM port в `printer_interface.py`
- Проверить скорость бода (BAUDRATE = 250000)

### API недоступен
- Убедиться, что Flask запущен
- Проверить port 5000 свободен: `lsof -i :5000`
- Проверить firewall

### Симуляция вместо реального принтера
- `printer_interface.py` работает в режиме симуляции, если нет подключения
- Для реального принтера подключить USB и обновить port в коде

---

## Ссылки

- [FIRMWARE_ARCHITECTURE.md](FIRMWARE_ARCHITECTURE.md) - Архитектура Марлина
- [printer_interface.py](printer_interface.py) - Интеграция веб + экран
- [screen_interface.py](screen_interface.py) - Локальный экран

---

**Версия:** 2.0  
**Последнее обновление:** 2026-06-25  
**Автор:** Marlin Screen Interface  
**Лицензия:** GPL-3.0
