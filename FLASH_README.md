# 🎯 ГОТОВЫЙ НАБОР ДЛЯ ЗАГРУЗКИ ПРОШИВКИ

> **Всё что нужно для загрузки Marlin в Prusa i3 Melzi**

---

## 📦 Что ты получил

✅ **3 способа загрузки:**
1. **Интерактивный Python скрипт** (easiest)
2. **Bash скрипт** (для Linux/macOS)
3. **Ручная загрузка** через PlatformIO

✅ **Полная документация:**
- [FLASH_FIRMWARE.md](FLASH_FIRMWARE.md) - подробное руководство
- [FLASH_QUICK.md](FLASH_QUICK.md) - краткая версия

✅ **Уже подготовлено:**
- ✓ Configuration.h для твоей платы
- ✓ platformio.ini с правильными настройками
- ✓ PlatformIO установлен в виртуальном окружении

---

## 🚀 САМЫЙ БЫСТРЫЙ СПОСОБ

### Способ 1️⃣: Python скрипт (любая ОС)

```bash
cd /Users/maksim/Downloads/Marlin-2.1.2.8
python3 flash_firmware.py
```

**Скрипт автоматически:**
- Найдёт подключенный принтер
- Скомпилирует прошивку
- Загрузит в принтер
- Проверит что работает

---

### Способ 2️⃣: Bash скрипт (macOS/Linux)

```bash
cd /Users/maksim/Downloads/Marlin-2.1.2.8
chmod +x flash.sh
./flash.sh
```

---

### Способ 3️⃣: Вручную через терминал

```bash
cd /Users/maksim/Downloads/Marlin-2.1.2.8

# Активировать виртуальное окружение
source .venv/bin/activate

# Компилировать
platformio run -e melzi

# Загружать
platformio run -e melzi --target upload

# Мониторить
platformio device monitor -e melzi -b 250000
```

---

## 📋 ПЕРЕД ЗАГРУЗКОЙ

**⚠️ Обязательно проверь:**

- [ ] USB кабель подключен к принтеру
- [ ] Принтер включен
- [ ] НЕТ никаких движений головки
- [ ] НЕТ нагрева (нагреватели холодные)
- [ ] Установлены драйверы USB (если нужны)

**Твой принтер:**
- Марка: Prusa i3
- Плата: Melzi v2.0
- Процессор: ATmega1284P
- Скорость бода: 250000

---

## 🔌 ПРОВЕРКА ПОДКЛЮЧЕНИЯ

### macOS
```bash
ls /dev/tty.usbserial*
# Должно быть что-то типа:
# /dev/tty.usbserial-A9ALT7RR
```

### Linux
```bash
ls /dev/ttyUSB*
# Должно быть:
# /dev/ttyUSB0
```

### Windows
```powershell
Get-WmiObject Win32_SerialPort
# Должно быть: COM3, COM4 и т.д.
```

---

## 🎯 ПОЛНАЯ ИНСТРУКЦИЯ (шаг за шагом)

### Шаг 1: Подключить принтер
```
1. Возьми USB кабель
2. Подключи к принтеру (обычно микро-USB)
3. Подключи к компьютеру
4. Включи принтер
```

### Шаг 2: Проверить что найден
```bash
# macOS/Linux
ls /dev/tty*

# Ты должен увидеть что-то новое (твой принтер)
```

### Шаг 3: Запустить загрузку
```bash
cd /Users/maksim/Downloads/Marlin-2.1.2.8
python3 flash_firmware.py

# Или через bash
./flash.sh
```

### Шаг 4: Выбрать порт
```
Скрипт спросит какой порт использовать
Если только один - выберет автоматически
```

### Шаг 5: Подтвердить загрузку
```
Скрипт покажет предупреждение
Ты должен написать: y
И нажать Enter
```

### Шаг 6: Ждать загрузки
```
Будет:
1. Компиляция (1-2 минуты)
2. Загрузка (30 секунд)
3. Перезагрузка принтера

НЕ ОТКЛЮЧАЙ ПРИНТЕР!
```

### Шаг 7: Проверить что работает
```bash
# После завершения, проверь в Serial Monitor
screen /dev/tty.usbserial-XXXXX 250000

# Отправь команду (и нажми Enter)
M105

# Ты должен получить ответ типа:
# T:25.00 /0.00 B:25.00 /0.00 @:0

# Выход из screen: Ctrl+A, затем Ctrl+D
```

