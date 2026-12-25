# Netlist and schematic placement of the joystick main board (post fambach.net/?p=10364).
# Concept: hardware/hauptplatine/hauptplatine-skizze.png, decided with Stefan on 2026-12-16.
POWER = {'+5V', '+3V3', 'GND', 'VBUS', '+BATT'}
R = ('Device:R', 'Resistor_SMD:R_0805_2012Metric')
C = ('Device:C', 'Capacitor_SMD:C_0805_2012Metric')
HDR2 = 'Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical'
GH5 = 'Connector_JST:JST_XH_B5B-XH-A_1x05_P2.50mm_Vertical'
SO14, SO16 = 'Package_SO:SOIC-14_3.9x8.7mm_P1.27mm', 'Package_SO:SOIC-16_3.9x9.9mm_P1.27mm'  # SMD (Stefan 16.12.), names kept
H = 'hauptplatine:'

P = {}

def part(ref, lib, value, fp, x, y, conn, rot=0):
    P[ref] = (lib, value, fp, (x, y), rot, conn)

def res(ref, value, x, y, a, b, rot=0):
    part(ref, R[0], value, R[1], x, y, {'1': a, '2': b}, rot)

def cap(ref, value, x, y, a, b, fp=None, lib='Device:C'):
    part(ref, lib, value, fp or C[1], x, y, {'1': a, '2': b})

# --- USB-C, ESD, CC ------------------------------------------------------------
usb = {'A1': 'GND', 'A12': 'GND', 'B1': 'GND', 'B12': 'GND', 'S1': 'GND',
       'A4': 'VBUS', 'A9': 'VBUS', 'B4': 'VBUS', 'B9': 'VBUS',
       'A5': 'CC1', 'B5': 'CC2', 'A6': 'USB_D+', 'B6': 'USB_D+', 'A7': 'USB_D-', 'B7': 'USB_D-',
       'A8': None, 'B8': None}
part('J12', 'Connector:USB_C_Receptacle_USB2.0_16P', 'USB-C 16P', 'Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12', 30.48, 60.96, usb)
res('R1', '5k1', 58.42, 76.2, 'CC1', 'GND')
res('R2', '5k1', 66.04, 76.2, 'CC2', 'GND')
part('U2', 'Power_Protection:USBLC6-2SC6', 'USBLC6-2SC6', 'Package_TO_SOT_SMD:SOT-23-6', 78.74, 45.72,
     {'1': 'USB_D+', '6': 'USB_D+', '3': 'USB_D-', '4': 'USB_D-', '5': 'VBUS', '2': 'GND'})

# --- Charger / boost IP5306 ----------------------------------------------------
part('U3', H + 'IP5306', 'IP5306-CK', 'Package_SO:SOIC-8-1EP_3.9x4.9mm_P1.27mm_EP2.29x3mm', 154.94, 50.8,
     {'1': 'VBUS', '5': 'KEY', '2': None, '3': None, '4': None, '8': '+5V', '7': 'SW', '6': '+BATT', '9': 'GND'})
cap('C1', '10u', 109.22, 50.8, 'VBUS', 'GND')
res('R3', '2R', 119.38, 45.72, 'VBUS', 'VIN_RC')
cap('C2', '10u', 119.38, 55.88, 'VIN_RC', 'GND')
part('L1', 'Device:L', '1u / 4 A', 'Inductor_SMD:L_7.3x7.3_H4.5', 182.88, 50.8, {'1': 'SW', '2': '+BATT'})
cap('C3', '22u', 193.04, 58.42, '+BATT', 'GND', 'Capacitor_SMD:C_1206_3216Metric')
res('R4', '2R', 200.66, 53.34, '+BATT', 'BAT_RC')
cap('C4', '10u', 200.66, 63.5, 'BAT_RC', 'GND')
cap('C5', '22u', 172.72, 30.48, '+5V', 'GND', 'Capacitor_SMD:C_1206_3216Metric')
cap('C6', '22u', 180.34, 30.48, '+5V', 'GND', 'Capacitor_SMD:C_1206_3216Metric')
cap('C7', '22u', 187.96, 30.48, '+5V', 'GND', 'Capacitor_SMD:C_1206_3216Metric')
cap('C8', '470u', 198.12, 30.48, '+5V', 'GND', 'Capacitor_THT:CP_Radial_D8.0mm_P3.50mm', 'Device:C_Polarized')
part('J13', 'Connector:Conn_01x02_Pin', 'Akku 606090 (anlöten)', 'Connector_Wire:SolderWire-0.5sqmm_1x02_P4.6mm_D0.9mm_OD2.1mm', 215.9, 58.42, {'1': '+BATT', '2': 'GND'})
part('SW1', 'Switch:SW_Push', 'Ein/Aus (6x6 Winkel, Stößel 12 mm)', 'Button_Switch_THT:SW_Tactile_SPST_Angled_PTS645Vx83-2LFS', 129.54, 71.12, {'1': 'KEY', '2': 'GND'})
part('Q1', 'Transistor_FET:2N7002', '2N7002', 'Package_TO_SOT_SMD:SOT-23', 129.54, 88.9, {'3': 'KEY', '1': 'PWR_HOLD', '2': 'GND'})
res('R5', '100k', 116.84, 96.52, 'PWR_HOLD', 'GND')
res('R6', '100k', 210.82, 83.82, '+BATT', 'BAT_SENSE')
res('R7', '100k', 210.82, 96.52, 'BAT_SENSE', 'GND')
cap('C9', '100n', 220.98, 96.52, 'BAT_SENSE', 'GND')

