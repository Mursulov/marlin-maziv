# 🚀 Быстрый Старт

## Шаг 1: Тестирование локального экрана

```bash
# Запустить интерактивный демо экрана
python3 screen_interface.py
```

**Команды в демо:**
- `1` - PLA нагрев
- `2` - ABS нагрев  
- `3` - Home (начало координат)
- `4` - Начать печать
- `5` - Симулировать нагрев
- `up/down/select` - Управление меню
- `q` - Выход

---

## Шаг 2: Запуск полного интерфейса (веб + экран)

```bash
python3 printer_interface.py
```

Это запустит:
- 🖥️ **Локальный экран** (в терминале с меню)
- 🌐 **Веб-сервер** на http://localhost:5000
- 🔗 **Serial подключение** к принтеру (если подключен)

---

## Шаг 3: Использование Web API

### В другом терминале:

```bash
# 1️⃣ Проверить статус
curl http://localhost:5000/api/screen/status

# 2️⃣ Нагреть принтер (PLA)
curl -X POST http://localhost:5000/api/screen/preheat \
  -H "Content-Type: application/json" \
  -d '{"material": "pla"}'

# 3️⃣ Подвести оси в начало
curl -X POST http://localhost:5000/api/screen/move \
  -H "Content-Type: application/json" \
  -d '{"axis": "x", "distance": 0}'

# 4️⃣ Начать печать
curl -X POST http://localhost:5000/api/screen/print \
  -H "Content-Type: application/json" \
  -d '{"action": "start", "filename": "test.gcode"}'

# 5️⃣ Отправить G-код команду
curl -X POST http://localhost:5000/api/command \
  -H "Content-Type: application/json" \
  -d '{"command": "M104 S200"}'
```

---

## Как это работает? 🧠

### Архитектура данных:

```
Физический принтер (USB)
        ↓
  PrinterSerial
        ↓
  ┌─────────────────────┐
  │ screen_interface.py │ ← Локальный экран
  │ printer_interface   │
  └─────────────────────┘
        ↓
  🌐 Web API (Flask)
        ↓
    Веб-браузер / curl / Python requests
```

### Поток данных при нагреве:

```
Web API: POST /api/screen/preheat
    ↓
PrinterScreenController.preheat_pla()
    ↓
set_target_temp(200, 60)
    ↓
PrinterSerial.send_command("M104 S200")
    ↓
Marlin firmware устанавливает температуру
    ↓
M105 - читает температуру
    ↓
Отправляет "T:25/200 B:30/0" обратно
    ↓
screen_controller.update_status()
    ↓
Экран показывает "Сопло: 25.0°C → 200.0°C"
```

---

## Примеры для разных сценариев

### 📋 Сценарий 1: Запуск простой печати

```python
#!/usr/bin/env python3
from screen_interface import PrinterScreenController
import time

# Инициализировать экран
screen = PrinterScreenController()
screen.start()

try:
    # 1. Подвести оси
    print("1. Homing...")
    screen.home_all()
    time.sleep(1)
    
    # 2. Нагреть
    print("2. Heating for PLA...")
    screen.preheat_pla()
    time.sleep(3)
    
    # 3. Печать
    print("3. Starting print...")
    screen.start_print('benchy.gcode')
    time.sleep(2)
    
    # 4. Показать статус
    status = screen.status
    print(f"\nТекущий статус:")
    print(f"  Сопло: {status.extruder_temp}°C → {status.extruder_target}°C")
    print(f"  Стол: {status.bed_temp}°C → {status.bed_target}°C")
    print(f"  Файл: {status.print_file}")
    print(f"  Статус: {status.state.name}")
    
finally:
    screen.stop()
```

### 📋 Сценарий 2: Web контроль через Python

```python
#!/usr/bin/env python3
import requests
import time

BASE_URL = "http://localhost:5000"

def api_call(endpoint, method='GET', data=None):
    url = f"{BASE_URL}{endpoint}"
    if method == 'GET':
        return requests.get(url).json()
    else:
        return requests.post(url, json=data).json()

# 1. Получить текущий статус
status = api_call('/api/screen/status')
print(f"Статус: {status['state']}")
print(f"Сопло: {status['extruder_temp']}°C → {status['extruder_target']}°C")

# 2. Нагреть
api_call('/api/screen/preheat', 'POST', {'material': 'pla'})
print("✓ PLA режим включен")

# 3. Подождать 5 секунд
time.sleep(5)

# 4. Начать печать
api_call('/api/screen/print', 'POST', {
    'action': 'start',
    'filename': 'benchy.gcode'
})
print("✓ Печать началась")

# 5. Проверить прогресс
for i in range(5):
    status = api_call('/api/screen/status')
    print(f"Прогресс: {status['print_progress']}%")
    time.sleep(1)
```

### 📋 Сценарий 3: Кнопочное управление (реальный экран)