---

## ✅ ЕСЛИ ВСЁ ПРОШЛО УСПЕШНО

```bash
# Используй интерфейсы для управления принтером:

# 1. Локальный экран
python3 screen_interface.py

# 2. Web API
python3 printer_interface.py
# Откройти: http://localhost:5000

# 3. Примеры кода
python3 examples.py
```

---

## ❌ ЕСЛИ ЧТО-ТО ПОШЛО НЕ ТАК

### Проблема: "Port not found"
```
1. Проверь USB кабель
2. Включи принтер
3. Перезагрузись сам
4. Попробуй другой USB порт
```

### Проблема: "Device not responding"
```
1. Отключи USB
2. Подожди 3 секунды
3. Подключи обратно
4. Попробуй снова
```

### Проблема: "Compilation failed"
```
1. Проверь Configuration.h
2. Убедись что Board правильный (Melzi)
3. Очисти build: platformio run -e melzi -t clean
4. Попробуй еще раз
```

### Проблема: "Upload failed"
```
1. Проверь скорость бода: должно быть 115200
2. Попробуй другой USB порт
3. Перезагрузи принтер
4. Используй другой кабель
```

---

## 📚 ПОЛНАЯ ДОКУМЕНТАЦИЯ

- **Подробное руководство:** [FLASH_FIRMWARE.md](FLASH_FIRMWARE.md)
- **Краткая версия:** [FLASH_QUICK.md](FLASH_QUICK.md)
- **Интерфейсы:** [QUICKSTART.md](QUICKSTART.md)
- **Архитектура Марлина:** [FIRMWARE_ARCHITECTURE.md](FIRMWARE_ARCHITECTURE.md)

---

## 🎓 ФАЙЛЫ ДЛЯ ЗАГРУЗКИ

| Файл | Описание |
|------|---------|
| `flash_firmware.py` | Интерактивный Python скрипт |
| `flash.sh` | Bash скрипт (macOS/Linux) |
| `platformio.ini` | Конфигурация PlatformIO |
| `Marlin/Configuration.h` | Настройки принтера |
| `Marlin/Marlin.ino` | Главный файл прошивки |

---

## 💾 РЕЗЕРВНАЯ КОПИЯ (опционально)

Перед загрузкой новой прошивки, сохрани старую:

```bash
# Через avrdude
avrdude -p atmega1284p -c stk500 -P /dev/tty.usbserial-XXXXX \
  -b 115200 -U flash:r:firmware_backup.hex:i

# Можешь откатиться позже, если что-то не работает
```

---

## 🔄 ОТКАТ НА СТАРУЮ ПРОШИВКУ

Если что-то пошло не так:

```bash
# Загрузи старый файл
avrdude -p atmega1284p -c stk500 -P /dev/tty.usbserial-XXXXX \
  -b 115200 -U flash:w:firmware_backup.hex:i
```

---

## 📊 ТРЕБУЕМЫЕ ПРОГРАММЫ

✅ **Уже установлены:**
- ✓ Python 3.14+
- ✓ PlatformIO (в виртуальном окружении)
- ✓ Flask, PySerial, Requests

❌ **Могут быть нужны:**
- Драйвер для USB-Serial (CH340/CP2102)
- Arduino IDE (опционально, для отладки)

---

## 🎯 БЫСТРАЯ СПРАВКА

```bash
# Компилировать
platformio run -e melzi

# Загружать
platformio run -e melzi --target upload

# Мониторить Serial
platformio device monitor -e melzi -b 250000

# Очистить build
platformio run -e melzi -t clean

# Вся информация о плате
platformio boards melzi
```

---

## 🚀 НАЧНИ СЕЙЧАС!

```bash
# Запусти одну из команд:

# Вариант 1 (самый простой)
python3 flash_firmware.py

# Вариант 2 (для macOS/Linux)
./flash.sh

# Вариант 3 (вручную)
platformio run -e melzi --target upload
```

---

## ✨ ПОСЛЕ ЗАГРУЗКИ

```bash
# Проверь в Serial Monitor
screen /dev/tty.usbserial-XXXXX 250000

# Запусти интерфейсы
python3 screen_interface.py
python3 printer_interface.py

# И начни печатать! 🖨️
```

---

**Готов? Начинай!** 🚀

`python3 flash_firmware.py`

Для вопросов см. [FLASH_FIRMWARE.md](FLASH_FIRMWARE.md)
