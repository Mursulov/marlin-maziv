#!/usr/bin/env python3
"""
screen_interface.py
Управление локальным экраном и кнопками принтера.
"""

from __future__ import annotations

import threading
import time
from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Callable, Dict, List, Optional


# ---------------------------------------------------------------------------
# Состояния принтера
# ---------------------------------------------------------------------------

class PrinterState(Enum):
    IDLE       = auto()
    HOMING     = auto()
    HEATING    = auto()
    PRINTING   = auto()
    PAUSED     = auto()
    COOLING    = auto()
    ERROR      = auto()
    CALIBRATING = auto()


class ButtonState(Enum):
    PRESSED  = auto()
    RELEASED = auto()


# ---------------------------------------------------------------------------
# Статус принтера (единый объект данных)
# ---------------------------------------------------------------------------

@dataclass
class PrinterStatus:
    state: PrinterState = PrinterState.IDLE

    extruder_temp:   float = 0.0
    extruder_target: float = 0.0
    bed_temp:        float = 0.0
    bed_target:      float = 0.0

    position_x: float = 0.0
    position_y: float = 0.0
    position_z: float = 0.0

    print_progress: int  = 0
    print_file:     str  = ""
    print_time:     int  = 0   # секунды
    is_printing:    bool = False
    is_homed:       bool = False

    error_message:  str  = ""


# ---------------------------------------------------------------------------
# Настройки температур по материалам
# ---------------------------------------------------------------------------

@dataclass
class TempSettings:
    pla_extruder:  int = 200
    pla_bed:       int = 60
    abs_extruder:  int = 235
    abs_bed:       int = 100
    petg_extruder: int = 240
    petg_bed:      int = 85


# ---------------------------------------------------------------------------
# Кнопки
# ---------------------------------------------------------------------------

class ButtonHandler:
    def __init__(self):
        self._callbacks: Dict[str, Dict[ButtonState, List[Callable]]] = {}
        self._pressed: Dict[str, bool] = {}

    def on_button(self, name: str, state: ButtonState, callback: Callable) -> None:
        self._callbacks.setdefault(name, {}).setdefault(state, []).append(callback)

    def press_button(self, name: str) -> None:
        self._pressed[name] = True
        for cb in self._callbacks.get(name, {}).get(ButtonState.PRESSED, []):
            cb()

    def release_button(self, name: str) -> None:
        self._pressed[name] = False
        for cb in self._callbacks.get(name, {}).get(ButtonState.RELEASED, []):
            cb()

    def is_pressed(self, name: str) -> bool:
        return self._pressed.get(name, False)


# ---------------------------------------------------------------------------
# Меню
# ---------------------------------------------------------------------------

@dataclass
class MenuItem:
    name:    str
    action:  Optional[Callable] = None
    submenu: Optional[List["MenuItem"]] = None


class MenuSystem:
    def __init__(self):
        self.selected_index = 0
        self._menu: List[MenuItem] = [
            MenuItem("Print"),
            MenuItem("Preheat"),
            MenuItem("Move"),
            MenuItem("Home"),
            MenuItem("Settings"),
        ]

    def get_current_menu(self) -> List[MenuItem]:
        return self._menu

    def get_selected_option(self) -> Optional[MenuItem]:
        if 0 <= self.selected_index < len(self._menu):
            return self._menu[self.selected_index]
        return None

    def move_selection_up(self) -> None:
        self.selected_index = max(0, self.selected_index - 1)

    def move_selection_down(self) -> None:
        self.selected_index = min(len(self._menu) - 1, self.selected_index + 1)


# ---------------------------------------------------------------------------
# Основной контроллер экрана
# ---------------------------------------------------------------------------

