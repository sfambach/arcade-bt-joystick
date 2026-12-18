# Placement sketch (top view) of main board 100x60 + retro add-on 35x60, not a real layout.
from PIL import Image, ImageDraw, ImageFont
S, M = 9, 60
W, H = int(135 * S + 2 * M), int(60 * S + 2 * M + 140)
im = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(im)
F = lambda n: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', n)
def r(x, y, w, h, fill, text='', fs=15, outline='black'):
    X, Y = M + x * S, M + 70 + y * S
    d.rectangle([X, Y, X + w * S, Y + h * S], fill=fill, outline=outline, width=2)
    if text:
        d.multiline_text((X + w * S / 2, Y + h * S / 2), text, fill='black', font=F(fs), anchor='mm', align='center')
def hole(x, y):
    X, Y = M + x * S, M + 70 + y * S
    d.ellipse([X - 4 * S, Y - 4 * S, X + 4 * S, Y + 4 * S], outline='#999', width=1)
    d.ellipse([X - 1.6 * S, Y - 1.6 * S, X + 1.6 * S, Y + 1.6 * S], fill='white', outline='black', width=2)
d.text((M, 15), 'Arcade-Joystick #10364 – Platzierungsskizze (Draufsicht, Maßstab 9 px/mm), Entwurf', font=F(22), fill='black')
d.text((M, 45), 'oben = hinten (Scharnierseite), unten = vorne (Verschluss); links Gehäusewand, rechts Joystick-Bereich', font=F(16), fill='#444')
r(0, 0, 100, 60, '#e8f5e9', ''); r(100, 0, 35, 60, '#fff3e0', '')
for x, y in [(4, 4), (96, 4), (4, 56), (96, 56), (131, 4), (131, 56)]: hole(x, y)
r(40, -2, 9, 8, '#90caf9', 'USB-C', 13)
r(39, 8, 12, 5, '#bbdefb', 'USBLC6\n2× 5k1', 11)
r(8, 8, 12, 9, '#ffcc80', 'IP5306\n+ Loch', 12); r(21, 8, 8, 8, '#ffe0b2', 'L1', 13); r(30, 8, 8, 10, '#ffe0b2', 'Elko\n470µ', 11)
r(8, 18, 21, 6, '#fff8e1', 'C1–C9, R1–R7, Q1', 11)
r(56, 0, 18, 25.5, '#ce93d8', '\nESP32-S3\nWROOM-1\n+ Loch', 12)
r(56, 0, 18, 6, '#f3e5f5', 'Antenne am Rand', 9)
r(76, 8, 10, 8, '#e1bee7', 'AP2112K\nC40–43', 10)
r(13, -1.5, 7, 7, '#eee', 'Ein/Aus\n→ hinten', 9)
r(30, 28, 26, 4, '#c5e1a5', 'RN1 SIP-11 10× 4k7', 11)
r(30, 33, 26, 4, '#dcedc8', 'C20–C29 100n', 11)
r(60, 28, 12, 8, '#b2dfdb', 'U4 74AHCT125\n(SOIC-14)', 11)
r(76, 18, 6, 5, '#eee', 'RESET', 9); r(83, 18, 6, 5, '#eee', 'BOOT', 9)
r(10, 26, 8, 7, '#ef9a9a', 'Akku\n+ −', 10)
# Sockets turned 90 degrees and side by side: pin n of every socket on one line, so +5V and GND
# run as straight rails through all of them and DOUT of one socket sits next to DIN of the next.
for i in range(7):
    x = 8 + i * 11
    r(x, 40, 6, 12, '#fff59d', '', 10)
    if i < 6:
        r(x + 6.4, 42.7, 3.2, 4.4, '#eee', '', 8)
        d.text((M + (x + 8) * S, M + 70 + 39 * S), 'JP%d' % (i + 1), font=F(10), fill='black', anchor='mm')
    d.text((M + (x + 3) * S, M + 70 + 53.5 * S), 'J%d' % (i + 1) if i < 6 else 'J7 Joy', font=F(12), fill='black', anchor='mm')
    for k in range(5):
        X, Y = M + (x + 3) * S, M + 70 + (41.5 + k * 2.25) * S
        d.ellipse([X - 3, Y - 3, X + 3, Y + 3], fill='black')
P = lambda x, y: (M + x * S, M + 70 + y * S)
DOUT_Y, DIN_Y = 43.75, 46.0
for i in range(6):
    x = 8 + i * 11
    # DOUT of socket n to the upper jumper pin and on to DIN of socket n+1 (the "S"), DIN of socket n to the lower jumper pin
    d.line([P(x + 3, DOUT_Y), P(x + 10.3, DOUT_Y), P(x + 10.3, DIN_Y), P(x + 14 if i < 5 else x + 10.3, DIN_Y)], fill='#ef6c00', width=3)
    d.line([P(x + 3, DIN_Y), P(x + 8, DIN_Y)], fill='#6a1b9a', width=3)
    for y in (DOUT_Y, DIN_Y):
        X, Y = P(x + 8, y); d.ellipse([X - 4, Y - 4, X + 4, Y + 4], fill='black')
X, Y = P(4.6, DIN_Y); d.text((X, Y), 'IN', font=F(11), fill='#6a1b9a', anchor='rm')
X, Y = P(4.6, DOUT_Y); d.text((X, Y), 'OUT', font=F(11), fill='#ef6c00', anchor='rm')
X, Y = P(4.6, 41.5); d.text((X, Y), 'SW', font=F(11), fill='black', anchor='rm')
for k, (name, col) in enumerate([('GND', '#1565c0'), ('+5V', '#d32f2f')]):
    Y = M + 70 + (50.5 - k * 2.25) * S
    d.line([M + 9 * S, Y, M + (77 if k == 0 else 66) * S, Y], fill=col, width=3)
    d.text((M + (8 + k * 30) * S, M + 70 + 37 * S), name + (' Pin 1 durchgeschleift (J1–J7)' if k == 0 else ' Pin 2 durchgeschleift (J1–J6)'), font=F(12), fill=col)
r(97, 18, 6, 14, '#ffab91', 'J8\n2×5', 11)
r(104, 8, 12, 20, '#ffe0b2', '2× 595\n(SOIC)', 11); r(118, 8, 12, 20, '#ffe0b2', '3× 7407\n(SOIC)', 11)
r(104, 32, 26, 6, '#fff3e0', 'Teiler, C', 11)
r(104, -2, 20, 9, '#ffab91', 'J2 Retro 2×10\n→ Kabel hinten', 10)
d.text((M, H - 60), 'Grün: Hauptplatine 100 × 60 mm · Orange: Retro-Zusatzplatine 35 × 60 mm (optional) · Kreise: M3 mit Ø 8 mm Auflage ohne Bauteile', font=F(15), fill='black')
d.text((M, H - 35), 'Unter beiden Platinen: Akkurahmen mit LiPo 606090. Akkukabel von unten durch, oben an „Akku + −“ verlötet. Lage der Teile vorläufig, das echte Layout folgt.', font=F(15), fill='black')
im.save('layout-skizze.png')
