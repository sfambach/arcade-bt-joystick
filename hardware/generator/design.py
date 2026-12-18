# Netzliste und Platzierung der RGB-Ersatzplatine fuer den Arcade-Taster SJ@JX (Beitrag fambach.net/?p=10364).
# Masse von Stefan, 25.10.2026: Platine 22,6 mm, Befestigungsloecher 2,0 mm im Abstand 19,9 mm, MX-Schalter 13,6 x 13,0 mm.
POWER = {'+5V', 'GND'}
R_BOARD = 22.6 / 2
HOLE_X = 19.9 / 2
LED_Y = 9.0          # Mitte der LED-Pinreihe von der Platinenmitte (THT)
SMD_Y = 8.6          # Mitte der SMD-LED von der Platinenmitte

MX = ('Switch:SW_Push', 'MX-Schalter', 'Button_Switch_Keyboard:SW_Cherry_MX_1.00u_PCB')
GH5 = ('Connector:Conn_01x05_Pin', 'JST XH 5-pol.', 'Connector_JST:JST_XH_B5B-XH-A_1x05_P2.50mm_Vertical')
C = ('Device:C', '100n', 'Capacitor_SMD:C_0805_2012Metric')
JP = ('Jumper:SolderJumper_2_Open', 'Bruecke', 'Jumper:SolderJumper-2_P1.3mm_Open_RoundedPad1.0x1.5mm')
LEDS = {
    'tht': ('taster:APA106', 'APA106 5 mm', 'LED_THT:LED_D5.0mm-4_RGB',
            lambda din, dout: {'1': din, '2': '+5V', '3': 'GND', '4': dout}),
    'smd': ('LED:SK6812MINI', 'SK6812MINI', 'LED_SMD:LED_SK6812MINI_PLCC4_3.5x3.5mm_P1.75mm',
            lambda din, dout: {'1': dout, '2': 'GND', '3': din, '4': '+5V'}),
}


def design(variant):
    lib, val, fp, conn = LEDS[variant]
    parts = {
        'J1': (*GH5, (30.48, 80.01), {'1': 'GND', '2': '+5V', '3': 'DIN', '4': 'DOUT', '5': 'KEY'}),
        'SW1': (*MX, (55.88, 92.71), {'1': 'KEY', '2': 'GND'}),
        'D1': (lib, val, fp, (63.5, 77.47), conn('DIN', 'LED_MID')),
        'D2': (lib, val, fp, (93.98, 77.47), conn('LED_MID', 'DOUT')),
        'JP1': (*JP, (93.98, 55.88), {'1': 'LED_MID', '2': 'DOUT'}),
        'C1': (*C, (119.38, 80.01), {'1': '+5V', '2': 'GND'}),
        'C2': (*C, (129.54, 80.01), {'1': '+5V', '2': 'GND'}),
    }
    # (x, y, Drehung, Seite) bezogen auf die Platinenmitte; 'c' = Footprint-Mitte statt Pad 1
    if variant == 'tht':
        led1, led2 = (-1.905, -LED_Y, 0, 'F'), (1.905, LED_Y, 180, 'F')
    else:
        led1, led2 = (0, -SMD_Y, 0, 'F'), (0, SMD_Y, 180, 'F')
    place = {
        'SW1': (0, 0, 0, 'F'),
        'D1': led1,
        'D2': led2,
        'J1': (0, 4.8, 0, 'B'),   # THT XH (Stefan 18.12.), opposite the MX pins
        'C1': (8.3, -4.0, 90, 'F'),
        'C2': (-8.3, 4.0, 90, 'F'),
        'JP1': (-8.3, -4.0, 90, 'F'),
    }
    # Signals are drawn as wires (Stefan finds label-only schematics hard to read); +5V/GND stay power symbols.
    wires = [
        [(35.56, 80.01), (45.72, 80.01), (45.72, 77.47), (55.88, 77.47)],
        [(71.12, 77.47), (78.74, 77.47), (86.36, 77.47)],
        [(78.74, 77.47), (78.74, 68.58), (78.74, 55.88), (90.17, 55.88)],
        [(101.6, 77.47), (106.68, 77.47), (106.68, 100.33), (72.39, 100.33), (38.1, 100.33), (38.1, 82.55), (35.56, 82.55)],
        [(97.79, 55.88), (106.68, 55.88), (106.68, 77.47)],
        [(35.56, 85.09), (41.91, 85.09), (41.91, 87.63), (41.91, 92.71), (50.8, 92.71)],
    ]
    # One name per signal, placed on a wire vertex so the netlist keeps the names used by the board.
    labels = [('DIN', 45.72, 77.47), ('LED_MID', 78.74, 68.58), ('DOUT', 72.39, 100.33), ('KEY', 41.91, 87.63)]
    return dict(
        wired={'DIN', 'LED_MID', 'DOUT', 'KEY'}, wires=wires, labels=labels, junctions=[(78.74, 77.47), (106.68, 77.47)],
        name='taster-rgb-sjjx-' + variant,
        title='Arcade-Taster SJ@JX - RGB-Ersatzplatine (%s)' % val,
        note='Ersatz fuer die LED-Platine im Arcade-Taster SJ@JX (30 mm). 2 adressierbare RGB-LEDs in Kette, JP1 schliessen,\n'
             'wenn D2 nicht bestueckt ist. J1: GND, 5V, DIN, DOUT, Taster (gegen GND) - DIN/DOUT in der Mitte nebeneinander - Kette wird auf der Hauptplatine geschlossen.\n'
             'Projekt: fambach.net/?p=10364',
        btexts=[('1 GND 2 5V 3 DIN', 0, -8.2, 0.8, 0), ('4 DOUT  5 SW', 0, -7.0, 0.8, 0),
                ('SJ@JX RGB v0.4', 0, -9.4, 0.8, 0)],
        parts=parts, place=place)
