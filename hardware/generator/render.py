# Rendert Ober- und Unterseite einer Platine als PNG (zugeschnitten, Bestueckungsdruck obenauf): python3 render.py <pcb> <praefix>
import subprocess, sys
import cairosvg
from PIL import Image, ImageChops, ImageOps
pcb, out = sys.argv[1:3]

def layer_png(layers, extra, name):
    svg = '%s-%s.svg' % (out, name)
    subprocess.run(['kicad-cli', 'pcb', 'export', 'svg', '-l', layers, '--exclude-drawing-sheet', *extra, '-o', svg, pcb],
                   check=True, capture_output=True)
    png = svg[:-4] + '.png'
    cairosvg.svg2png(url=svg, write_to=png, output_width=4000, background_color='white')
    return Image.open(png).convert('RGB')

for side, s, extra in (('oben', 'F', []), ('unten', 'B', ['--mirror'])):
    base = layer_png('Edge.Cuts,%s.Mask,%s.Cu' % (s, s), extra, side + '-cu')
    silk = layer_png('Edge.Cuts,%s.SilkS' % s, extra, side + '-silk')
    mask = ImageOps.invert(silk.convert('L')).point(lambda v: 255 if v > 12 else 0)
    im = Image.composite(Image.new('RGB', silk.size, 'white'), base, mask)
    bb = ImageOps.invert(im).getbbox()
    im = im.crop((bb[0] - 15, bb[1] - 15, bb[2] + 15, bb[3] + 15))
    im.thumbnail((900, 900))
    im.save('%s-%s.png' % (out, side))
    print('%s-%s.png' % (out, side))
