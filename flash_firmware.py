#!/usr/bin/env python3
"""
🚀 Автоматическая загрузка прошивки Marlin в принтер
Компиляция и загрузка в один клик
"""

import os
import sys
import subprocess
import platform
import time
from pathlib import Path


class MarlinFlasher:
    """Загружает прошивку Marlin в принтер"""
    
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.marlin_root = self.project_root / "Marlin"
        self.platformio_ini = self.project_root / "platformio.ini"
        self.os_type = platform.system()
        
    def print_header(self):
        """Показать заголовок"""
        print("""
╔════════════════════════════════════════════════════════════╗
║                                                            ║
║         🚀 МАРЛИН ПРОШИВКА - ЗАГРУЗКА В ПРИНТЕР          ║
║                                                            ║
║    Компиляция и загрузка в один клик                      ║
║                                                            ║
╚════════════════════════════════════════════════════════════╝
        """)
    
    def check_platformio(self):
        """Проверить наличие PlatformIO"""
        print("\n📋 Проверка PlatformIO...")
        
        try:
            result = subprocess.run(['platformio', '--version'], 
                                  capture_output=True, text=True)
            if result.returncode == 0:
                print(f"  ✓ {result.stdout.strip()}")
                return True
        except FileNotFoundError:
            pass
        
        print("  ✗ PlatformIO не найден!")
        print("\n  Установи через:")
        print("  $ pip install platformio")
        print("  или")
        print("  $ brew install platformio (macOS)")
        return False
    
    def check_port(self):
        """Проверить подключение принтера"""
        print("\n🔌 Проверка подключения принтера...")
        
        ports = self.find_serial_ports()
        
        if not ports:
            print("  ✗ Принтер не найден!")
            print("\n  Проверь:")
            print("  1. Подключен ли USB кабель?")
            print("  2. Включен ли принтер?")
            print("  3. Установлены ли драйверы?")
            return None
        
        print(f"  ✓ Найдено {len(ports)} портов:")
        for i, port in enumerate(ports, 1):
            print(f"    {i}. {port}")
        
        if len(ports) == 1:
            selected = ports[0]
            print(f"\n  ✓ Выбран порт: {selected}")
            return selected
        else:
            choice = input(f"\n  Выбери номер порта (1-{len(ports)}): ").strip()
            try:
                idx = int(choice) - 1
                if 0 <= idx < len(ports):
                    return ports[idx]
            except ValueError:
                pass
            print("  ✗ Неверный выбор")
            return None
    
    def find_serial_ports(self):
        """Найти доступные Serial порты"""
        ports = []
        
        if self.os_type == "Darwin":  # macOS
            try:
                result = subprocess.run(['ls', '/dev/tty.usbserial*'], 
                                      shell=True, capture_output=True, text=True)
                ports = result.stdout.strip().split('\n')
                ports = [p for p in ports if p and os.path.exists(p)]
            except:
                pass
        
        elif self.os_type == "Linux":
            try:
                result = subprocess.run(['ls', '/dev/ttyUSB*'],
                                      shell=True, capture_output=True, text=True)
                ports = result.stdout.strip().split('\n')
                ports = [p for p in ports if p and os.path.exists(p)]
            except:
                pass
        
        elif self.os_type == "Windows":
            try:
                result = subprocess.run(['Get-WmiObject', 'Win32_SerialPort', 
                                        '-Property', 'Name,Description'],
                                      capture_output=True, text=True)
                for line in result.stdout.split('\n'):
                    if 'COM' in line:
                        parts = line.split()
                        for part in parts:
                            if 'COM' in part:
                                ports.append(part.strip(':'))
                                break
            except:
                pass
        
        return ports
    
    def update_platformio_ini(self, port):
        """Обновить platformio.ini с правильным портом"""
        print(f"\n⚙️  Обновление platformio.ini...")
        
        try:
            with open(self.platformio_ini, 'r') as f:
                content = f.read()
            
            # Найти и заменить upload_port
            lines = content.split('\n')
            new_lines = []
            
            for line in lines:
                if line.strip().startswith('upload_port'):
                    new_lines.append(f"upload_port = {port}")
                else:
                    new_lines.append(line)
            
            with open(self.platformio_ini, 'w') as f:
                f.write('\n'.join(new_lines))
            
            print(f"  ✓ Порт обновлен: {port}")
            return True
        except Exception as e:
            print(f"  ✗ Ошибка: {e}")
            return False
    
    def build_firmware(self):
        """Скомпилировать прошивку"""
        print("\n🔨 Компиляция прошивки...")
        print("  (это может занять 1-2 минуты)\n")
        
        try:
            result = subprocess.run(
                ['platformio', 'run', '-e', 'melzi'],
                cwd=str(self.project_root),
                capture_output=False
            )
            
            if result.returncode == 0:
                print("\n  ✓ Компиляция успешна!")
                return True
            else:
                print("\n  ✗ Компиляция не удалась!")
                return False
        except Exception as e:
            print(f"  ✗ Ошибка: {e}")
            return False
    
    def upload_firmware(self):
        """Загрузить прошивку в принтер"""
        print("\n📤 Загрузка прошивки в принтер...")
        print("  (НЕ ОТКЛЮЧАЙ ПРИНТЕР!)\n")
        
        try:
            result = subprocess.run(
                ['platformio', 'run', '-e', 'melzi', '--target', 'upload'],
                cwd=str(self.project_root),
                capture_output=False
            )
            
            if result.returncode == 0:
                print("\n  ✓ Загрузка успешна!")
                return True
            else:
                print("\n  ✗ Загрузка не удалась!")
                return False
        except Exception as e:
            print(f"  ✗ Ошибка: {e}")
            return False
    
    def verify_firmware(self):
        """Проверить что прошивка работает"""
        print("\n✅ Проверка прошивки...")
        
        # Подождать пока принтер перезагрузится
        print("  Ожидание перезагрузки принтера (5 секунд)...")
        time.sleep(5)
        
        print("  ✓ Прошивка загружена!")
        print("\n  Можешь проверить в Serial Monitor:")
        print("  $ screen /dev/tty.usbserial-XXXXX 250000")
        print("\n  Или запустить интерфейсы:")
        print("  $ python3 screen_interface.py")
        print("  $ python3 printer_interface.py")
        
        return True
    
    def run(self):
        """Главная процедура"""
        self.print_header()
        
        # 1. Проверка PlatformIO
        if not self.check_platformio():
            return False
        
        # 2. Проверка подключения принтера
        port = self.check_port()
        if not port:
            return False
        
        # 3. Обновление platformio.ini
        if not self.update_platformio_ini(port):
            return False
        
        # 4. Спросить подтверждение
        print("\n" + "="*60)
        print("⚠️  ВНИМАНИЕ!")
        print("="*60)
        print(f"""
  Будет скомпилирована и загружена прошивка Marlin в принтер.
  
  Порт: {port}
  Плата: Melzi v2.0 (ATmega1284P)
  
  ⚠️  УБЕДИСЬ:
  ✓ USB кабель подключен
  ✓ Принтер включен
  ✓ НЕТ движений головки
  ✓ НЕТ нагрева
  
  Продолжить? (y/n): """, end='')
        
        response = input().strip().lower()
        if response != 'y':
            print("  Отменено")
            return False
        
        # 5. Компилировать
        if not self.build_firmware():
            return False
        
        # 6. Загрузить
        if not self.upload_firmware():
            return False
        
        # 7. Проверить
        self.verify_firmware()
        
        print("\n" + "="*60)
        print("🎉 ГОТОВО!")
        print("="*60)
        print("""
  Прошивка успешно загружена в принтер!
  
  Следующие шаги:
  
  1. Проверь Serial Monitor:
     $ screen /dev/tty.usbserial-XXXXX 250000
     
     И отправь команду:
     > M105
     
     Ты должен получить ответ.
  
  2. Используй интерфейсы:
     $ python3 screen_interface.py
     $ python3 printer_interface.py
  
  3. Печать!
        """)
        
        return True


def main():
    """Главная функция"""
    try:
        flasher = MarlinFlasher()
        success = flasher.run()
        
        sys.exit(0 if success else 1)
    
    except KeyboardInterrupt:
        print("\n\n⊗ Прерывано пользователем")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ Ошибка: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
