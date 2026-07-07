# 🖨️ Руководство по загрузке прошивки Marlin в принтер

## 📋 Что нужно для загрузки

✅ **Марлин 2.1.2.8** (уже скачан)  
✅ **VS Code** (установлен)  
✅ **PlatformIO** (расширение для VS Code)  
✅ **USB кабель** к принтеру  
✅ **USB драйверы** для платы (если нужны)  

---

## 🚀 Пошаговая инструкция

### Шаг 1: Установить PlatformIO (если еще не установлен)

```bash
# В VS Code:
# Ctrl+Shift+X (или Cmd+Shift+X на Mac)
# Ищем "PlatformIO IDE"
# Нажимаем "Install"
```

Или через терминал:
```bash
pip install platformio
```

---

### Шаг 2: Проверить Configuration.h для вашего принтера

**Текущая конфигурация для Prusa i3 Melzi v2.0:**

```cpp
#define MOTHERBOARD BOARD_MELZI          // ✅ ATmega1284P
#define CUSTOM_MACHINE_NAME "Prusa i3 Melzi"
#define SERIAL_PORT 0                     // ✅ Serial порт
#define BAUDRATE 250000                   // ✅ Скорость
#define EXTRUDERS 1                       // ✅ 1 экструдер
#define TEMP_SENSOR_0 1                   // ✅ Thermistor
#define TEMP_SENSOR_BED 1                 // ✅ Thermistor
#define HEATER_0_MINTEMP 5                // Минимум 5°C
#define HEATER_0_MAXTEMP 275              // Максимум 275°C
#define BED_MAXTEMP 120                   // Стол максимум 120°C
```

✅ **Конфигурация уже настроена для вашей платы!**

---

### Шаг 3: Открыть проект в VS Code

```bash
# Перейди в папку проекта
cd /Users/maksim/Downloads/Marlin-2.1.2.8

# Открой в VS Code
code .
```

Или просто откройте файл `Marlin/Marlin.ino` в VS Code.

---

### Шаг 4: Подключить принтер по USB

1. Подключи USB кабель к принтеру
2. Принтер должен распознаться как Serial device
3. Проверь порт:

**macOS:**
```bash
ls /dev/tty.usbserial*
# Должно быть что-то типа: /dev/tty.usbserial-A9ALT7RR
```

**Linux:**
```bash
ls /dev/ttyUSB*
# Должно быть: /dev/ttyUSB0
```

**Windows:**
```powershell
Get-WmiObject Win32_SerialPort
# Должно быть: COM3, COM4 и т.д.
```

---

### Шаг 5: Выбрать среду сборки в PlatformIO

1. Откройте файл `platformio.ini`
2. Найдите секцию для Melzi:

```ini
[env:melzi]
platform = atmelavr
board = melzi
board_build.f_cpu = 16000000L
framework = arduino
upload_protocol = serial
upload_port = /dev/tty.usbserial-A9ALT7RR    ; ← ИЗМЕНИ НА СВОЙ ПОРТ
upload_speed = 115200
monitor_speed = 250000
```

3. **Измени `upload_port` на твой порт:**

```ini
# macOS
upload_port = /dev/tty.usbserial-A9ALT7RR

# Linux
upload_port = /dev/ttyUSB0

# Windows
upload_port = COM3
```

---

### Шаг 6: Скомпилировать прошивку

**Вариант 1: Через VS Code (PlatformIO)**

```
1. Левая панель → PlatformIO иконка
2. Выбери окружение: [env:melzi]
3. Нажми "Build" (значок молотка)
```

Или через горячие клавиши:
```
Ctrl+Alt+B  (или Cmd+Shift+B на Mac)
```

**Вариант 2: Через терминал**

```bash
platformio run -e melzi
```

---

### Шаг 7: Загрузить прошивку в принтер

**Вариант 1: Через VS Code**

```
1. PlatformIO → Upload (стрелка →)
2. Или: Ctrl+Alt+U
```

**Вариант 2: Через терминал**

```bash
platformio run -e melzi --target upload
```

---

### Шаг 8: Проверить загрузку

Когда загрузка завершится, ты должен увидеть:

```
Uploading /Users/maksim/Downloads/Marlin-2.1.2.8/.pio/build/melzi/firmware.hex
avrdude: Device signature = 0x1e9705
avrdude: reading input file "/path/to/firmware.hex"
avrdude: input file read OK
avrdude: writing flash (262144 bytes):
avrdude: 1000 bytes written
[  1% complete]
...
avrdude: 262144 bytes of 262144 bytes written
avrdude: verifying ...
avrdude: 262144 bytes verified
avrdude: safemode: Fuses OK

avrdude done. Thank you.
```

✅ **Готово! Прошивка загружена!**

---

## 🔧 Если возникли проблемы

### ❌ "Port not found"

```bash
# Проверь, есть ли порт
ls /dev/tty*

# Если ничего не видишь - проверь:
# 1. USB кабель подключен?
# 2. Принтер включен?
# 3. Нужны ли драйверы?
```

### ❌ "Device not responding"

```bash
# Проверь скорость передачи в platformio.ini
# Для Melzi должно быть:
upload_speed = 115200
```

### ❌ "Avrdude: stk500_recv timeout"

