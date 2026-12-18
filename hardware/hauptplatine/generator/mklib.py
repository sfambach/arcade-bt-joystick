# Box symbols for the main board (KiCad 7 symbol library), written as plain s-expressions.
import sys
from sexpr import Sym, dump

def eff(hide=False):
    e = [Sym('effects'), [Sym('font'), [Sym('size'), 1.27, 1.27]]]
    if hide:
        e.append(Sym('hide'))
    return e

def box(name, ref, left, right, fp, top=(), bottom=()):
    """left/right/top/bottom: lists of (number, name, type) or None for a gap."""
    rows = max(len(left), len(right))
    w = max([len(n[1]) for n in left + right if n] + [4]) * 1.27 * 2 + 5.08
    w = round(w / 2.54) * 2.54
    if top or bottom:
        w = max(w, (max(len(top), len(bottom)) + 1) * 2.54)
    h = (rows + 1) * 2.54
    y0 = h / 2
    body = [Sym('symbol'), name + '_0_1',
            [Sym('rectangle'), [Sym('start'), -w / 2, y0], [Sym('end'), w / 2, -y0],
             [Sym('stroke'), [Sym('width'), 0.254], [Sym('type'), Sym('default')]],
             [Sym('fill'), [Sym('type'), Sym('background')]]]]
    pins = [Sym('symbol'), name + '_1_1']

    def pin(num, pname, typ, x, y, ang):
        pins.append([Sym('pin'), Sym(typ), Sym('line'), [Sym('at'), x, y, ang], [Sym('length'), 2.54],
                     [Sym('name'), pname, eff()], [Sym('number'), num, eff()]])
    for i, p in enumerate(left):
        if p:
            pin(p[0], p[1], p[2], -w / 2 - 2.54, y0 - 2.54 * (i + 1), 0)
    for i, p in enumerate(right):
        if p:
            pin(p[0], p[1], p[2], w / 2 + 2.54, y0 - 2.54 * (i + 1), 180)
    def col(i, n):
        return round((-w / 2 + w * (i + 1) / (n + 1)) / 2.54) * 2.54
    for i, p in enumerate(top):
        if p:
            pin(p[0], p[1], p[2], col(i, len(top)), y0 + 2.54, 270)
    for i, p in enumerate(bottom):
        if p:
            pin(p[0], p[1], p[2], col(i, len(bottom)), -y0 - 2.54, 90)
    return [Sym('symbol'), name, [Sym('in_bom'), Sym('yes')], [Sym('on_board'), Sym('yes')],
            [Sym('property'), 'Reference', ref, [Sym('at'), 0, y0 + 3.81, 0], eff()],
            [Sym('property'), 'Value', name, [Sym('at'), 0, -y0 - 3.81, 0], eff()],
            [Sym('property'), 'Footprint', fp, [Sym('at'), 0, 0, 0], eff(True)],
            [Sym('property'), 'Datasheet', '~', [Sym('at'), 0, 0, 0], eff(True)],
            body, pins]

P, B, I, O, OC, NC = 'power_in', 'bidirectional', 'input', 'output', 'open_collector', 'no_connect'
J1 = ['3V3', '3V3', 'RST', '4', '5', '6', '7', '15', '16', '17', '18', '8', '3', '46', '9', '10', '11', '12', '13', '14', '5V', 'G']
J3 = ['G', 'TX', 'RX', '1', '2', '42', '41', '40', '39', '38', '37', '36', '35', '0', '45', '48', '47', '21', '20', '19', 'G', 'G']

def io(n):
    return n if not n.isdigit() else 'IO' + n

devkit = box('ESP32-S3-DevKitC-1', 'U',
             [(str(i + 1), io(n), P if n in ('3V3', 'G', '5V') else B) for i, n in enumerate(J1)],
             [(str(i + 23), io(n), P if n == 'G' else B) for i, n in enumerate(J3)],
             'hauptplatine:ESP32-S3-DevKitC-1')
ip5306 = box('IP5306', 'U',
             [('1', 'VIN', P), ('5', 'KEY', I), None, ('2', 'LED1', O), ('3', 'LED2', O), ('4', 'LED3', O)],
             [('8', 'VOUT', 'power_out'), ('7', 'SW', 'passive'), ('6', 'BAT', P), None, None, ('9', 'GND', P)],
             'Package_SO:SOIC-8-1EP_3.9x4.9mm_P1.27mm_EP2.29x3mm')
ahct125 = box('74AHCT125', 'U',
              [('2', '1A', I), ('1', '~{1OE}', I), ('5', '2A', I), ('4', '~{2OE}', I), ('9', '3A', I), ('10', '~{3OE}', I), ('12', '4A', I), ('13', '~{4OE}', I)],
              [('3', '1Y', O), None, ('6', '2Y', O), None, ('8', '3Y', O), None, ('11', '4Y', O), None],
              'Package_DIP:DIP-14_W7.62mm_Socket', top=[('14', 'VCC', P)], bottom=[('7', 'GND', P)])
sn7407 = box('SN7407N', 'U',
             [('1', '1A', I), ('3', '2A', I), ('5', '3A', I), ('9', '4A', I), ('11', '5A', I), ('13', '6A', I)],
             [('2', '1Y', OC), ('4', '2Y', OC), ('6', '3Y', OC), ('8', '4Y', OC), ('10', '5Y', OC), ('12', '6Y', OC)],
             'Package_DIP:DIP-14_W7.62mm_Socket', top=[('14', 'VCC', P)], bottom=[('7', 'GND', P)])
hc595 = box('74HC595', 'U',
            [('14', 'SER', I), ('11', 'SRCLK', I), ('12', 'RCLK', I), ('13', '~{OE}', I), ('10', '~{SRCLR}', I), None, None, None],
            [('15', 'QA', O), ('1', 'QB', O), ('2', 'QC', O), ('3', 'QD', O), ('4', 'QE', O), ('5', 'QF', O), ('6', 'QG', O), ('7', 'QH', O), ('9', "QH'", O)],
            'Package_DIP:DIP-16_W7.62mm_Socket', top=[('16', 'VCC', P)], bottom=[('8', 'GND', P)])
lib = [Sym('kicad_symbol_lib'), [Sym('version'), 20220914], [Sym('generator'), Sym('kicad_symbol_editor')],
       devkit, ip5306, ahct125, sn7407, hc595]
open(sys.argv[1], 'w').write(dump(lib) + '\n')
print('ok')
