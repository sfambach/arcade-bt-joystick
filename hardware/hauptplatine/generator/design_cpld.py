# Retro add-on board with a CPLD (Stefan 18.12.: EPM3064A from stock, programmed by the ESP over JTAG).
# Same link (J1, 2x10) and retro port (J2) as the 595/07 board; the default CPLD design behaves like it,
# so the firmware does not change. JTAG: IO35 TCK, IO36 TMS, IO37 TDI, IO38 TDO; J3 for a USB-Blaster.
POWER = {'+5V', '+3V3', 'GND'}
R = ('Device:R', 'Resistor_SMD:R_0805_2012Metric')
C = ('Device:C', 'Capacitor_SMD:C_0805_2012Metric')
H = 'hauptplatine:'

P = {}
def part(ref, lib, value, fp, x, y, conn, rot=0):
    P[ref] = (lib, value, fp, (x, y), rot, conn)

def res(ref, value, x, y, a, b, rot=0):
    part(ref, R[0], value, R[1], x, y, {'1': a, '2': b}, rot)

def cap(ref, value, x, y, a, b, fp=None):
    part(ref, 'Device:C', value, fp or C[1], x, y, {'1': a, '2': b})

RETRO_LINK = {'1': '+5V', '2': 'GND', '3': '+3V3', '4': 'GND', '5': 'RETRO_DS', '6': 'RETRO_SH',
              '7': 'RETRO_ST', '8': 'RETRO_OE', '9': 'RX1', '10': 'RX2',
              '11': 'TCK', '12': 'TMS', '13': 'TDI', '14': 'TDO', '15': 'EXT_IO39',
              '16': 'EXT_IO40', '17': 'EXT_IO42', '18': 'EXT_IO47', '19': 'EXT_IO48', '20': 'GND'}
part('J1', 'Connector_Generic:Conn_02x10_Odd_Even', 'Hauptplatine', 'Connector_PinSocket_2.54mm:PinSocket_2x10_P2.54mm_Horizontal', 40.64, 91.44, RETRO_LINK)

# CPLD: retro lines RP1..16 open drain (5-V-tolerant, the host pulls up), host return lines straight in.
IO = ['2', '3', '5', '6', '8', '10', '12', '13', '14', '15', '18', '19', '20', '21', '22', '23',
      '25', '27', '28', '31', '33', '34', '35', '42', '43', '44']
SIG = ['RP%d' % i for i in range(1, 17)] + ['RX1_5V', 'RX2_5V', 'HOST_SENSE', 'RX1', 'RX2',
                                            'EXT_IO39', 'EXT_IO40', 'EXT_IO42', 'EXT_IO47', 'EXT_IO48']
u = dict(zip(IO, SIG))
u.update({'1': 'TDI', '7': 'TMS', '26': 'TCK', '32': 'TDO', '37': 'RETRO_SH', '38': 'RETRO_OE', '39': 'RETRO_ST',
          '40': 'RETRO_DS', '17': '+3V3', '41': '+3V3', '9': '+3V3', '29': '+3V3'})
u.update({p: 'GND' for p in ('4', '11', '16', '24', '30', '36')})
part('U1', H + 'EPM3064A_TQFP44', 'EPM3064ATC44', 'Package_QFP:TQFP-44_10x10mm_P0.8mm', 101.6, 101.6, u)
for k in range(4):
    cap('C%d' % (1 + k), '100n', 66.04 + k * 7.62, 132.08, '+3V3', 'GND')
