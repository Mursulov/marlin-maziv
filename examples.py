#!/usr/bin/env python3
"""
Примеры использования Marlin Screen Interface
Расширенные сценарии и интеграция
"""

import time
import requests
from screen_interface import PrinterScreenController, PrinterState, ButtonState
import threading


# ===================== ПРИМЕР 1: ПРОСТОЕ УПРАВЛЕНИЕ =====================

def example_1_basic_control():
    """Пример 1: Базовое управление принтером"""
    print("\n" + "="*50)
    print("ПРИМЕР 1: Базовое управление")
    print("="*50)
    
    screen = PrinterScreenController()
    screen.start()
    
    try:
        # Шаг 1: Подвести оси
        print("1. Подвести оси в начало (Homing)...")
        screen.home_all()
        time.sleep(1)
        print(f"   Позиция: X={screen.status.position_x}, Y={screen.status.position_y}, Z={screen.status.position_z}")
        
        # Шаг 2: Нагреть для PLA
        print("2. Нагревание для PLA...")
        screen.preheat_pla()
        time.sleep(1)
        print(f"   Сопло: {screen.status.extruder_target}°C, Стол: {screen.status.bed_target}°C")
        
        # Шаг 3: Движение
        print("3. Движение по осям...")
        screen.move_axis('X', 50)
        print(f"   Новая позиция X: {screen.status.position_x}")
        
        screen.move_axis('Z', 10)
        print(f"   Новая позиция Z: {screen.status.position_z}")
        
        # Шаг 4: Печать
        print("4. Запуск печати...")
        screen.start_print("example_part.gcode")
        print(f"   Файл: {screen.status.print_file}")
        print(f"   Статус: {screen.status.state.name}")
        
        time.sleep(1)
        
    finally:
        screen.stop()
        print("✓ Готово!")


# ===================== ПРИМЕР 2: ОБРАБОТКА КНОПОК =====================

def example_2_button_handling():
    """Пример 2: Обработка нажатий кнопок"""
    print("\n" + "="*50)
    print("ПРИМЕР 2: Обработка кнопок")
    print("="*50)
    
    screen = PrinterScreenController()
    screen.start()
    
    # Счётчик нажатий
    button_presses = {'UP': 0, 'DOWN': 0, 'SELECT': 0}
    
    # Обработчики
    def on_up():
        button_presses['UP'] += 1
        screen.menu_system.move_selection_up()
        print(f"   UP нажата! (всего {button_presses['UP']})")
    
    def on_down():
        button_presses['DOWN'] += 1
        screen.menu_system.move_selection_down()
        print(f"   DOWN нажата! (всего {button_presses['DOWN']})")
    
    def on_select():
        button_presses['SELECT'] += 1
        option = screen.menu_system.get_selected_option()
        print(f"   SELECT нажата! Выбрано: {option.name if option else 'N/A'}")
    
    screen.button_handler.on_button('UP', ButtonState.PRESSED, on_up)
    screen.button_handler.on_button('DOWN', ButtonState.PRESSED, on_down)
    screen.button_handler.on_button('SELECT', ButtonState.PRESSED, on_select)
    
    try:
        print("1. Симулирование нажатий кнопок...")
        
        for i in range(3):
            # Нажать DOWN
            screen.button_handler.press_button('DOWN')
            time.sleep(0.05)
            screen.button_handler.release_button('DOWN')
            time.sleep(0.2)
        
        # Нажать SELECT
        screen.button_handler.press_button('SELECT')
        time.sleep(0.05)
        screen.button_handler.release_button('SELECT')
        time.sleep(0.2)
        
        print(f"\n2. Статистика:")
        print(f"   UP нажата: {button_presses['UP']} раз")
        print(f"   DOWN нажата: {button_presses['DOWN']} раз")
        print(f"   SELECT нажата: {button_presses['SELECT']} раз")
        print(f"   Выбранный пункт: {screen.menu_system.selected_index}")
        
    finally:
        screen.stop()
        print("✓ Готово!")


