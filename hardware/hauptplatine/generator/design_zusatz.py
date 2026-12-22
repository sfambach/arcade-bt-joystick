# Netlist and schematic placement of the retro add-on board of the joystick (post fambach.net/?p=10364).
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

# --- Connector to the main board (its J11) -------------------------------------------
RETRO_LINK = {'1': '+5V', '2': 'GND', '3': '+3V3', '4': 'GND', '5': 'RETRO_DS', '6': 'RETRO_SH',
              '7': 'RETRO_ST', '8': 'RETRO_OE', '9': 'RX1', '10': 'RX2'}
# Spare ESP pins for later add-ons (Stefan 18.12.): odd 11-19 / even 12-18, 20 GND
EXT = {'11': 'EXT_IO35', '12': 'EXT_IO36', '13': 'EXT_IO37', '14': 'EXT_IO38', '15': 'EXT_IO39',
       '16': 'EXT_IO40', '17': 'EXT_IO42', '18': 'EXT_IO47', '19': 'EXT_IO48', '20': 'GND'}
RETRO_LINK.update(EXT)

part('J1', 'Connector_Generic:Conn_02x10_Odd_Even', 'Hauptplatine', 'Connector_PinSocket_2.54mm:PinSocket_2x10_P2.54mm_Horizontal', 160.02, 220.98, RETRO_LINK)

# --- Retro port: 2x 74HC595 -> 3x SN7407N -> J8 (of this board) ----------------------------------------
Q = ['15', '1', '2', '3', '4', '5', '6', '7']
for k, (ref, x) in enumerate([('U5', 220.98), ('U6', 220.98)]):
    y = 200.66 + k * 45.72
    c = {'14': 'RETRO_DS' if k == 0 else 'RETRO_CASCADE', '11': 'RETRO_SH', '12': 'RETRO_ST', '13': 'RETRO_OE',
         '10': '+3V3', '9': 'RETRO_CASCADE' if k == 0 else None, '16': '+3V3', '8': 'GND'}
    for j, pin in enumerate(Q):
        c[pin] = 'RQ%d' % (k * 8 + j + 1)
    part(ref, H + '74HC595', '74HC595', 'Package_DIP:DIP-16_W7.62mm', x, y, c)  # DIP from stock (Stefan 18.12.)
    cap('C%d' % (11 + k), '100n', x + 27.94, y - 12.7, '+3V3', 'GND')
res('R9', '10k', 190.5, 177.8, '+3V3', 'RETRO_OE')
A = ['1', '3', '5', '9', '11', '13']
Y = ['2', '4', '6', '8', '10', '12']
for k, ref in enumerate(['U7', 'U8', 'U9']):
    y = 203.2
    c = {'14': '+3V3', '7': 'GND'}   # 74LVC07A from stock: 3.3 V supply, open-drain outputs 5 V tolerant
    for j in range(6):
        idx = k * 6 + j + 1
        c[A[j]] = 'RQ%d' % idx if idx <= 16 else 'GND@U9'
        c[Y[j]] = 'RP%d' % idx if idx <= 16 else None
    part(ref, H + 'SN7407N', '74LVC07A', SO14, 271.78 + k * 30.48, y, c)
    cap('C%d' % (13 + k), '100n', 281.94 + k * 30.48, 180.34, '+3V3', 'GND')
j8 = {str(i + 1): 'RP%d' % (i + 1) for i in range(16)}
j8.update({'17': 'GND', '18': 'HOST_5V', '19': 'RX1_5V', '20': 'RX2_5V'})
part('J2', 'Connector_Generic:Conn_02x10_Odd_Even', 'Retro-Port', 'Connector_PinHeader_2.54mm:PinHeader_2x10_P2.54mm_Vertical', 372.11, 205.74, j8)
for k, (n, io) in enumerate([('RX1', 'RX1'), ('RX2', 'RX2')]):
    x = 381.0 + k * 12.7
    res('R%d' % (30 + 2 * k), '10k', x, 165.1, n + '_5V', io)
    res('R%d' % (31 + 2 * k), '20k', x, 180.34, io, 'GND')

# The parts were placed for the A3 main sheet; move them to the upper left of this sheet.
for ref, (l, v, f, (x, y), r, c) in list(P.items()):
    P[ref] = (l, v, f, (round(x - 120.65, 2), round(y - 129.54, 2)), r, c)

BLOCKS = {
    'link': ['J1'],
    'retro': ['U5', 'U6', 'C11', 'C12', 'R9', 'U7', 'U8', 'U9', 'C13', 'C14', 'C15', 'J2', 'R30', 'R31', 'R32', 'R33'],
}
MANUAL = {'wires': [], 'junctions': []}
MANUAL_BLOCKS = set()
NO_LABEL = set()
LABEL_ONLY = {'RQ%d' % i for i in range(1, 17)} | {'RP%d' % i for i in range(1, 17)} | {'HOST_5V', 'RX1_5V', 'RX2_5V'}
PROJECT = 'joystick-zusatzplatine'
TITLE = 'Arcade Joystick - Retro-Zusatzplatine'
REV = '0.2'
FLAGS = ['+5V', 'GND', '+3V3']
NOTE = ('Arcade Joystick - Retro-Zusatzplatine v0.2, steckt an J11 der Hauptplatine (kurze Kante), Kabel nach hinten.\n'
        '2x 74HC595 (DIP) -> 3x 74LVC07A (3,3 V, open drain, 5-V-fest) -> J2 Retro-Port.\n'
        'J2: 1-16 Leitungen, 17 GND, 18 Host-5V, 19/20 Rückkanal (Teiler 10k/20k). Projekt: fambach.net/?p=10364')