cap('C5', '10u', 96.52, 132.08, '+3V3', 'GND', 'Capacitor_SMD:C_1206_3216Metric')
# JTAG pulls as recommended for MAX devices: TCK low, TMS/TDI high.
res('R1', '1k', 63.5, 66.04, 'TCK', 'GND')
res('R2', '10k', 71.12, 66.04, '+3V3', 'TMS')
res('R3', '10k', 78.74, 66.04, '+3V3', 'TDI')
res('R4', '10k', 86.36, 66.04, '+3V3', 'RETRO_OE')    # outputs released until the ESP enables them
res('R5', '10k', 147.32, 132.08, 'HOST_5V', 'HOST_SENSE')
# USB-Blaster layout: 1 TCK, 2 GND, 3 TDO, 4 VCC, 5 TMS, 9 TDI, 10 GND
part('J3', 'Connector_Generic:Conn_02x05_Odd_Even', 'JTAG (USB-Blaster)', 'Connector_PinHeader_2.54mm:PinHeader_2x05_P2.54mm_Vertical',
     40.64, 132.08, {'1': 'TCK', '2': 'GND', '3': 'TDO', '4': '+3V3', '5': 'TMS', '6': None, '7': None, '8': None, '9': 'TDI', '10': 'GND'})
j2 = {str(i + 1): 'RP%d' % (i + 1) for i in range(16)}
j2.update({'17': 'GND', '18': 'HOST_5V', '19': 'RX1_5V', '20': 'RX2_5V'})
part('J2', 'Connector_Generic:Conn_02x10_Odd_Even', 'Retro-Port', 'Connector_PinHeader_2.54mm:PinHeader_2x10_P2.54mm_Vertical', 160.02, 91.44, j2)

# Alternative CPLD on the back, same place (Stefan 18.12.: fit only one, whichever is available).
# XC9572XL VQ44: inputs 5-V-tolerant, outputs open drain like the EPM. GCLK0 43 = shift clock, GCLK1 44 = latch.
XC_IO = ['3', '5', '6', '7', '8', '12', '13', '14', '16', '18', '19', '20', '21', '22', '23', '27', '28',
         '29', '30', '31', '32', '33', '34', '36', '37', '38', '39', '40', '41', '42']
x = dict(zip(XC_IO, SIG))
x.update({'43': 'RETRO_SH', '44': 'RETRO_ST', '1': 'RETRO_DS', '2': 'RETRO_OE',
          '9': 'TDI', '10': 'TMS', '11': 'TCK', '24': 'TDO', '15': '+3V3', '35': '+3V3', '26': '+3V3',
          '4': 'GND', '17': 'GND', '25': 'GND'})
x.update({p: None for p in XC_IO[len(SIG):]})
part('U2', H + 'XC9572XL_VQ44', 'XC9572XL-VQ44 (alternativ)', 'Package_QFP:TQFP-44_10x10mm_P0.8mm', 101.6, 157.48, x)
cap('C6', '100n', 66.04, 157.48, '+3V3', 'GND')
cap('C7', '100n', 73.66, 157.48, '+3V3', 'GND')
cap('C8', '100n', 81.28, 157.48, '+3V3', 'GND')

BLOCKS = {
    'link': ['J1'],
    'cpld': ['U1', 'C1', 'C2', 'C3', 'C4', 'C5', 'R1', 'R2', 'R3', 'R4', 'R5', 'J3', 'J2', 'U2', 'C6', 'C7', 'C8'],
}
MANUAL = {'wires': [], 'junctions': []}
MANUAL_BLOCKS = set()
NO_LABEL = set()
LABEL_ONLY = set(SIG) | {'TCK', 'TMS', 'TDI', 'TDO', 'HOST_5V', 'RETRO_DS', 'RETRO_SH', 'RETRO_ST', 'RETRO_OE'}
PROJECT = 'joystick-zusatzplatine-cpld'
TITLE = 'Arcade Joystick - Retro-Zusatzplatine CPLD'
REV = '0.3'
FLAGS = ['+5V', 'GND', '+3V3']
NOTE = ('Arcade Joystick - Retro-Zusatzplatine CPLD v0.3, steckt an J11 der Hauptplatine. EPM3064ATC44 (Lager) ODER XC9572XL (U2, Rückseite) - nur einen bestücken.\n'
        'RP1-16 open drain, Host zieht hoch. JTAG vom ESP (IO35 TCK, IO36 TMS, IO37 TDI, IO38 TDO) oder J3 USB-Blaster.\n'
        'J2: 1-16 Leitungen, 17 GND, 18 Host-5V, 19/20 Rückkanal. Projekt: fambach.net/?p=10364')