# ===================== ПРИМЕР 3: ПРОВЕРКА ТЕМПЕРАТУРЫ =====================

def example_3_temperature_monitoring():
    """Пример 3: Мониторинг температуры"""
    print("\n" + "="*50)
    print("ПРИМЕР 3: Мониторинг температуры")
    print("="*50)
    
    screen = PrinterScreenController()
    screen.start()
    
    try:
        print("1. Установка целевых температур...")
        screen.set_target_temp(extruder=210, bed=70)
        print(f"   Целевая температура сопла: {screen.status.extruder_target}°C")
        print(f"   Целевая температура стола: {screen.status.bed_target}°C")
        
        print("\n2. Симуляция нагрева...")
        for i in range(5):
            # Приблизить текущую температуру к целевой
            screen.status.extruder_temp += (screen.status.extruder_target - screen.status.extruder_temp) * 0.3
            screen.status.bed_temp += (screen.status.bed_target - screen.status.bed_temp) * 0.2
            
            print(f"   [{i+1}] Сопло: {screen.status.extruder_temp:6.1f}°C → {screen.status.extruder_target:5.0f}°C | " +
                  f"Стол: {screen.status.bed_temp:5.1f}°C → {screen.status.bed_target:5.0f}°C")
            
            time.sleep(0.5)
        
        print("\n3. Материалы и их температуры:")
        print(f"   PLA: сопло {screen.temp_settings.pla_extruder}°C, стол {screen.temp_settings.pla_bed}°C")
        print(f"   ABS: сопло {screen.temp_settings.abs_extruder}°C, стол {screen.temp_settings.abs_bed}°C")
        print(f"   PETG: сопло {screen.temp_settings.petg_extruder}°C, стол {screen.temp_settings.petg_bed}°C")
        
    finally:
        screen.stop()
        print("✓ Готово!")


# ===================== ПРИМЕР 4: WEB API =====================

def example_4_web_api():
    """Пример 4: Использование Web API"""
    print("\n" + "="*50)
    print("ПРИМЕР 4: Web API")
    print("="*50)
    
    BASE_URL = "http://localhost:5000"
    
    try:
        print("1. Получение статуса...")
        response = requests.get(f"{BASE_URL}/api/screen/status")
        if response.status_code == 200:
            status = response.json()
            print(f"   ✓ Статус: {status['state']}")
            print(f"   ✓ Сопло: {status['extruder_temp']}°C")
            print(f"   ✓ Печать: {status['print_progress']}%")
        else:
            print(f"   ✗ Ошибка: {response.status_code}")
            print("   (Убедитесь, что printer_interface.py запущен)")
            return
        
        print("\n2. Нагрев PLA...")
        response = requests.post(
            f"{BASE_URL}/api/screen/preheat",
            json={"material": "pla"}
        )
        if response.status_code == 200:
            print(f"   ✓ {response.json()['material'].upper()} режим активирован")
        else:
            print(f"   ✗ Ошибка: {response.status_code}")
        
        print("\n3. Движение на 10mm по X...")
        response = requests.post(
            f"{BASE_URL}/api/screen/move",
            json={"axis": "x", "distance": 10}
        )
        if response.status_code == 200:
            data = response.json()
            print(f"   ✓ {data['axis']}{data['distance']:+.1f}mm")
        
        print("\n4. Начало печати...")
        response = requests.post(
            f"{BASE_URL}/api/screen/print",
            json={"action": "start", "filename": "test.gcode"}
        )
        if response.status_code == 200:
            print(f"   ✓ Печать началась")
        
        print("\n5. Отправка G-кода...")
        response = requests.post(
            f"{BASE_URL}/api/command",
            json={"command": "M104 S200"}
        )
        if response.status_code == 200:
            print(f"   ✓ Команда отправлена: M104 S200")
            
    except requests.exceptions.ConnectionError:
        print("✗ Не удалось подключиться к серверу!")
        print("Запустите: python3 printer_interface.py")


