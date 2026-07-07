# ⚡ ЗАГРУЗКА ПРОШИВКИ - БЫСТРО

## 🚀 За 3 минуты в принтер!

### Шаг 1: Подключить принтер по USB
```bash
# macOS: должно быть /dev/tty.usbserial-XXXXX
ls /dev/tty*

# Linux: должно быть /dev/ttyUSB0
ls /dev/ttyUSB*

# Windows: COM3 или COM4 в диспетчере устройств
```

---

### Шаг 2: Запустить скрипт загрузки
```bash
cd /Users/maksim/Downloads/Marlin-2.1.2.8
python3 flash_firmware.py
```

**Скрипт сделает всё за тебя:**
1. ✅ Проверит наличие PlatformIO
2. ✅ Найдет подключенный принтер
3. ✅ Обновит конфигурацию
4. ✅ Скомпилирует прошивку
5. ✅ Загрузит в принтер
6. ✅ Проверит что работает

---

### Шаг 3: Проверить в Serial Monitor

```bash
# После успешной загрузки принтер перезагрузится
# Проверь что работает:

screen /dev/tty.usbserial-XXXXX 250000

# В терминале отправь:
M105
# Ты должен получить ответ типа:
# T:25.00 /0.00 B:25.00 /0.00 @:0

# Выход: Ctrl+A, затем Ctrl+D
```

---

## 📋 Требования

```bash
# Установи PlatformIO
pip install platformio

# Или через Homebrew (macOS)
brew install platformio
```

---

## ⚠️ ЭТО ВАЖНО

✅ **Перед загрузкой убедись:**
- [ ] USB кабель подключен
- [ ] Принтер включен
- [ ] Нет никаких движений головки
- [ ] Нагреватели не включены

✅ **Если что-то пошло не так:**
```bash
# 1. Отключи принтер от USB
# 2. Подожди 3 секунды
# 3. Подключи обратно
# 4. Запусти скрипт еще раз
python3 flash_firmware.py
```

---

## 🎯 Полная процедура (один раз)

```bash
# 1. Перейди в папку
cd /Users/maksim/Downloads/Marlin-2.1.2.8

# 2. Активируй виртуальное окружение
source .venv/bin/activate

# 3. Установи PlatformIO (если нет)
pip install platformio

# 4. Запусти загрузку
python3 flash_firmware.py

# 5. Следуй инструкциям в скрипте
```

---

## 📲 После успешной загрузки

```bash
# Используй интерфейсы для управления:

# 1. Локальный экран
python3 screen_interface.py

# 2. Web API
python3 printer_interface.py
# Откройти: http://localhost:5000

# 3. Прямые команды через Serial
screen /dev/tty.usbserial-XXXXX 250000
```

---

## 🔍 Диагностика

### Принтер не найден?
```bash
# Проверь что установлены драйверы
# macOS: обычно работает "из коробки"
# Linux: может потребоваться ch340 драйвер
# Windows: установи COM порт через диспетчер устройств
```

### Ошибка компиляции?
```bash
# Проверь что Configuration.h подходит для Melzi:
grep "MOTHERBOARD" Marlin/Configuration.h
# Должно быть: #define MOTHERBOARD BOARD_MELZI
```

### Загрузка зависает?
```bash
# 1. Нажми Ctrl+C
# 2. Отключи-подключи USB
# 3. Попробуй снова
```

---

## 🎓 Если хочешь вручную

```bash
# Компилировать
platformio run -e melzi

# Загружать
platformio run -e melzi --target upload

# Мониторить Serial
platformio device monitor -e melzi -b 250000
```

---

**ГОТОВО! 🎉**

Просто запусти: `python3 flash_firmware.py`

Для полной документации см. [FLASH_FIRMWARE.md](FLASH_FIRMWARE.md)
