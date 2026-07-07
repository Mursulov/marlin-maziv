# 📑 Индекс всех файлов и документаций

> **Ты понял что в прошивке, и теперь можешь писать свои интерфейсы для экрана!**

---

## 🗂️ Основные файлы

### 🖥️ Интерфейсы

| Файл | Описание | Строк | Статус |
|------|---------|-------|--------|
| **screen_interface.py** | 🖥️ Локальный экран + кнопки | 580 | ✅ Готово |
| **printer_interface.py** | 🌐 Web API + Serial | 200+ | ✅ Обновлено |
| **examples.py** | 💡 8 полных примеров | 500+ | ✅ Готово |

### 📚 Документация

| Файл | Описание | Объём |
|------|---------|-------|
| **[README_INTERFACES.md](README_INTERFACES.md)** | 📖 Этот главный файл | 4,000 слов |
| **[FIRMWARE_ARCHITECTURE.md](FIRMWARE_ARCHITECTURE.md)** | 🧠 Как работает Marlin | 3,500 слов |
| **[INTERFACE_DOCUMENTATION.md](INTERFACE_DOCUMENTATION.md)** | 📖 API + примеры | 3,000 слов |
| **[QUICKSTART.md](QUICKSTART.md)** | ⚡ Быстрый старт | 2,000 слов |
| **[FILE_INDEX.md](FILE_INDEX.md)** | 📑 Индекс (этот файл) | 1,000 слов |

---

## 🎯 Навигация для разных уровней

### 👶 Совсем новичок?

```
1. Прочитайте:  QUICKSTART.md (5 минут)
2. Запустите:   python3 screen_interface.py
3. Выполните:   Примеры 1-3 из examples.py
4. Поэкспериментируйте!
```

### 👨‍💼 Знаком с Python?

```
1. Прочитайте:  FIRMWARE_ARCHITECTURE.md (10 минут)
2. Изучите:     screen_interface.py (код)
3. Запустите:   examples.py (все примеры)
4. Создайте:    Свой интерфейс на основе классов
```

### 🎓 Хочу вникнуть глубже?

```
1. Прочитайте:  FIRMWARE_ARCHITECTURE.md (полностью)
2. Изучите:     Исходный код screen_interface.py
3. Прочитайте:  INTERFACE_DOCUMENTATION.md (API)
4. Модифицируйте: printer_interface.py под себя
5. Интегрируйте: С вашей системой управления
```

---

## 📖 Что находится в каждом файле

### QUICKSTART.md (⚡ Быстрый старт)

**Содержание:**
```
✅ Шаг 1: Тестирование локального экрана
✅ Шаг 2: Запуск полного интерфейса (веб + экран)
✅ Шаг 3: Использование Web API
✅ Как это работает (диаграммы)
✅ Примеры для разных сценариев
✅ Частые вопросы
✅ Структура файлов
✅ Чек-лист первого запуска
✅ Устранение проблем
```

**Когда читать:** 🆕 В первый раз, не знаете с чего начать  
**Когда закончить:** Когда запустили первый пример

---

### FIRMWARE_ARCHITECTURE.md (🧠 Архитектура)

**Содержание:**
```
✅ Обзор системы Marlin
✅ Основные компоненты (HAL, G-код, LCD, Temperature)
✅ Цикл работы (main_loop)
✅ Система температур и PID контроллер
✅ Система G-кодов (команды принтера)
✅ Система прерываний (ISR)
✅ LCD система и интерфейсы
✅ Поток управления UI
✅ Состояния печати
✅ Обработка G-кода
✅ Система памяти (EEPROM)
✅ Примеры параметров для вашей платы
```

**Когда читать:** 📚 Хочу понять, как это работает  
**Результат:** Поймёте архитектуру Марлина на 80%

---

### INTERFACE_DOCUMENTATION.md (📖 Полная документация)

**Содержание:**
```
✅ Архитектура системы (диаграмма)
✅ Использование локального экрана (6 примеров)
✅ API веб-интерфейса (все endpoints)
✅ Примеры кода (Python, cURL, Bash)
✅ Полная документация каждого метода
✅ Состояния PrinterState
✅ Типы меню MenuType
✅ Кнопки и управление
✅ Параметры TemperatureSettings
✅ Устранение проблем и FAQ
```

**Когда читать:** 🔧 Нужны детали, хочу использовать API  
**Результат:** Сможете использовать все функции API

---

### screen_interface.py (🖥️ Локальный экран)

**Классы:**
```
ButtonHandler
  ├─ press_button()
  ├─ release_button()
  ├─ on_button()  # Регистрация обработчика
  └─ is_held()

MenuSystem
  ├─ get_current_menu()
  ├─ move_selection_up()
  ├─ move_selection_down()
  ├─ select_option()
  └─ go_back()

ScreenRenderer
  ├─ render_status_bar()
  ├─ render_menu()
  ├─ render_print_status()
  └─ render_temperature_control()

PrinterScreenController
  ├─ home_all()
  ├─ move_axis()
  ├─ preheat_pla/abs/petg()
  ├─ start_print()
  ├─ pause_print()
  ├─ resume_print()
  ├─ stop_print()
  ├─ show_error()
  ├─ display_loop()
  ├─ start() / stop()
  └─ render_current_screen()
```

