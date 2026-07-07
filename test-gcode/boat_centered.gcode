; Simple boat-shaped test print centered on bed
; Size approx 30x30x8 mm
; Adjust temps if needed

G21
G90
M82
G28
G1 Z5 F3000
M140 S60
M190 S60
M104 S200
M109 S200
G92 E0
G1 F1500 E5
G92 E0

; Move to center of bed (assuming bed 200x200)
G1 X100 Y100 Z0.2 F3000

; Outline of a simple boat (rectangle with a pointed bow)
; Coordinates relative to center
; boat extents +/-15 mm

; Start outline
G1 F1200 E0
G1 X115.00 Y85.00 E0.90000
G1 X115.00 Y115.00 E1.80000
G1 X85.00 Y115.00 E2.70000
G1 X85.00 Y85.00 E3.60000
; bow point
G1 X100.00 Y120.00 E4.50000
G1 X115.00 Y85.00 E5.40000
G92 E0

; Simple infill: zig-zag
G1 Z0.4 F3000
G1 X86.00 Y86.00 E0.50000 F1200
G1 X114.00 Y86.00 E1.00000
G1 X86.00 Y88.00 E1.50000
G1 X114.00 Y88.00 E2.00000
G1 Z0.6 F3000

; Repeat few layers
; (this is a short example — extend layers to desired height)

G92 E0
G1 F1500 E-1.0
G1 Z150 F3000
G1 X0 Y0 F3000
M104 S0
M140 S0
M84
