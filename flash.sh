#!/bin/bash

# 🚀 ЗАГРУЗКА ПРОШИВКИ MARLIN В ПРИНТЕР
# Вспомогательный скрипт для быстрой компиляции и загрузки

set -e  # Выход при ошибке

echo "
╔════════════════════════════════════════════════════════════╗
║                                                            ║
║         🚀 ЗАГРУЗКА ПРОШИВКИ MARLIN                       ║
║                                                            ║
║    Компиляция и загрузка в принтер Prusa i3 Melzi         ║
║                                                            ║
╚════════════════════════════════════════════════════════════╝
"

# Определяем OS
OS_TYPE=$(uname -s)
echo "OS: $OS_TYPE"

# Активируем виртуальное окружение
echo ""
echo "📦 Активация виртуального окружения..."
source .venv/bin/activate
echo "✓ Виртуальное окружение активировано"

# Проверяем PlatformIO
echo ""
echo "🔧 Проверка PlatformIO..."
if ! command -v platformio &> /dev/null; then
    echo "✗ PlatformIO не найден"
    echo ""
    echo "Установи через:"
    echo "  pip install platformio"
    exit 1
fi
echo "✓ PlatformIO $(platformio --version)"

# Ищем Serial порты
echo ""
echo "🔌 Поиск подключенного принтера..."

PORTS=()
if [ "$OS_TYPE" = "Darwin" ]; then
    # macOS
    while IFS= read -r port; do
        [ -n "$port" ] && PORTS+=("$port")
    done < <(ls -1 /dev/tty.usbserial* 2>/dev/null || echo "")
elif [ "$OS_TYPE" = "Linux" ]; then
    # Linux
    while IFS= read -r port; do
        [ -n "$port" ] && PORTS+=("$port")
    done < <(ls -1 /dev/ttyUSB* 2>/dev/null || echo "")
fi

if [ ${#PORTS[@]} -eq 0 ]; then
    echo "✗ Принтер не найден!"
    echo ""
    echo "Проверь:"
    echo "  1. Подключен ли USB кабель?"
    echo "  2. Включен ли принтер?"
    echo "  3. Установлены ли драйверы?"
    exit 1
fi

echo "✓ Найдено ${#PORTS[@]} порт(ов):"
for i in "${!PORTS[@]}"; do
    echo "  $((i+1)). ${PORTS[$i]}"
done

# Выбираем порт
if [ ${#PORTS[@]} -eq 1 ]; then
    PORT="${PORTS[0]}"
    echo ""
    echo "✓ Автоматически выбран: $PORT"
else
    echo ""
    read -p "Выбери номер порта (1-${#PORTS[@]}): " choice
    choice=$((choice - 1))
    if [ $choice -lt 0 ] || [ $choice -ge ${#PORTS[@]} ]; then
        echo "✗ Неверный выбор"
        exit 1
    fi
    PORT="${PORTS[$choice]}"
    echo "✓ Выбран: $PORT"
fi

# Обновляем platformio.ini
echo ""
echo "⚙️  Обновление конфигурации..."
sed -i.bak "s|upload_port = .*|upload_port = $PORT|" platformio.ini
echo "✓ Порт обновлен: $PORT"

# Показываем предупреждение
echo ""
echo "╔════════════════════════════════════════════════════════════╗"
echo "║                                                            ║"
echo "║                     ⚠️  ВНИМАНИЕ!                        ║"
echo "║                                                            ║"
echo "║  Сейчас будет загружена прошивка в ваш принтер:          ║"
echo "║                                                            ║"
echo "║  Порт: $PORT"
echo "║  Плата: Melzi v2.0 (ATmega1284P)"
echo "║                                                            ║"
echo "║  УБЕДИТЕСЬ:                                               ║"
echo "║  ✓ USB кабель подключен                                  ║"
echo "║  ✓ Принтер включен                                       ║"
echo "║  ✓ НЕТ движений головки                                  ║"
echo "║  ✓ НЕТ нагрева                                           ║"
echo "║                                                            ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""
read -p "Продолжить? (y/n): " response

if [ "$response" != "y" ] && [ "$response" != "Y" ]; then
    echo "Отменено"
    exit 0
fi

# Компилируем
echo ""
echo "🔨 КОМПИЛЯЦИЯ ПРОШИВКИ..."
echo "   (это может занять 1-2 минуты)"
echo ""

platformio run -e melzi

if [ $? -ne 0 ]; then
    echo ""
    echo "✗ Компиляция не удалась"
    exit 1
fi

echo ""
echo "✓ Компиляция успешна"

# Загружаем
echo ""
echo "📤 ЗАГРУЗКА ПРОШИВКИ В ПРИНТЕР..."
echo "   (НЕ ОТКЛЮЧАЙ ПРИНТЕР!)"
echo ""

platformio run -e melzi --target upload

if [ $? -ne 0 ]; then
    echo ""
    echo "✗ Загрузка не удалась"
    exit 1
fi

echo ""
echo "✓ Загрузка успешна!"

# Завершение
echo ""
echo "════════════════════════════════════════════════════════════"
echo "🎉 ГОТОВО!"
echo "════════════════════════════════════════════════════════════"
echo ""
echo "Следующие шаги:"
echo ""
echo "1️⃣  ПРОВЕРЬ В SERIAL MONITOR:"
echo ""
echo "   screen $PORT 250000"
echo ""
echo "   (затем отправь команду: M105 и Enter)"
echo "   (выход: Ctrl+A, затем Ctrl+D)"
echo ""
echo "2️⃣  ИСПОЛЬЗУЙ ИНТЕРФЕЙСЫ:"
echo ""
echo "   Локальный экран:"
echo "   $ python3 screen_interface.py"
echo ""
echo "   Web API:"
echo "   $ python3 printer_interface.py"
echo "   Откройти: http://localhost:5000"
echo ""
echo "3️⃣  ГОТОВО К ПЕЧАТИ!"
echo ""
echo "════════════════════════════════════════════════════════════"
