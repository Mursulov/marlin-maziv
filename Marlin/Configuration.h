/**
 * Configuration.h
 * Marlin Firmware 2.1.x for Melzi v2.0 (ATmega1284P)
 * Sanguinololu-compatible board
 */

#pragma once

#define CONFIGURATION_H_VERSION 02010206

//============================= Board Selection ==============================

#define MOTHERBOARD BOARD_MELZI

#define STRING_CONFIG_H_AUTHOR "(Melzi v2.0, SL42STH40-1684A)"
#define CUSTOM_MACHINE_NAME "Prusa i3 Melzi"

//============================= Pin Remapping =================================
// NOTE: If your board has heaters swapped (extruder heating bed instead of bed)
// uncomment these lines to remap the pins. Pin 12 = bed, Pin 13 = extruder
#define HEATER_0_PIN 12    // Remapped from 13 (extruder)
#define HEATER_BED_PIN 13  // Remapped from 12 (bed)

//============================= Stepper Drivers =============================

#define X_DRIVER_TYPE A4988
#define Y_DRIVER_TYPE A4988
#define Z_DRIVER_TYPE A4988
#define E0_DRIVER_TYPE A4988

#define X_ENABLE_ON 0
#define Y_ENABLE_ON 0
#define Z_ENABLE_ON 0
#define E_ENABLE_ON 0

//============================= Serial Configuration =========================

#define SERIAL_PORT 0
#define BAUDRATE 250000

// Minimal LCD support for Melzi: use a character-based 20x4 HD44780 LCD
// (20x4 displays should be wired to the Melzi AUX1 LCD connector).
#define DISPLAY_CHARSET_HD44780 WESTERN
#define LCD_LANGUAGE en
#define LCD_FOR_MELZI 1
#define HAS_ADC_BUTTONS 1
#define LCD_WIDTH 20
#define LCD_HEIGHT 4
// Enable ADCKEY/RepRapWorld keypad support for 5-button 2004 panels
#define REPRAPWORLD_KEYPAD 1
// Number of ADC keypad entries (for 5-button panels we treat as up to 8 values)
#define ADC_KEY_NUM 8
// Fallback ADC keypad pin for Melzi/AUX1 panels (override in pins if needed)
#ifndef ADC_KEYPAD_PIN
#define ADC_KEYPAD_PIN 1
#endif

//============================= Extruder Configuration =======================

#define EXTRUDERS 1
#define DEFAULT_NOMINAL_FILAMENT_DIA 1.75

//============================= Thermistors ==================================

#define TEMP_SENSOR_0 1
#define TEMP_SENSOR_BED 1
#define TEMP_SENSOR_PROBE 0
#define TEMP_SENSOR_CHAMBER 0
#define TEMP_SENSOR_COOLER 0
#define TEMP_SENSOR_BOARD 0
#define TEMP_SENSOR_REDUNDANT 0

//============================= Temperature Limits ============================

#define HEATER_0_MINTEMP 5
#define BED_MINTEMP 5
#define HEATER_0_MAXTEMP 275
#define BED_MAXTEMP 120

#define THERMAL_PROTECTION_HOTENDS
#define THERMAL_PROTECTION_BED

//============================= PID Settings ==================================

#define PIDTEMP
#define PIDTEMPBED
#define PID_K1 0.95
#define PID_MAX 255
#define PID_FUNCTIONAL_RANGE 10

#define DEFAULT_KP  21.73
#define DEFAULT_KI  1.54
#define DEFAULT_KD  76.55

#define DEFAULT_BED_KP  353.10
#define DEFAULT_BED_KI  42.3
#define DEFAULT_BED_KD  823.04

//============================= Thermal Monitoring ============================

#define TEMP_HYSTERESIS 3
#define TEMP_BED_HYSTERESIS 3
#define WATCH_TEMP_INCREASE 2
#define WATCH_BED_TEMP_INCREASE 2
#define TEMP_WINDOW 1
#define TEMP_BED_WINDOW 1
#define TEMP_RESIDENCY_TIME 10
#define TEMP_BED_RESIDENCY_TIME 10

