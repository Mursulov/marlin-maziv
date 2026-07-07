#!/usr/bin/env python3
"""
✅ ПРОВЕРКА ГОТОВНОСТИ К ЗАГРУЗКЕ ПРОШИВКИ
Проверяет что всё необходимое установлено и настроено
"""

import os
import sys
import subprocess
import platform
from pathlib import Path


def print_header():
    """Заголовок"""
    print("""
╔════════════════════════════════════════════════════════════╗
║                                                            ║
║     ✅ ПРОВЕРКА ГОТОВНОСТИ К ЗАГРУЗКЕ ПРОШИВКИ            ║
║                                                            ║
╚════════════════════════════════════════════════════════════╝
    """)


def check_file_exists(path, description):
    """Проверить наличие файла"""
    exists = os.path.exists(path)
    status = "✓" if exists else "✗"
    size = ""
    
    if exists:
        try:
            size_bytes = os.path.getsize(path)
            if size_bytes > 1024 * 1024:
                size = f" ({size_bytes / 1024 / 1024:.1f} MB)"
            elif size_bytes > 1024:
                size = f" ({size_bytes / 1024:.1f} KB)"
            else:
                size = f" ({size_bytes} B)"
        except:
            pass
    
    print(f"  {status} {description}: {path}{size}")
    return exists


def check_python_module(module_name, display_name=None):
    """Проверить Python модуль"""
    if display_name is None:
        display_name = module_name
    
    try:
        __import__(module_name)
        print(f"  ✓ Python модуль: {display_name}")
        return True
    except ImportError:
        print(f"  ✗ Python модуль: {display_name} (не установлен)")
        return False