# --- ESP32-S3-WROOM-1 (N8/N16 without octal PSRAM) + 3.3 V regulator, EN/BOOT/RESET -------
WROOM = ['GND', '3V3', 'EN', 'IO4', 'IO5', 'IO6', 'IO7', 'IO15', 'IO16', 'IO17', 'IO18', 'IO8', 'IO19', 'IO20', 'IO3', 'IO46',
         'IO9', 'IO10', 'IO11', 'IO12', 'IO13', 'IO14', 'IO21', 'IO47', 'IO48', 'IO45', 'IO0', 'IO35', 'IO36', 'IO37', 'IO38',
         'IO39', 'IO40', 'IO41', 'IO42', 'RXD0', 'TXD0', 'IO2', 'IO1', 'GND', 'GND']
USE = {'GND': 'GND', '3V3': '+3V3', 'EN': 'ESP_EN', 'IO0': 'BOOT', 'IO4': 'LED_DATA',
       'IO5': 'BTN1', 'IO6': 'BTN2', 'IO7': 'BTN3', 'IO15': 'BTN4', 'IO16': 'BTN5', 'IO17': 'BTN6',
       'IO8': 'JOY_UP', 'IO9': 'JOY_DOWN', 'IO10': 'JOY_LEFT', 'IO11': 'JOY_RIGHT', 'IO1': 'BAT_SENSE', 'IO2': 'PWR_HOLD',
       'IO12': 'RETRO_DS', 'IO13': 'RETRO_SH', 'IO14': 'RETRO_ST', 'IO41': 'RETRO_OE', 'IO18': 'RX1', 'IO21': 'RX2',
       'IO20': 'USB_D+', 'IO19': 'USB_D-',
       'IO35': 'EXT_IO35', 'IO36': 'EXT_IO36', 'IO37': 'EXT_IO37', 'IO38': 'EXT_IO38', 'IO39': 'JOY_FIRE',
       'IO40': 'EXT_IO40', 'IO42': 'EXT_IO42', 'IO47': 'I2C_SDA', 'IO48': 'I2C_SCL', 'IO3': 'ANA_BTN'}
part('U1', 'RF_Module:ESP32-S3-WROOM-1', 'ESP32-S3-N8R2 (WROOM-1-Bauform, Antenne per Brücke)', 'RF_Module:ESP32-S3-WROOM-1', 160.02, 162.56,
     {str(i + 1): USE.get(n) for i, n in enumerate(WROOM)})
part('U10', 'Regulator_Linear:AP2112K-3.3', 'AP2112K-3.3', 'Package_TO_SOT_SMD:SOT-23-5', 142.24, 106.68,
     {'1': '+5V', '3': '+5V', '2': 'GND', '4': None, '5': '+3V3'})
cap('C40', '1u', 127.0, 109.22, '+5V', 'GND')
cap('C41', '10u', 160.02, 109.22, '+3V3', 'GND')
cap('C42', '100n', 167.64, 109.22, '+3V3', 'GND')
res('R40', '10k', 190.5, 104.14, '+3V3', 'ESP_EN')
cap('C43', '1u', 200.66, 114.3, 'ESP_EN', 'GND')
part('SW2', 'Switch:SW_Push', 'RESET', 'Button_Switch_SMD:SW_SPST_PTS645', 210.82, 106.68, {'1': 'ESP_EN', '2': 'GND'})
res('R41', '10k', 190.5, 205.74, '+3V3', 'BOOT')
part('SW3', 'Switch:SW_Push', 'BOOT', 'Button_Switch_SMD:SW_SPST_PTS645', 200.66, 218.44, {'1': 'BOOT', '2': 'GND'})

# --- LED data level shifter ------------------------------------------------------
part('U4', '74xGxx:74AHCT1G125', '74AHCT1G125', 'Package_TO_SOT_SMD:SOT-23-5', 228.6, 142.24,
     {'1': 'GND', '2': 'LED_DATA', '3': 'GND', '4': 'LED_BUF', '5': '+5V'})   # single gate (Stefan 21.12.), was SN74AHCT125D
