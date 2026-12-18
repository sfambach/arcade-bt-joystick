# 2D sketch of the joystick main board: ESP32, six button sockets with LED chain, joystick, power.
from PIL import Image, ImageDraw, ImageFont
W, H = 2180, 1520
im = Image.new('RGB', (W, H), 'white')
d = ImageDraw.Draw(im)
F = lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', s)
FN = lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', s)
BLK, RED, BLU, GRN, GRY, ORG = (0, 0, 0), (200, 0, 0), (0, 70, 190), (0, 130, 60), (120, 120, 120), (220, 120, 0)

def box(x, y, w, h, title, col=BLK, fill=(248, 248, 248)):
    d.rectangle([x, y, x + w, y + h], outline=col, width=4, fill=fill)
    d.text((x + w / 2, y + 22), title, font=F(24), fill=col, anchor='mm')

def line(pts, col, w=4):
    d.line(pts, fill=col, width=w, joint='curve')

def arrow(x1, y1, x2, y2, col):
    line([(x1, y1), (x2, y2)], col)
    import math
    a = math.atan2(y2 - y1, x2 - x1)
    for da in (0.45, -0.45):
        d.line([x2, y2, x2 - 18 * math.cos(a - da), y2 - 18 * math.sin(a - da)], fill=col, width=4)

d.text((40, 25), 'Arcade Joystick (BLE + USB) – Hauptplatine (2D-Skizze, Vorschlag)', font=F(34), fill=BLK)
d.text((40, 70), 'Nicht maßstäblich. Zeigt Bauteile, Buchsen und Verbindungen, keine Leiterbahnen.', font=FN(24), fill=GRY)

# Power
box(60, 130, 330, 250, 'Versorgung 5 V', GRN)
for k, t in enumerate(['USB-C (16P, D+/D−, CC 5,1 k)', '  D+/D− → IO19/20 (HID)', 'IP5306-CK: Lader 2 A', '  + Boost 5 V (Spule 1 µH)', '1S-Akku (LiPo / 2× 18650)', 'Taster Ein/Aus, 470 µF an +5 V']):
    d.text((80, 175 + k * 33), t, font=FN(20), fill=BLK)

# ESP32
ex, ey = 60, 420
box(ex, ey, 300, 1000, 'ESP32-S3-WROOM-1', BLU, (235, 242, 255))
pins = ['LED-Daten  IO4', 'Taster 1  IO5', 'Taster 2  IO6', 'Taster 3  IO7', 'Taster 4  IO15', 'Taster 5  IO16', 'Taster 6  IO17',
        'Joy oben  IO8', 'Joy unten  IO9', 'Joy links  IO10', 'Joy rechts  IO11', 'Akku  IO1',
        'Retro DS  IO12', 'Retro SH  IO13', 'Retro ST  IO14', 'Retro RX1  IO18', 'Retro RX2  IO21', 'Ein/Aus  IO2', 'Retro OE  IO41']
for i, p in enumerate(pins):
    y = ey + 70 + i * 50
    d.text((ex + 280, y), p, font=FN(21), fill=BLK, anchor='rm')
    d.ellipse([ex + 292, y - 8, ex + 308, y + 8], fill=BLU)

# Level shifter + resistor in data line
lx, ly = 430, 470
box(lx, ly, 240, 100, '74AHCT125', ORG, (255, 245, 230))
d.text((lx + 120, ly + 70), '3,3 V → 5 V', font=FN(20), fill=BLK, anchor='mm')
line([(ex + 308, ey + 70), (lx, ey + 70)], RED)
line([(lx + 240, ey + 70), (720, ey + 70)], RED)
d.rectangle([720, ey + 57, 790, ey + 83], outline=RED, width=3)
d.text((755, ey + 110), '330 Ω', font=FN(20), fill=RED, anchor='mm')