class PrinterScreenController:
    """
    Контроллер локального экрана принтера.
    Управляет состоянием, кнопками и меню.
    На Melzi без физического дисплея работает как state-машина
    которую опрашивает веб-интерфейс через /api/screen/status.
    """

    def __init__(self):
        self.status       = PrinterStatus()
        self.temp_settings = TempSettings()
        self.button_handler = ButtonHandler()
        self.menu_system  = MenuSystem()

        self._running  = False
        self._thread:  Optional[threading.Thread] = None
        self._lock     = threading.Lock()

    # ------------------------------------------------------------------
    # Жизненный цикл
    # ------------------------------------------------------------------

    def start(self) -> None:
        self._running = True
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._running = False
        if self._thread:
            self._thread.join(timeout=2)

    def _loop(self) -> None:
        """Фоновый цикл — можно расширить для физического дисплея."""
        while self._running:
            time.sleep(0.5)

    # ------------------------------------------------------------------
    # Обновление статуса (вызывается из printer_interface)
    # ------------------------------------------------------------------

    def update_status(self, data: dict) -> None:
        with self._lock:
            if 'extruder_temp'   in data: self.status.extruder_temp   = float(data['extruder_temp'])
            if 'extruder_target' in data: self.status.extruder_target = float(data['extruder_target'])
            if 'bed_temp'        in data: self.status.bed_temp        = float(data['bed_temp'])
            if 'bed_target'      in data: self.status.bed_target      = float(data['bed_target'])
            if 'is_printing'     in data: self.status.is_printing     = bool(data['is_printing'])
            if 'print_progress'  in data: self.status.print_progress  = int(data['print_progress'])
            if 'print_file'      in data: self.status.print_file      = str(data['print_file'])
            if 'state'           in data:
                raw = data['state']
                # принимаем и строку и enum
                if isinstance(raw, PrinterState):
                    self.status.state = raw
                else:
                    _map = {
                        'ready':      PrinterState.IDLE,
                        'idle':       PrinterState.IDLE,
                        'homing':     PrinterState.HOMING,
                        'heating':    PrinterState.HEATING,
                        'preparing':  PrinterState.HEATING,
                        'printing':   PrinterState.PRINTING,
                        'paused':     PrinterState.PAUSED,
                        'calibrating':PrinterState.CALIBRATING,
                        'processing': PrinterState.HEATING,
                        'error':      PrinterState.ERROR,
                    }
                    self.status.state = _map.get(str(raw).lower(), PrinterState.IDLE)

    # ------------------------------------------------------------------
    # Действия
    # ------------------------------------------------------------------

    def home_all(self) -> None:
        self.status.state = PrinterState.HOMING
        self.status.position_x = 0.0
        self.status.position_y = 0.0
        self.status.position_z = 0.0
        self.status.is_homed = True
        self.status.state = PrinterState.IDLE

    def move_axis(self, axis: str, distance: float) -> None:
        axis = axis.upper()
        if axis == 'X': self.status.position_x += distance
        elif axis == 'Y': self.status.position_y += distance
        elif axis == 'Z': self.status.position_z += distance

    def set_target_temp(self, extruder: int = 0, bed: int = 0) -> None:
        self.status.extruder_target = extruder
        self.status.bed_target = bed

    def preheat_pla(self) -> None:
        self.set_target_temp(self.temp_settings.pla_extruder, self.temp_settings.pla_bed)
        self.status.state = PrinterState.HEATING

    def preheat_abs(self) -> None:
        self.set_target_temp(self.temp_settings.abs_extruder, self.temp_settings.abs_bed)
        self.status.state = PrinterState.HEATING

    def preheat_petg(self) -> None:
        self.set_target_temp(self.temp_settings.petg_extruder, self.temp_settings.petg_bed)
        self.status.state = PrinterState.HEATING

    def start_print(self, filename: str) -> None:
        self.status.print_file = filename
        self.status.is_printing = True
        self.status.print_progress = 0
        self.status.state = PrinterState.PRINTING

    def pause_print(self) -> None:
        self.status.state = PrinterState.PAUSED

    def resume_print(self) -> None:
        self.status.state = PrinterState.PRINTING

    def stop_print(self) -> None:
        self.status.is_printing = False
        self.status.print_progress = 0
        self.status.print_file = ""
        self.status.state = PrinterState.IDLE

    def show_error(self, message: str) -> None:
        self.status.error_message = message
        self.status.state = PrinterState.ERROR