cap('C10', '100n', 210.82, 124.46, '+5V', 'GND')
res('R8', '330R', 254.0, 134.62, 'LED_BUF', 'LED_D1', rot=90)

# --- Button sockets J1..J6 (Tasterplatine v0.2: 1 +5V, 2 GND, 3 Taster, 4 DIN, 5 DOUT) ---
SX, SY = 241.3, 40.64
for i in range(6):
    n = i + 1
    x = SX + i * 25.4
    part('J%d' % n, 'Connector:Conn_01x05_Pin', 'Taster %d' % n, GH5, x, SY,
         {'1': 'GND', '2': '+5V', '3': 'LED_D%d' % n, '4': 'LED_D%d' % (n + 1), '5': 'BTN%d' % n})
# Jumper JPn bridges DIN-DOUT of socket n when no button board is plugged in.
for i in range(6):
    n = i + 1
    part('JP%d' % n, 'Connector:Conn_01x02_Pin', 'leer: brücken', HDR2, SX + i * 25.4 + 17.78, SY + 5.08,
         {'1': 'LED_D%d' % (n + 1), '2': 'LED_D%d' % n}, rot=180)
TP_X = SX + 6 * 25.4
part('TP1', 'Connector:TestPoint', 'LED-Ende', 'TestPoint:TestPoint_Pad_D1.5mm', TP_X, SY + 10.16, {'1': 'LED_D7'})
MANUAL = {'wires': [], 'junctions': []}
NO_LABEL = {'LED_D%d' % i for i in range(2, 7)}
MANUAL_BLOCKS = set()
LABEL_ONLY = {'ESP_EN', 'BOOT'}

# --- Joystick + input pull-ups -----------------------------------------------------
XH3 = 'Connector_JST:JST_XH_B3B-XH-A_1x03_P2.50mm_Vertical'
XH6 = 'Connector_JST:JST_XH_B6B-XH-A_1x06_P2.50mm_Vertical'
# Digital joystick with fire button (Stefan 21.12.): 1 GND, 2-5 directions, 6 fire
part('J7', 'Connector:Conn_01x06_Pin', 'Joystick digital', XH6, 20.32, 200.66,
     {'1': 'GND', '2': 'JOY_UP', '3': 'JOY_DOWN', '4': 'JOY_LEFT', '5': 'JOY_RIGHT', '6': 'JOY_FIRE'})
# --- Analog inputs (Stefan 21./22.12.): ADS1115 breakout (blue 10-pin module) flat on a socket, optional ---
# Module pins: 1 VDD, 2 GND, 3 SCL, 4 SDA, 5 ADDR, 6 ALRT, 7 A0, 8 A1, 9 A2, 10 A3. ADDR to GND = 0x48.
part('U11', 'Connector:Conn_01x10_Socket', 'ADS1115-Modul', 'Connector_PinSocket_2.54mm:PinSocket_1x10_P2.54mm_Vertical', 60.96, 200.66,
     {'1': '+3V3', '2': 'GND', '3': 'I2C_SCL', '4': 'I2C_SDA', '5': 'GND', '6': None,
      '7': 'ANA_X', '8': 'ANA_Y', '9': 'ANA_3', '10': 'ANA_4'})
# Analog stick: 1 GND, 2 +3V3, 3 X, 4 Y, 5 button; single channels: 1 GND, 2 +3V3, 3 signal
part('J8', 'Connector:Conn_01x05_Pin', 'Analog-Stick', GH5, 88.9, 200.66,
     {'1': 'GND', '2': '+3V3', '3': 'ANA_X', '4': 'ANA_Y', '5': 'ANA_BTN'})
part('J9', 'Connector:Conn_01x03_Pin', 'Analog 3', XH3, 104.14, 200.66, {'1': 'GND', '2': '+3V3', '3': 'ANA_3'})
part('J10', 'Connector:Conn_01x03_Pin', 'Analog 4', XH3, 116.84, 200.66, {'1': 'GND', '2': '+3V3', '3': 'ANA_4'})
res('R9', '4k7', 63.5, 226.06, '+3V3', 'JOY_FIRE')
res('R10', '4k7', 73.66, 226.06, '+3V3', 'ANA_BTN')
cap('C30', '100n', 83.82, 226.06, 'JOY_FIRE', 'GND')
cap('C31', '100n', 93.98, 226.06, 'ANA_BTN', 'GND')
INPUTS = ['BTN1', 'BTN2', 'BTN3', 'BTN4', 'BTN5', 'BTN6', 'JOY_UP', 'JOY_DOWN', 'JOY_LEFT', 'JOY_RIGHT']
# Two 5x networks from stock instead of one 10x (Stefan 18.12.)
for k in range(2):
    part('RN%d' % (k + 1), 'Device:R_Network05', '5x 4k7', 'Resistor_THT:R_Array_SIP6', 40.64 + k * 17.78, 129.54,
         dict({'1': '+3V3'}, **{str(i + 2): net for i, net in enumerate(INPUTS[k * 5:k * 5 + 5])}))