# Pull-ups / RC block
px, py = 430, 640
box(px, py, 300, 420, 'Eingänge', GRY, (250, 250, 250))
d.text((px + 20, py + 60), 'je Eingang:', font=FN(22), fill=BLK)
d.text((px + 20, py + 95), '4,7 kΩ nach 3,3 V', font=FN(22), fill=BLK)
d.text((px + 20, py + 130), '100 nF nach GND', font=FN(22), fill=BLK)
d.text((px + 20, py + 175), '10 Stück', font=FN(22), fill=BLK)
d.text((px + 20, py + 210), '(6 Taster + 4 Joystick)', font=FN(20), fill=GRY)
d.text((px + 20, py + 260), 'Taster schaltet', font=FN(22), fill=BLK)
d.text((px + 20, py + 290), 'gegen GND (aktiv LOW)', font=FN(22), fill=BLK)
for i in range(1, 11):
    y = ey + 70 + i * 50
    line([(ex + 308, y), (px, min(max(y, py + 40), py + 400))], GRY, 2)

# Button sockets
sx0, sy = 880, 200
sw, sh, gap = 160, 330, 28
for i in range(6):
    x = sx0 + i * (sw + gap)
    box(x, sy, sw, sh, 'J%d' % (i + 1), BLK, (255, 255, 240))
    d.text((x + sw / 2, sy + 50), 'Taster %d' % (i + 1), font=FN(20), fill=GRY, anchor='mm')
    labels = ['1 +5V', '2 GND', '3 Taster', '4 DIN', '5 DOUT']
    cols = [GRN, BLK, BLU, RED, RED]
    for k, (t, c) in enumerate(zip(labels, cols)):
        yy = sy + 95 + k * 42
        d.ellipse([x + 15, yy - 9, x + 33, yy + 9], fill=c)
        d.text((x + 42, yy), t, font=FN(20), fill=c, anchor='lm')
    # jumper DIN-DOUT
    y4, y5 = sy + 95 + 3 * 42, sy + 95 + 4 * 42
    d.rectangle([x + 118, y4 - 12, x + 142, y5 + 12], outline=ORG, width=3)
    d.text((x + 130, y5 + 40), 'JP%d' % (i + 1), font=F(18), fill=ORG, anchor='mm')

# chain: data into J1 DIN, J(n) DOUT -> J(n+1) DIN
din_y, dout_y = sy + 95 + 3 * 42, sy + 95 + 4 * 42
line([(790, ey + 70), (850, ey + 70), (850, din_y), (sx0 + 15, din_y)], RED)
for i in range(5):
    x = sx0 + i * (sw + gap)
    nx = x + sw + gap
    line([(x + sw - 5, dout_y), (x + sw + gap / 2, dout_y), (x + sw + gap / 2, din_y), (nx + 15, din_y)], RED)
xl = sx0 + 5 * (sw + gap)
d.text((xl + sw + 15, dout_y), 'offen', font=FN(20), fill=GRY, anchor='lm')

# button wires to input block (bus)
by = sy + sh + 60
line([(sx0, by), (sx0 + 6 * (sw + gap) - gap, by)], BLU)
for i in range(6):
    x = sx0 + i * (sw + gap)
    line([(x + 18, sy + 95 + 2 * 42), (x - 8, sy + 95 + 2 * 42), (x - 8, by)], BLU, 2)
line([(sx0, by), (px + 300, py + 100)], BLU)
d.text((sx0 + 10, by + 15), '6 Tasterleitungen zum ESP32', font=FN(20), fill=BLU)

# power bus
pyb = sy - 40
line([(390, 250), (850, 250), (850, pyb), (sx0 + 6 * (sw + gap) - gap, pyb)], GRN)
d.text((sx0, pyb - 25), '+5 V und GND an alle Buchsen parallel', font=FN(20), fill=GRN)

# Joystick
jx, jy0 = 900, 700
box(jx, jy0, 300, 300, 'J7 Joystick', BLK, (255, 255, 240))
for k, t in enumerate(['1 oben', '2 unten', '3 links', '4 rechts', '5 GND']):
    yy = jy0 + 80 + k * 42
    d.ellipse([jx + 20, yy - 9, jx + 38, yy + 9], fill=BLU if k < 4 else BLK)
    d.text((jx + 50, yy), t, font=FN(21), fill=BLK, anchor='lm')