```python
#!/usr/bin/env python3
from screen_interface import PrinterScreenController, ButtonState
import time

screen = PrinterScreenController()
screen.start()

# Подпишемся на события кнопок
def on_select():
    print("✓ SELECT нажата!")
    option = screen.menu_system.get_selected_option()
    if option:
        print(f"  Выбрано: {option.name}")

def on_back():
    print("✓ BACK нажата!")
    screen.menu_system.go_back()

screen.button_handler.on_button('SELECT', ButtonState.PRESSED, on_select)
screen.button_handler.on_button('BACK', ButtonState.PRESSED, on_back)

# Симулировать нажатия
for i in range(3):
    print(f"\n--- Итерация {i+1} ---")
    
    # Нажать DOWN (вниз по меню)
    screen.button_handler.press_button('DOWN')
    time.sleep(0.1)
    screen.button_handler.release_button('DOWN')
    
    # Нажать SELECT (выбрать)
    screen.button_handler.press_button('SELECT')
    time.sleep(0.1)
    screen.button_handler.release_button('SELECT')
    
    time.sleep(1)

screen.stop()
```

---

## 🎯 Частые вопросы

**Q: Как подключить реальный принтер?**  
A: Отредактируйте `printer_interface.py` и измените строку:
```python
printer = PrinterSerial("/dev/tty.usbserial-A9ALT7RR")
```
На ваш реальный COM port (Windows: `COM3`, Linux: `/dev/ttyUSB0`)

**Q: Как создать файл печати (.gcode)?**  
A: Используйте слайсер (Cura, PrusaSlicer) и экспортируйте модель в G-код.

**Q: Какая скорость передачи данных (бод)?**  
A: Для Melzi платы - 250000 бод (уже установлено в Configuration.h)

**Q: Как подключиться к экрану удалённо?**  
A: Flask сервер слушает на всех интерфейсах (`0.0.0.0`), поэтому можно:
```bash
curl http://<IP_ПРИНТЕРА>:5000/api/screen/status
```

**Q: Что означают эти каракули на экране?**  
A: Это Unicode символы для красивого отображения. Если не работает, отредактируйте `screen_interface.py` и замените символы на ASCII.

---

## 📊 Структура файлов

```
Marlin-2.1.2.8/
├── screen_interface.py          ← 🖥️ Интерфейс экрана
├── printer_interface.py         ← 🌐 Web API + Serial
├── FIRMWARE_ARCHITECTURE.md     ← 📚 Архитектура
├── INTERFACE_DOCUMENTATION.md   ← 📖 Полная документация
├── QUICKSTART.md                ← ⚡ Этот файл
│
├── Marlin/
│   ├── Configuration.h          ← Настройки принтера
│   ├── Configuration_adv.h
│   ├── Marlin.ino
│   └── src/
│       ├── lcd/                 ← LCD система
│       ├── module/temperature.* ← Тепловой контроль
│       ├── gcode/               ← G-код команды
│       └── ...
│
└── ...
```

---

## ✅ Чек-лист первого запуска

- [ ] Клонирован репозиторий Marlin
- [ ] Python 3.7+ установлен
- [ ] Зависимости установлены: `pip install flask pyserial`
- [ ] Принтер подключен по USB (опционально)
- [ ] Запущен демо экрана: `python3 screen_interface.py`
- [ ] Запущен полный интерфейс: `python3 printer_interface.py`
- [ ] Проверена Web API: `curl http://localhost:5000/api/screen/status`
- [ ] Выполнены примеры кода
- [ ] Настроены кнопки (если есть реальный экран)

---

## 🆘 Если что-то не работает

1. **Проверить логи:**
   ```bash
   tail -f screen_interface.py
   ```

2. **Проверить порт 5000:**
   ```bash
   lsof -i :5000
   # Если занят:
   kill -9 <PID>
   ```

3. **Проверить USB подключение:**
   ```bash
   # macOS
   ls /dev/tty.usbserial*
   
   # Linux
   ls /dev/ttyUSB*
   
   # Windows (PowerShell)
   Get-WmiObject Win32_SerialPort
   ```

4. **Проверить бод рейт:**
   - Marlin: 250000 (см. Configuration.h)
   - printer_interface.py: 115200 (может потребоваться изменить)

---

## 📱 Интеграция с мобильным устройством

Можно контролировать принтер со смартфона:

```bash
# На компьютере с принтером
python3 printer_interface.py

# На смартфоне (в браузере)
http://<IP_КОМПЬЮТЕРА>:5000/api/screen/status

# Или использовать cURL на смартфоне (Termux)
curl http://<IP_КОМПЬЮТЕРА>:5000/api/screen/status
```

---

**Готово! 🎉 Теперь вы можете управлять принтером!**

Для более подробной информации см. [INTERFACE_DOCUMENTATION.md](INTERFACE_DOCUMENTATION.md)