```
1. Отключи USB
2. Подожди 3 секунды
3. Подключи обратно
4. Попробуй загрузку еще раз
```

### ❌ "Wrong signature"

```
Значит либо:
- Неправильная плата выбрана в platformio.ini
- Неправильный порт
- Проблемы с USB кабелем
```

---

## 📡 Тестирование после загрузки

### 1️⃣ Открыть Serial Monitor

```bash
# Через VS Code PlatformIO
# Нажми иконку "Serial Monitor"

# Или через терминал
screen /dev/tty.usbserial-A9ALT7RR 250000

# Для выхода: Ctrl+A, затем Ctrl+D
```

### 2️⃣ Отправить G-код команду

```
# Ты должен увидеть ответ от принтера:

> M105
< T:25.00 /0.00 B:25.00 /0.00 @:0
< ok

> G28
< X:0.00 Y:0.00 Z:0.00 E:0.00 Count X:0 Y:0 Z:0
< ok
```

### 3️⃣ Проверить температуру

```
> M104 S200    # Нагреть сопло на 200°C
< ok

> M109 S200    # Нагреть и ждать
< T:25/200 B:30/0 @:255    # Нагревается...
< T:50/200 B:30/0 @:255
< T:100/200 B:30/0 @:255
< T:200/200 B:30/0 @:0      # Достигла!
< ok
```

---

## 🎯 Полный цикл (быстро)

```bash
# 1. Перейди в папку
cd /Users/maksim/Downloads/Marlin-2.1.2.8

# 2. Скомпилируй
platformio run -e melzi

# 3. Загрузи
platformio run -e melzi --target upload

# 4. Проверь в Serial Monitor
platformio device monitor -e melzi -b 250000
```

---

## ✅ Чек-лист перед загрузкой

- [ ] USB кабель подключен к принтеру
- [ ] Принтер включен
- [ ] Порт правильный в platformio.ini
- [ ] PlatformIO установлен
- [ ] Configuration.h подходит для твоей платы
- [ ] Проверил: `ls /dev/tty*` или `Get-WmiObject Win32_SerialPort`

---

## 📊 Параметры для разных плат

### Melzi v2.0 (ATmega1284P) - ТВОЯ ПЛАТА ✅

```ini
[env:melzi]
platform = atmelavr
board = melzi
board_build.f_cpu = 16000000L
framework = arduino
upload_protocol = serial
upload_speed = 115200
monitor_speed = 250000
```

### Если у тебя другая плата:

```ini
# Melzi Optimized
[env:melzi_optiboot]
platform = atmelavr
board = melzi
framework = arduino
upload_protocol = serial
upload_speed = 115200

# MK4duo (если нужно)
[env:rambo]
platform = atmelavr
board = rambo
framework = arduino
upload_protocol = wiring
upload_speed = 115200

# Более новые платы
[env:mega2560]
platform = atmelavr
board = megaatmega2560
framework = arduino
upload_protocol = wiring
upload_speed = 115200
```

---

## 🔐 Меры предосторожности

⚠️ **Перед загрузкой:**
1. ✅ Убедись что Configuration.h правильный
2. ✅ Отключи нагреватели (M104 S0)
3. ✅ Убедись что никакой механизм не движется
4. ✅ Имей под рукой старую прошивку (на случай отката)

⚠️ **Если что-то пошло не так:**
1. Отключи питание принтера
2. Попробуй загрузку еще раз
3. Убедись что порт правильный
4. Проверь скорость передачи

---

## 🎓 Что происходит при загрузке

```
1. PlatformIO компилирует Marlin в машинный код
   └─ Входные файлы: Marlin.ino + Configuration.h
   └─ Выходной файл: firmware.hex

2. avrdude записывает firmware.hex в EEPROM платы
   └─ Протокол: Serial (STK500)
   └─ Скорость: 115200 бод
   └─ Плата: ATmega1284P (Melzi)

3. Плата перезагружается
   └─ Запускается bootloader
   └─ Запускается новая прошивка Marlin

4. Принтер готов!
   └─ Слушает Serial порт
   └─ Готов получать G-код команды
```

---

## 💾 Сохранить текущую прошивку (backup)

Перед загрузкой новой, сохрани старую:

```bash
# Через avrdude
avrdude -p atmega1284p -c stk500 -P /dev/tty.usbserial-A9ALT7RR \
  -b 115200 -U flash:r:firmware_backup.hex:i

# Через platformio
platformio run -e melzi --target savefirmware
```

---

## 🔄 Откат на старую прошивку

Если что-то пошло не так:

```bash
# 1. Восстанови старый файл firmware_backup.hex
# 2. Загрузи его обратно
avrdude -p atmega1284p -c stk500 -P /dev/tty.usbserial-A9ALT7RR \
  -b 115200 -U flash:w:firmware_backup.hex:i
```

---

## ✨ После успешной загрузки

Принтер готов к работе! Теперь можешь:

✅ Использовать локальный экран
```bash
python3 screen_interface.py
```

✅ Использовать Web API
```bash
python3 printer_interface.py
```

✅ Отправлять G-код команды напрямую
```bash
screen /dev/tty.usbserial-A9ALT7RR 250000
```

---

**Готов загружать! 🚀**

Следуй инструкциям выше и всё будет работать.

Если возникнут проблемы - смотри раздел "Если возникли проблемы".