**Как использовать:**
```python
from screen_interface import PrinterScreenController

screen = PrinterScreenController()
screen.start()
screen.preheat_pla()
screen.home_all()
# ...
screen.stop()
```

**Строк кода:** 580  
**Класс главного контроллера:** `PrinterScreenController`

---

### printer_interface.py (🌐 Web API)

**Компоненты:**
```
PrinterSerial
  ├─ connect()
  ├─ send_command()
  ├─ get_temperature()
  ├─ get_endstops()
  └─ disconnect()

Flask endpoints
  ├─ GET  /api/status
  ├─ POST /api/connect
  ├─ POST /api/disconnect
  ├─ POST /api/command
  ├─ POST /api/screen/preheat
  ├─ POST /api/screen/move
  ├─ GET  /api/screen/status
  ├─ POST /api/screen/print
  └─ ...
```

**Как использовать:**
```bash
# Запуск
python3 printer_interface.py

# API вызовы
curl http://localhost:5000/api/screen/status
curl -X POST http://localhost:5000/api/screen/preheat -d '{"material":"pla"}'
```

**Порт:** 5000  
**Базовый URL:** http://localhost:5000

---

### examples.py (💡 Примеры)

**8 примеров:**

| # | Пример | Описание | Сложность |
|---|--------|---------|-----------|
| 1 | Базовое управление | Home, нагрев, печать | ⭐ Легко |
| 2 | Обработка кнопок | Нажатия и обработчики | ⭐ Легко |
| 3 | Мониторинг температуры | Отслеживание нагрева | ⭐ Легко |
| 4 | Web API | HTTP запросы | ⭐ Легко |
| 5 | Полный цикл печати | От начала до конца | ⭐⭐ Средне |
| 6 | Многопоточность | Параллельные потоки | ⭐⭐ Средне |
| 7 | Обработка ошибок | Ошибки и исключения | ⭐⭐ Средне |
| 8 | Навигация по меню | Система меню | ⭐⭐⭐ Сложно |

**Запуск:**
```bash
python3 examples.py
# Выберите номер (1-8, 9 - все, 0 - выход)
```

---

## 🚀 Рекомендуемые маршруты обучения

### Маршрут 1: "Я хочу использовать готовое решение" (30 мин)

```
1. Прочитайте QUICKSTART.md (10 мин)
2. Запустите python3 screen_interface.py (5 мин)
3. Экспериментируйте с примерами (15 мин)
4. Готово! Используйте в своём проекте
```

### Маршрут 2: "Я хочу понять как это работает" (2 часа)

```
1. QUICKSTART.md (20 мин)
2. FIRMWARE_ARCHITECTURE.md (40 мин)
3. INTERFACE_DOCUMENTATION.md (30 мин)
4. Запустите все примеры (20 мин)
5. Модифицируйте код (10 мин)
```

### Маршрут 3: "Я хочу создать свой интерфейс" (4 часа)

```
1. Весь путь маршрута 2
2. Внимательно изучите screen_interface.py (30 мин)
3. Изучите printer_interface.py (20 мин)
4. Создайте свой интерфейс (2+ часа)
   - Добавьте новые меню
   - Добавьте новые функции
   - Интегрируйте с вашей системой
```

---

## 📊 Граф зависимостей файлов

```
┌─────────────────────────────┐
│    Ваше приложение          │
│    (ваш код)                │
└────────────┬────────────────┘
             │
      ┌──────┴──────────┐
      │                 │
      ▼                 ▼
┌─────────────────┐ ┌─────────────────┐
│screen_interface │ │printer_interface│
│.py              │ │.py              │
└────────┬────────┘ └────────┬────────┘
         │                    │
         │    ┌───────────────┘
         │    │
         ▼    ▼
    ┌─────────────┐
    │PrinterSerial│
    │  /USB port  │
    └─────┬───────┘
          │
          ▼
   ┌────────────────┐
   │ Marlin Firmware│
   │ (ATmega1284P)  │
   └────────────────┘
```

---

## 🔄 Поток данных

### Пример 1: Нагрев PLA через экран

```
1. screen.preheat_pla()
   ↓
2. set_target_temp(200, 60)
   ↓
3. printer.send_command("M104 S200")
   ↓
4. Serial: "M104 S200\n"
   ↓
5. Marlin: устанавливает температуру
   ↓
6. Marlin: отправляет "T:25/200 B:30/0"
   ↓
7. printer.parse_response()
   ↓
8. screen.update_status()
   ↓
9. Экран показывает: "Сопло: 25°C → 200°C"
```

### Пример 2: Управление через Web API

```
1. curl POST /api/screen/preheat {"material": "pla"}
   ↓
2. Flask endpoint: screen_preheat()
   ↓
3. screen_controller.preheat_pla()
   ↓
4. (процесс как выше)
   ↓
5. Ответ: {"success": true, "material": "pla"}
```