def check_executable(cmd, description):
    """Проверить наличие программы"""
    try:
        result = subprocess.run([cmd, '--version'], 
                              capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            version = result.stdout.strip().split('\n')[0]
            print(f"  ✓ {description}: {version}")
            return True
    except:
        pass
    
    print(f"  ✗ {description}: не найдена")
    return False


def check_platformio_venv():
    """Проверить PlatformIO в виртуальном окружении"""
    venv_path = Path(__file__).parent / ".venv" / "bin" / "platformio"
    
    if venv_path.exists():
        print(f"  ✓ PlatformIO в виртуальном окружении")
        return True
    else:
        print(f"  ✗ PlatformIO в виртуальном окружении")
        return False


def check_serial_ports():
    """Проверить доступные Serial порты"""
    os_type = platform.system()
    ports = []
    
    if os_type == "Darwin":  # macOS
        try:
            result = subprocess.run(['ls', '/dev/tty.usbserial*'], 
                                  shell=True, capture_output=True, text=True)
            ports = result.stdout.strip().split('\n')
            ports = [p for p in ports if p and os.path.exists(p)]
        except:
            pass
    elif os_type == "Linux":
        try:
            result = subprocess.run(['ls', '/dev/ttyUSB*'],
                                  shell=True, capture_output=True, text=True)
            ports = result.stdout.strip().split('\n')
            ports = [p for p in ports if p and os.path.exists(p)]
        except:
            pass
    
    if ports:
        print(f"  ✓ Serial порты найдены ({len(ports)}):")
        for port in ports:
            print(f"      - {port}")
        return True
    else:
        print(f"  ⚠ Serial порты: не найдены")
        print(f"      (подключи принтер по USB)")
        return False


def check_configuration():
    """Проверить Configuration.h"""
    config_path = Path(__file__).parent / "Marlin" / "Configuration.h"
    
    if not config_path.exists():
        print(f"  ✗ Configuration.h: не найден")
        return False
    
    try:
        with open(config_path, 'r') as f:
            content = f.read()
        
        checks = {
            "BOARD_MELZI": "Плата Melzi",
            "SERIAL_PORT 0": "Serial порт 0",
            "BAUDRATE 250000": "Скорость 250000",
            "EXTRUDERS 1": "1 экструдер",
        }
        
        all_ok = True
        for pattern, description in checks.items():
            if pattern in content:
                print(f"    ✓ {description}")
            else:
                print(f"    ✗ {description}")
                all_ok = False
        
        return all_ok
    except:
        print(f"  ✗ Configuration.h: ошибка чтения")
        return False


def check_platformio_ini():
    """Проверить platformio.ini"""
    ini_path = Path(__file__).parent / "platformio.ini"
    
    if not ini_path.exists():
        print(f"  ✗ platformio.ini: не найден")
        return False
    
    try:
        with open(ini_path, 'r') as f:
            content = f.read()
        
        if "[env:melzi]" in content:
            print(f"  ✓ platformio.ini: настроен для Melzi")
            return True
        else:
            print(f"  ✗ platformio.ini: нет конфигурации Melzi")
            return False
    except:
        print(f"  ✗ platformio.ini: ошибка чтения")
        return False


def main():
    """Главная функция"""
    print_header()
    
    results = {
        "files": [],
        "python": [],
        "system": [],
        "marlin": [],
        "ports": False
    }
    
    # 1. Проверка файлов
    print("📁 ФАЙЛЫ ЗАГРУЗКИ")
    print("─" * 60)
    results["files"].append(check_file_exists("flash_firmware.py", "Python скрипт"))
    results["files"].append(check_file_exists("flash.sh", "Bash скрипт"))
    results["files"].append(check_file_exists("FLASH_README.md", "Документация"))
    results["files"].append(check_file_exists("FLASH_QUICK.md", "Краткая версия"))
    
    # 2. Проверка Python модулей
    print("\n🐍 PYTHON МОДУЛИ")
    print("─" * 60)
    results["python"].append(check_python_module("serial", "pyserial"))
    results["python"].append(check_python_module("flask", "flask"))
    results["python"].append(check_python_module("requests", "requests"))
    
    # 3. Проверка системных программ
    print("\n🔧 СИСТЕМНЫЕ ПРОГРАММЫ")
    print("─" * 60)
    results["system"].append(check_executable("platformio", "PlatformIO (глобально)"))
    results["system"].append(check_platformio_venv())
    
    # 4. Проверка конфигурации Marlin
    print("\n⚙️  КОНФИГУРАЦИЯ MARLIN")
    print("─" * 60)
    print("  Configuration.h:")
    results["marlin"].append(check_configuration())
    print("  platformio.ini:")
    results["marlin"].append(check_platformio_ini())
    
    # 5. Проверка Serial портов
    print("\n🔌 SERIAL ПОРТЫ")
    print("─" * 60)
    results["ports"] = check_serial_ports()
    
    # 6. Итоговый результат
    print("\n" + "═" * 60)
    
    all_ok = (
        all(results["files"]) and
        all(results["python"]) and
        (results["system"][0] or results["system"][1]) and  # хотя бы один PlatformIO
        all(results["marlin"])
    )
    
    if all_ok:
        print("✅ ВСЁ ГОТОВО К ЗАГРУЗКЕ ПРОШИВКИ!")
        print("═" * 60)
        print()
        print("Запусти одну из команд:")
        print()
        print("  1. Python скрипт (любая ОС):")
        print("     $ python3 flash_firmware.py")
        print()
        print("  2. Bash скрипт (macOS/Linux):")
        print("     $ ./flash.sh")
        print()
        print("  3. Вручную:")
        print("     $ platformio run -e melzi --target upload")
        print()
        return 0
    else:
        print("⚠️  ТРЕБУЕТСЯ ПОДГОТОВКА")
        print("═" * 60)
        print()
        
        if not any(results["system"]):
            print("❌ PlatformIO не установлен!")
            print("   Установи: pip install platformio")
            print()
        
        if not all(results["python"]):
            print("❌ Не все Python модули установлены!")
            print("   Установи: pip install -r requirements.txt")
            print()
        
        if not results["ports"]:
            print("⚠️  Serial порты не найдены")
            print("   Подключи принтер по USB и попробуй еще раз")
            print()
        
        return 1


if __name__ == '__main__':
    sys.exit(main())