for i, net in enumerate(INPUTS):
    cap('C%d' % (20 + i), '100n', 22.86 + i * 10.16, 147.32, net, 'GND')

# --- Connector to the retro add-on board (hardware/zusatzplatine), at the short edge ------
RETRO_LINK = {'1': '+5V', '2': 'GND', '3': '+3V3', '4': 'GND', '5': 'RETRO_DS', '6': 'RETRO_SH',
              '7': 'RETRO_ST', '8': 'RETRO_OE', '9': 'RX1', '10': 'RX2'}
# Spare ESP pins for later add-ons (Stefan 18.12.): odd 11-19 / even 12-18, 20 GND
EXT = {'11': 'EXT_IO35', '12': 'EXT_IO36', '13': 'EXT_IO37', '14': 'EXT_IO38', '15': None,
       '16': 'EXT_IO40', '17': 'EXT_IO42', '18': 'I2C_SDA', '19': 'I2C_SCL', '20': 'GND'}   # 15 = IO39 now joystick fire
RETRO_LINK.update(EXT)

part('J11', 'Connector_Generic:Conn_02x10_Odd_Even', 'Zusatzplatine', 'Connector_PinHeader_2.54mm:PinHeader_2x10_P2.54mm_Horizontal', 236.22, 205.74, RETRO_LINK)


# --- Test points for measuring during bring-up and repair (Stefan 18.12.), table in test/README.md ---
TPFP = 'TestPoint:TestPoint_THTPad_D2.0mm_Drill1.0mm'      # drilled: a pin can be soldered in for a scope hook
TESTPOINTS = [('TP2', '+5V', '+5V'), ('TP3', '+3V3', '+3V3'), ('TP4', 'VBAT', '+BATT'), ('TP5', 'KEY', 'KEY'),
              ('TP6', 'EN', 'ESP_EN'), ('TP7', 'LED', 'LED_D1')]
for i, (ref, val, net) in enumerate(TESTPOINTS):
    part(ref, 'Connector:TestPoint', val, TPFP, 25.4 + i * 12.7, 238.76, {'1': net})
for i, ref in enumerate(['TP8', 'TP9']):
    part(ref, 'Connector:TestPoint_2Pole', 'GND', 'TestPoint:TestPoint_Bridge_Pitch5.08mm_Drill1.3mm', 104.14 + i * 12.7, 238.76,
         {'1': 'GND', '2': 'GND'})

# Sheet blocks: nets are drawn as wires inside a block, between blocks they carry a name.
BLOCKS = {
    'usb': ['J12', 'R1', 'R2', 'U2'],
    'power': ['U3', 'C1', 'R3', 'C2', 'L1', 'C3', 'R4', 'C4', 'C5', 'C6', 'C7', 'C8', 'J13', 'SW1', 'Q1', 'R5', 'R6', 'R7', 'C9'],
    'esp': ['U1', 'U10', 'C40', 'C41', 'C42', 'R40', 'C43', 'SW2', 'R41', 'SW3'],
    'led': ['U4', 'C10', 'R8'],
    'sockets': ['J%d' % i for i in range(1, 7)] + ['JP%d' % i for i in range(1, 7)] + ['TP1'],
    'inputs': ['J7', 'RN1', 'RN2', 'R9', 'C30'] + ['C%d' % (20 + i) for i in range(10)],
    'analog': ['U11', 'J8', 'J9', 'J10', 'R10', 'C31'],
    'retro': ['J11'],
    'test': ['TP%d' % i for i in range(2, 10)],
}

PROJECT = 'joystick-hauptplatine'
TITLE = 'Arcade Joystick (BLE + USB) - Hauptplatine'
REV = '0.4'
FLAGS = ['+5V', 'GND', '+3V3', 'VBUS', '+BATT']
NOTE = ('Arcade Joystick (BLE + USB) - Hauptplatine v0.4, 100 x 60 mm. Konzept: hauptplatine-skizze.png (16.12.2026).\n'
        'Innerhalb eines Blocks sind Leitungen gezogen, zwischen den Blöcken verbinden gleichnamige Netze.\n'
        'Taster-Buchsen J1-J6: 1 GND, 2 +5V, 3 DIN, 4 DOUT, 5 Taster. JPn brücken, wenn Buchse n leer ist.\n'
        'J11 an der kurzen Kante: Stecker zur Retro-Zusatzplatine (595 + 7407), optional. Projekt: fambach.net/?p=10364')