# ===================== ПРИМЕР 5: ПОЛНЫЙ ЦИКЛ ПЕЧАТИ =====================

def example_5_full_print_cycle():
    """Пример 5: Полный цикл печати от начала до конца"""
    print("\n" + "="*50)
    print("ПРИМЕР 5: Полный цикл печати")
    print("="*50)
    
    screen = PrinterScreenController()
    screen.start()
    
    try:
        # Фаза 1: Подготовка
        print("\n[1/4] ПОДГОТОВКА")
        print("   - Подвести оси в начало...")
        screen.home_all()
        time.sleep(0.5)
        
        # Фаза 2: Нагрев
        print("\n[2/4] НАГРЕВ")
        print("   - Нагреть принтер для PLA...")
        screen.preheat_pla()
        
        # Симулировать нагрев
        for i in range(5):
            screen.status.extruder_temp += 40
            screen.status.bed_temp += 12
            print(f"      Сопло: {screen.status.extruder_temp:5.0f}°C | Стол: {screen.status.bed_temp:5.0f}°C")
            time.sleep(0.3)
        
        # Фаза 3: Печать
        print("\n[3/4] ПЕЧАТЬ")
        screen.start_print("benchy.gcode")
        
        for progress in [0, 25, 50, 75, 100]:
            screen.status.print_progress = progress
            screen.status.print_time = progress * 3  # 5 минут на 100%
            
            time_str = f"{screen.status.print_time//60}:{screen.status.print_time%60:02d}"
            print(f"      Прогресс: {progress:3d}% | Время: {time_str} | " +
                  f"Сопло: {screen.status.extruder_temp:5.0f}°C | Стол: {screen.status.bed_temp:5.0f}°C")
            time.sleep(0.3)
        
        # Фаза 4: Охлаждение
        print("\n[4/4] ОХЛАЖДЕНИЕ")
        screen.stop_print()
        
        for i in range(5):
            screen.status.extruder_temp -= 35
            screen.status.bed_temp -= 10
            print(f"      Сопло: {screen.status.extruder_temp:5.0f}°C | Стол: {screen.status.bed_temp:5.0f}°C")
            time.sleep(0.3)
        
        print("\n✓ Печать завершена успешно!")
        print(f"   Статус: {screen.status.state.name}")
        
    finally:
        screen.stop()


# ===================== ПРИМЕР 6: МНОГОПОТОЧНОСТЬ =====================

def example_6_threading():
    """Пример 6: Использование многопоточности"""
    print("\n" + "="*50)
    print("ПРИМЕР 6: Многопоточность")
    print("="*50)
    
    screen = PrinterScreenController()
    screen.start()
    
    def temperature_monitor():
        """Поток мониторинга температуры"""
        print("   [Поток] Мониторинг температуры запущен")
        for i in range(5):
            print(f"   [Поток] Сопло: {screen.status.extruder_temp:.1f}°C")
            time.sleep(0.3)
        print("   [Поток] Мониторинг завершён")
    
    def print_controller():
        """Поток управления печатью"""
        print("   [Поток] Контроллер печати запущен")
        screen.start_print("test.gcode")
        for i in range(5):
            screen.status.print_progress = i * 20
            print(f"   [Поток] Прогресс печати: {screen.status.print_progress}%")
            time.sleep(0.3)
        screen.stop_print()
        print("   [Поток] Печать завершена")
    
    try:
        print("1. Запуск нескольких потоков...")
        
        t1 = threading.Thread(target=temperature_monitor, daemon=True)
        t2 = threading.Thread(target=print_controller, daemon=True)
        
        t1.start()
        t2.start()
        
        t1.join(timeout=5)
        t2.join(timeout=5)
        
        print("2. Все потоки завершены")
        
    finally:
        screen.stop()
        print("✓ Готово!")


# ===================== ПРИМЕР 7: ОШИБКИ И ИСКЛЮЧЕНИЯ =====================