line([(jx, jy0 + 150), (px + 300, py + 300)], BLU)
d.text((jx + 150, jy0 + 275), 'JST GH 5-pol. (vorhanden)', font=FN(18), fill=GRY, anchor='mm')

# Notes
nx, ny = 1280, 630
box(nx, ny, 660, 500, 'Hinweise', BLK)
notes = ['• LED-Kette: ESP32 → J1 DIN, J1 DOUT → J2 DIN … J6.',
         '• DIN/DOUT nebeneinander: JP1–JP6 brücken 4–5,',
         '  wenn die Buchse leer ist (sonst Kettenende).',
         '• Reihenfolge J1…J6 = LED-Nummern im Code',
         '  (2 LEDs je Taster: J1 = 0+1, J2 = 2+3 …).',
         '• Tasterplatine: JST GH 5-pol.,',
         '  1 +5V, 2 GND, 3 Taster, 4 DIN, 5 DOUT.',
         '• Pegelwandler optional, wenn 3,3 V reicht.',
         '• Modul direkt + AP2112K 3,3 V, EN/BOOT/RESET.',
         '• Akku-Messung IO1 (ADC1, geht mit WLAN),',
         '  Teiler 100 k / 100 k.']
for i, t in enumerate(notes):
    d.text((nx + 25, ny + 65 + i * 38), t, font=FN(21), fill=BLK)

# Retro port (optional, socketed)
rx, ry = 430, 1150
box(rx, ry, 1650, 300, 'Retro-Port (optional – Sockel unbestückt = Funktion fehlt, Rest läuft)', ORG, (255, 248, 238))
d.rectangle([rx + 40, ry + 70, rx + 330, ry + 170], outline=BLK, width=3, fill='white')
d.text((rx + 185, ry + 100), '2× 74HC595 (DIP16)', font=F(20), fill=BLK, anchor='mm')
d.text((rx + 185, ry + 140), '3,3 V, Sockel', font=FN(20), fill=BLK, anchor='mm')
d.rectangle([rx + 420, ry + 70, rx + 710, ry + 170], outline=BLK, width=3, fill='white')
d.text((rx + 565, ry + 100), '3× SN7407N (DIP14)', font=F(20), fill=BLK, anchor='mm')
d.text((rx + 565, ry + 140), 'Open Collector, Sockel', font=FN(20), fill=BLK, anchor='mm')
arrow(rx + 330, ry + 120, rx + 420, ry + 120, ORG)
d.rectangle([rx + 800, ry + 55, rx + 1180, ry + 185], outline=BLK, width=3, fill=(255, 255, 240))
d.text((rx + 990, ry + 85), 'J8 Retro-Port (2×10)', font=F(20), fill=BLK, anchor='mm')
d.text((rx + 990, ry + 120), '16 Leitungen gegen GND', font=FN(20), fill=BLK, anchor='mm')
d.text((rx + 990, ry + 152), 'GND, Host-5V, RX1, RX2', font=FN(20), fill=BLK, anchor='mm')
arrow(rx + 710, ry + 120, rx + 800, ry + 120, ORG)
d.text((rx + 1210, ry + 70), 'Adapter je System:', font=F(20), fill=BLK)
for k, t in enumerate(['C64/Atari/Amiga DB9: nur Kabel', 'PC-Gameport DA15: + Widerstände', 'SNES/NES: + 74HC165', 'Mega Drive: + 74HC157']):
    d.text((rx + 1210, ry + 105 + k * 34), '• ' + t, font=FN(19), fill=BLK)
d.text((rx + 40, ry + 215), 'RX1/RX2: Latch/Select vom Rechner, über Spannungsteiler auf 3,3 V.', font=FN(20), fill=GRY)
d.text((rx + 40, ry + 250), 'Firmware wählt das Belegungsprofil.', font=FN(20), fill=GRY)
for i in range(12, 17):
    y = ey + 70 + i * 50
    line([(ex + 308, y), (rx, min(max(y, ry + 60), ry + 280))], ORG, 2)

im.save('/mnt/project-files/wp/10364/hardware/hauptplatine/hauptplatine-skizze.png')
print('ok')
