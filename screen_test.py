#!/usr/bin/env python3
"""
🖥️ ПРОСТОЙ ТЕСТ ЭКРАНА И КНОПОК
Минималистичный интерфейс для Melzi v2.0
"""

import sys
import threading
import time
from enum import Enum
from dataclasses import dataclass


class ButtonType(Enum):
    """Типы кнопок"""
    UP = 1
    DOWN = 2
    LEFT = 3
    RIGHT = 4
    SELECT = 5
    BACK = 6


@dataclass
class PrinterState:
    """Состояние принтера"""
    temp_nozzle: float = 25.0
    temp_bed: float = 25.0
    target_nozzle: float = 0.0
    target_bed: float = 0.0
    x: float = 0.0
    y: float = 0.0
    z: float = 0.0
    is_printing: bool = False
    print_progress: int = 0


class SimpleScreen:
    """Простой интерфейс экрана"""
    
    def __init__(self):
        self.state = PrinterState()
        self.menu_index = 0
        self.menus = [
            "🏠 ГЛАВНОЕ МЕНЮ",
            "🌡️ ТЕМПЕРАТУРА",
            "↔️ ДВИЖЕНИЕ",
            "📁 SD КАРТА",
            "⚙️ НАСТРОЙКИ",
        ]
        self.running = True
        
    def render(self):
        """Показать интерфейс на экране"""
        self.clear()
        
        if self.menu_index == 0:
            self.show_main()
        elif self.menu_index == 1:
            self.show_temperature()
        elif self.menu_index == 2:
            self.show_movement()
        elif self.menu_index == 3:
            self.show_sd_card()
        elif self.menu_index == 4:
            self.show_settings()
    
    def clear(self):
        """Очистить экран"""
        print("\033[2J\033[H", end="")  # ANSI escape codes
    
    def show_main(self):
        """Главный экран"""
        print("╔════════════════════════════════╗")
        print("║   PRUSA i3 MELZI v2.0          ║")
        print("╚════════════════════════════════╝")
        print()
        print(f" 🌡️  Сопло: {self.state.temp_nozzle:.0f}°C → {self.state.target_nozzle:.0f}°C")
        print(f" 🛏️  Стол: {self.state.temp_bed:.0f}°C → {self.state.target_bed:.0f}°C")
        print()
        print(f" 📍 X:{self.state.x:6.1f}  Y:{self.state.y:6.1f}  Z:{self.state.z:6.1f}")
        print()
        if self.state.is_printing:
            print(f" 🖨️  ПЕЧАТЬ: {self.state.print_progress}%")
        else:
            print(f" ⏹️  В РЕЖИМЕ ОЖИДАНИЯ")
        print()
        self.show_menu()
    
    def show_temperature(self):
        """Меню температуры"""
        print("╔════════════════════════════════╗")
        print("║     🌡️ УПРАВЛЕНИЕ ТЕМПЕРАТУРОЙ ║")
        print("╚════════════════════════════════╝")
        print()
        print(f"  Сопло: {self.state.temp_nozzle:.1f}°C → {self.state.target_nozzle:.0f}°C")
        print(f"  Стол:  {self.state.temp_bed:.1f}°C → {self.state.target_bed:.0f}°C")
        print()
        print("  Быстрые предустановки:")
        print("  [1] PLA   (200°C / 60°C)")
        print("  [2] ABS   (235°C / 100°C)")
        print("  [3] PETG  (225°C / 80°C)")
        print("  [4] ХОЛОДНО (охлаждение)")
        print()
        self.show_menu()
    
    def show_movement(self):
        """Меню движения"""
        print("╔════════════════════════════════╗")
        print("║     ↔️ РУЧНОЕ ДВИЖЕНИЕ         ║")
        print("╚════════════════════════════════╝")
        print()
        print(f"  Позиция: X={self.state.x:.1f}  Y={self.state.y:.1f}  Z={self.state.z:.1f}")
        print()
        print("  Команды:")
        print("  [H] - Нулевая позиция (HOME)")
        print("  [↑] - Y вперед    [↓] - Y назад")
        print("  [←] - X влево     [→] - X вправо")
        print("  [W] - Z выше      [S] - Z ниже")
        print()
        self.show_menu()
    
    def show_sd_card(self):
        """Меню SD карты"""
        print("╔════════════════════════════════╗")
        print("║     📁 SD КАРТА И ПЕЧАТЬ      ║")
        print("╚════════════════════════════════╝")
        print()
        print("  Файлы на SD карте:")
        print("  [ ] benchy.gcode      (2.3 MB)")
        print("  [ ] calibration.gcode (1.1 MB)")
        print("  [ ] test.gcode        (0.5 MB)")
        print()
        print("  Действия:")
        print("  [P] - Печать выбранного файла")
        print("  [D] - Удалить")
        print()
        self.show_menu()
    
    def show_settings(self):
        """Меню настроек"""
        print("╔════════════════════════════════╗")
        print("║     ⚙️ НАСТРОЙКИ              ║")
        print("╚════════════════════════════════╝")
        print()
        print("  Система:")
        print("  • Марлин 2.1.2.8")
        print("  • Плата: Melzi v2.0 (ATmega1284P)")
        print("  • Мотор: A4988 1/16 микрошаги")
        print()
        print("  Калибровка:")
        print("  [1] Нулевая позиция (HOME)")
        print("  [2] Автокалибровка высоты")
        print()
        self.show_menu()
    
    def show_menu(self):
        """Показать меню выбора"""
        print("─" * 32)
        for i, menu in enumerate(self.menus):
            prefix = "► " if i == self.menu_index else "  "
            print(f"{prefix}{menu}")
        print()
        print("  [↑/↓] Выбор   [→] Вход   [←] Назад")
    
    def on_button(self, button: ButtonType):
        """Обработать нажатие кнопки"""
        if button == ButtonType.UP:
            self.menu_index = (self.menu_index - 1) % len(self.menus)
        elif button == ButtonType.DOWN:
            self.menu_index = (self.menu_index + 1) % len(self.menus)
        elif button == ButtonType.LEFT:
            self.menu_index = 0
        elif button == ButtonType.SELECT:
            self.handle_menu_select()
        
        self.render()
    
    def handle_menu_select(self):
        """Обработать выбор в меню"""
        if self.menu_index == 1:  # Температура
            self.state.target_nozzle = 200
            self.state.target_bed = 60
        elif self.menu_index == 2:  # Движение
            self.state.x = 0
            self.state.y = 0
            self.state.z = 0
        
        self.render()
    
    def simulate_temperature(self):
        """Симулировать изменение температуры"""
        while self.running:
            # Нагрев
            if self.state.target_nozzle > self.state.temp_nozzle:
                self.state.temp_nozzle += min(2.0, self.state.target_nozzle - self.state.temp_nozzle)
            # Охлаждение
            elif self.state.target_nozzle < self.state.temp_nozzle:
                self.state.temp_nozzle -= 1.0
            
            # То же самое для стола
            if self.state.target_bed > self.state.temp_bed:
                self.state.temp_bed += min(1.0, self.state.target_bed - self.state.temp_bed)
            elif self.state.target_bed < self.state.temp_bed:
                self.state.temp_bed -= 0.5
            
            # Симуляция печати
            if self.state.is_printing:
                self.state.print_progress = min(100, self.state.print_progress + 1)
                if self.state.print_progress >= 100:
                    self.state.is_printing = False
                    self.state.print_progress = 0
            
            time.sleep(0.5)
    
    def run_interactive(self):
        """Интерактивный режим"""
        print("\n" * 100)  # Очистить экран
        self.render()
        
        # Запустить симуляцию в отдельном потоке
        sim_thread = threading.Thread(target=self.simulate_temperature, daemon=True)
        sim_thread.start()
        
        print("\n" + "=" * 32)
        print("УПРАВЛЕНИЕ ЭКРАНОМ:")
        print("=" * 32)
        print("Введи команду и нажми Enter:")
        print("  u - UP (вверх)")
        print("  d - DOWN (вниз)")
        print("  l - LEFT (влево)")
        print("  r - RIGHT (вправо)")
        print("  s - SELECT (выбрать)")
        print("  1 - Включить печать")
        print("  2 - Пауза печати")
        print("  q - Выход")
        print("=" * 32 + "\n")
        
        while self.running:
            try:
                cmd = input(">>> ").lower().strip()
                
                if cmd == 'u':
                    self.on_button(ButtonType.UP)
                elif cmd == 'd':
                    self.on_button(ButtonType.DOWN)
                elif cmd == 'l':
                    self.on_button(ButtonType.LEFT)
                elif cmd == 'r':
                    self.on_button(ButtonType.RIGHT)
                elif cmd == 's':
                    self.on_button(ButtonType.SELECT)
                elif cmd == '1':
                    self.state.is_printing = True
                    self.state.print_progress = 0
                    self.state.target_nozzle = 200
                    self.state.target_bed = 60
                    self.render()
                elif cmd == '2':
                    self.state.is_printing = False
                    self.render()
                elif cmd == 'q':
                    self.running = False
                    print("\nВыход из программы. До встречи! 👋")
                else:
                    print("Неверная команда. Попробуй еще раз.")
            
            except KeyboardInterrupt:
                self.running = False
                print("\n\nПрограмма остановлена. До встречи! 👋")


def main():
    """Главная функция"""
    print("\n")
    print("╔═══════════════════════════════════════╗")
    print("║  🖥️ ПРОСТОЙ ИНТЕРФЕЙС ЭКРАНА       ║")
    print("║    Melzi v2.0 - Prusa i3             ║")
    print("╚═══════════════════════════════════════╝")
    print("\n")
    
    screen = SimpleScreen()
    screen.run_interactive()


if __name__ == '__main__':
    main()