def example_7_error_handling():
    """Пример 7: Обработка ошибок"""
    print("\n" + "="*50)
    print("ПРИМЕР 7: Обработка ошибок")
    print("="*50)
    
    screen = PrinterScreenController()
    screen.start()
    
    try:
        print("1. Нормальное состояние")
        print(f"   Состояние: {screen.status.state.name}")
        
        print("\n2. Создание ошибки")
        screen.show_error("Концевик Z не срабатывает!")
        print(f"   Состояние: {screen.status.state.name}")
        print(f"   Ошибка: {screen.status.error_message}")
        
        print("\n3. Проверка флагов безопасности")
        print(f"   Оси выставлены: {screen.status.is_homed}")
        print(f"   Печать активна: {screen.status.is_printing}")
        
        print("\n4. Исправление ошибки")
        screen.status.error_message = ""
        screen.status.state = PrinterState.IDLE
        print(f"   Новое состояние: {screen.status.state.name}")
        
    finally:
        screen.stop()
        print("✓ Готово!")


# ===================== ПРИМЕР 8: МЕНЮ НАВИГАЦИЯ =====================

def example_8_menu_navigation():
    """Пример 8: Навигация по меню"""
    print("\n" + "="*50)
    print("ПРИМЕР 8: Навигация по меню")
    print("="*50)
    
    screen = PrinterScreenController()
    screen.start()
    
    try:
        def print_menu_info():
            current_menu = screen.menu_system.get_current_menu()
            selected = screen.menu_system.get_selected_option()
            
            print(f"   Меню: {screen.menu_system.current_menu_type.name}")
            print(f"   Пункты: {len(current_menu)}")
            print(f"   Выбранный: #{screen.menu_system.selected_index} - {selected.name if selected else 'N/A'}")
        
        print("1. Главное меню")
        print_menu_info()
        
        print("\n2. Движение вниз (3 раза)")
        for i in range(3):
            screen.menu_system.move_selection_down()
            print(f"   [{i+1}] ", end="")
            print_menu_info()
        
        print("\n3. Движение вверх (2 раза)")
        for i in range(2):
            screen.menu_system.move_selection_up()
            print(f"   [{i+1}] ", end="")
            print_menu_info()
        
    finally:
        screen.stop()
        print("✓ Готово!")


# ===================== ГЛАВНОЕ МЕНЮ =====================

def main():
    """Главное меню примеров"""
    print("""
    ╔═══════════════════════════════════════════╗
    ║  Примеры использования Marlin Interface   ║
    ╚═══════════════════════════════════════════╝
    
    Примеры:
    1. Базовое управление
    2. Обработка кнопок
    3. Мониторинг температуры
    4. Web API
    5. Полный цикл печати
    6. Многопоточность
    7. Обработка ошибок
    8. Навигация по меню
    
    9. Все примеры подряд
    0. Выход
    """)
    
    examples = {
        '1': example_1_basic_control,
        '2': example_2_button_handling,
        '3': example_3_temperature_monitoring,
        '4': example_4_web_api,
        '5': example_5_full_print_cycle,
        '6': example_6_threading,
        '7': example_7_error_handling,
        '8': example_8_menu_navigation,
    }
    
    while True:
        choice = input("\nВыберите пример (0-9): ").strip()
        
        if choice == '0':
            print("До свидания!")
            break
        elif choice == '9':
            for example in examples.values():
                try:
                    example()
                    time.sleep(1)
                except KeyboardInterrupt:
                    print("\n⊗ Прерывано пользователем")
                    break
                except Exception as e:
                    print(f"\n✗ Ошибка: {e}")
        elif choice in examples:
            try:
                examples[choice]()
            except KeyboardInterrupt:
                print("\n⊗ Прерывано пользователем")
            except Exception as e:
                print(f"\n✗ Ошибка: {e}")
        else:
            print("✗ Неверный выбор")


if __name__ == '__main__':
    main()