//============================= Extruder Protection ===========================

#define PREVENT_COLD_EXTRUSION
#define EXTRUDE_MINTEMP 170
#define PREVENT_LENGTHY_EXTRUDE
#define EXTRUDE_MAXLENGTH 200

//============================= Preheat Settings ==============================

#define PREHEAT_1_LABEL "PLA"
#define PREHEAT_1_TEMP_HOTEND 200
#define PREHEAT_1_TEMP_BED 60
#define PREHEAT_1_FAN_SPEED 255

#define PREHEAT_2_LABEL "ABS"
#define PREHEAT_2_TEMP_HOTEND 240
#define PREHEAT_2_TEMP_BED 100
#define PREHEAT_2_FAN_SPEED 0

//============================= Homing Configuration ==========================

#define HOMING_FEEDRATE_MM_M { 200, 200, 200 }

#define X_HOME_DIR -1
#define Y_HOME_DIR -1
#define Z_HOME_DIR -1

#define X_MIN_POS 0
#define Y_MIN_POS 0
#define Z_MIN_POS 0
#define X_MAX_POS 200
#define Y_MAX_POS 200
#define Z_MAX_POS 200

#define X_MIN_ENDSTOP_INVERTING false
#define Y_MIN_ENDSTOP_INVERTING false
#define Z_MIN_ENDSTOP_INVERTING false
#define X_MAX_ENDSTOP_INVERTING true
#define Y_MAX_ENDSTOP_INVERTING true
#define Z_MAX_ENDSTOP_INVERTING true

#define USE_XMIN_PLUG
#define USE_YMIN_PLUG
#define USE_ZMIN_PLUG

#define MIN_SOFTWARE_ENDSTOPS
#define MIN_SOFTWARE_ENDSTOP_X
#define MIN_SOFTWARE_ENDSTOP_Y
#define MIN_SOFTWARE_ENDSTOP_Z

#define MAX_SOFTWARE_ENDSTOPS
#define MAX_SOFTWARE_ENDSTOP_X
#define MAX_SOFTWARE_ENDSTOP_Y
#define MAX_SOFTWARE_ENDSTOP_Z

//============================= Motor Direction ================================

#define INVERT_X_DIR false
#define INVERT_Y_DIR false
#define INVERT_Z_DIR false
#define INVERT_E0_DIR false

//============================= Motion Settings ================================

// Steps per unit (A4988 at 1/16, GT2-20T pulleys)
// E: MK8 с редуктором ~1:51 → 200*16*зубья_ведущей/зубья_ведомой ≈ 650 (откалибровать!)
// Z: M8 винт, шаг 1.25мм → 200*16/1.25 = 2560
#define DEFAULT_AXIS_STEPS_PER_UNIT   { 80, 80, 2560, 650 }

// Max feedrate (mm/s)
// E: 30 мм/мин = 0.5 мм/с — безопасное значение для MK8
#define DEFAULT_MAX_FEEDRATE          { 300, 300, 5, 0.5 }

// Max acceleration (mm/s^2)
// E: 10000 было слишком много, снижаем до 5000 для надёжной подачи
#define DEFAULT_MAX_ACCELERATION      { 3000, 3000, 100, 5000 }

// Acceleration values
#define DEFAULT_ACCELERATION          3000
#define DEFAULT_RETRACT_ACCELERATION  3000
#define DEFAULT_TRAVEL_ACCELERATION   3000

// Jerk settings
#define CLASSIC_JERK
#define DEFAULT_XJERK 10.0
#define DEFAULT_YJERK 10.0
#define DEFAULT_ZJERK  0.3
#define DEFAULT_EJERK  2.0

//============================= Power Management ===============================

#define DISABLE_IDLE_X_AXIS
#define DISABLE_IDLE_Y_AXIS
#define DISABLE_IDLE_Z_AXIS
#define DISABLE_IDLE_E_AXIS

// End of Configuration.h