---

## 🎓 Иерархия классов

```
PrinterScreenController (главный класс)
├─ ButtonHandler
│  └─ buttons: dict
│  └─ callbacks: dict
│  └─ press_button()
│  └─ on_button()
├─ MenuSystem
│  └─ menus: dict
│  └─ current_menu_type: MenuType
│  └─ move_selection_up/down()
├─ ScreenRenderer
│  └─ render_status_bar()
│  └─ render_menu()
├─ PrinterStatus (dataclass)
│  └─ state: PrinterState
│  └─ extruder_temp: float
│  └─ bed_temp: float
│  └─ position_x/y/z: float
│  └─ print_progress: int
└─ TemperatureSettings (dataclass)
   └─ pla_extruder: int = 200
   └─ abs_extruder: int = 235
   └─ petg_extruder: int = 225
```

---

## 📝 Основные типы данных

### Enums

```python
class PrinterState(Enum):
    IDLE = 0
    HEATING = 1
    PRINTING = 2
    PAUSED = 3
    COOLING = 4
    ERROR = 5

class MenuType(Enum):
    MAIN = 0
    TEMPERATURE = 1
    MOVEMENT = 2
    SD_CARD = 3
    SETTINGS = 4
    INFO = 5

class ButtonState(Enum):
    IDLE = 0
    PRESSED = 1
    HELD = 2
    RELEASED = 3
```

### Dataclasses

```python
@dataclass
class PrinterStatus:
    state: PrinterState
    extruder_temp: float
    extruder_target: float
    bed_temp: float
    bed_target: float
    position_x/y/z: float
    print_progress: int
    print_file: str
    error_message: str

@dataclass
class TemperatureSettings:
    pla_extruder: int = 200
    pla_bed: int = 60
    abs_extruder: int = 235
    abs_bed: int = 100
```

---

## 🔗 Ссылки внутри проекта

```
📖 Документация
├─ QUICKSTART.md           ⚡ Начните отсюда
├─ FIRMWARE_ARCHITECTURE.md 🧠 Понимание Марлина
├─ INTERFACE_DOCUMENTATION.md 📖 API документация
└─ README_INTERFACES.md    📑 Главный README

💻 Код
├─ screen_interface.py     🖥️ Интерфейс экрана
├─ printer_interface.py    🌐 Web API
└─ examples.py             💡 Примеры

📑 Файлы
└─ FILE_INDEX.md (этот файл) 📑 Навигация
```

---

## ✅ Чек-лист использования

### ✔️ Минимум для начала

- [ ] Прочитал QUICKSTART.md
- [ ] Запустил screen_interface.py
- [ ] Пробежался по примерам 1-3
- [ ] Запустил printer_interface.py
- [ ] Проверил Web API через curl

### ✔️ Полное использование

- [ ] Прочитал FIRMWARE_ARCHITECTURE.md
- [ ] Прочитал INTERFACE_DOCUMENTATION.md
- [ ] Запустил все 8 примеров
- [ ] Модифицировал код для своих нужд
- [ ] Интегрировал с моим приложением

### ✔️ Глубокое понимание

- [ ] Изучил весь исходный код
- [ ] Создал свой интерфейс на основе классов
- [ ] Добавил новые функции
- [ ] Подключил реальный принтер
- [ ] Протестировал все сценарии

---

## 🎁 Бонусы

### Расширение функциональности

```python
# Добавить в ваш код:

# 1. История печати
print_history = []

# 2. Предупреждения
if extruder_temp > 250:
    show_warning("Опасно высокая температура!")

# 3. Автозахват
if print_progress == 100:
    show_notification("Печать завершена! Нажмите кнопку.")

# 4. Статистика
print_stats = {
    'total_time': 0,
    'total_prints': 0,
    'failed_prints': 0,
    'avg_print_time': 0
}
```

---

## 🆘 Быстрая помощь

### "Где начать?"
👉 [QUICKSTART.md](QUICKSTART.md)

### "Как это работает?"
👉 [FIRMWARE_ARCHITECTURE.md](FIRMWARE_ARCHITECTURE.md)

### "Какие есть API?"
👉 [INTERFACE_DOCUMENTATION.md](INTERFACE_DOCUMENTATION.md)

### "Примеры кода?"
👉 [examples.py](examples.py)

### "Не работает!"
👉 QUICKSTART.md → Раздел "Устранение проблем"

---

## 🌟 Результат

После работы с этим проектом вы:

✅ Поймёте архитектуру Marlin  
✅ Сможете управлять 3D-принтером  
✅ Создадите свои интерфейсы  
✅ Напишете G-код команды  
✅ Разберётесь в温度контроле  
✅ Научитесь работать с Serial портом  
✅ Создадите Web API  
✅ Освоите многопоточность  

---

**🎉 Готовы начать? [QUICKSTART.md](QUICKSTART.md) →**

---

*Последнее обновление: 2026-06-25*  
*Версия: 2.0*  
*Лицензия: GPL-3.0*
