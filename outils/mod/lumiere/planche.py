"""Planches de l'éclairage : python planche.py SORTIE -> carte_lux.png (plans vus de dessus) et vues.jpg (écran à gauche, oeil habitué à droite)"""
import sys, json, numpy as np
from PIL import Image, ImageDraw, ImageFont
O = sys.argv[1]; D = np.load(O + '/lux.npz'); B = json.load(open(O + '/bilan.json', encoding='utf-8'))
C = [(0, (22, 22, 90)), (100, (40, 105, 225)), (150, (50, 190, 95)), (200, (240, 220, 60)), (300, (225, 50, 40))]
def col(v): return np.stack([np.interp(v, [a for a, _ in C], [b[i] for _, b in C]) for i in range(3)], -1).astype('uint8')
F = lambda n: ImageFont.truetype('arial.ttf', n); E = 110      # pixels par mètre
N = sorted({k.split('_')[0] for k in D.files}, key=int); H = 90 + sum(int(D[i+'_cadre'][2]*2*E) + 62 for i in N) + 70; W = 1860; im = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(im)
d.text((30, 18), f"{B['rame'].upper()} : lux à 80 cm du sol, {B['kelvins']:.0f} K (Blender, vu de dessus)", fill='black', font=F(32)); y = 80
for i in N:
    a, l = D[i+'_lux'], D[i+'_libre']; c = col(a); c[~l] = 205; x0, x1, dy = D[i+'_cadre']; p = Image.fromarray(c[::-1]).resize((int((x1-x0)*E), int(2*dy*E)), Image.NEAREST); z = B['zones'][str(D[i+'_nom'])]
    d.text((30, y), f"{D[i+'_nom']} : moyenne {z['moyenne']:.0f} lux, 5 % des points sous {z['p5']:.0f}, maximum {z['max']:.0f}", fill='black', font=F(22)); im.paste(p, (30, y+30)); y += p.height + 62
g = Image.fromarray(np.tile(col(np.linspace(0, 300, 900))[None], (22, 1, 1))); im.paste(g, (30, y)); [d.text((30+v*3-14, y+26), str(v), fill='black', font=F(20)) for v in (0, 50, 100, 150, 200, 250, 300)]; d.text((960, y), 'lux ; gris : dossier, cloison ou armoire', fill='black', font=F(20)); im.save(O + '/carte_lux.png')
V = ['intermediaire_debout', 'tete_debout', 'vers_avant', 'rame']; w, h = 960, 600; im = Image.new('RGB', (2*w+10, len(V)*(h+10)+44), 'white'); d = ImageDraw.Draw(im); d.text((12, 8), 'Vue brute', fill='black', font=F(26)); d.text((w+22, 8), 'Oeil habitué à la lumière du train', fill='black', font=F(26))
for j, v in enumerate(V):
    for k, s in enumerate(('ecran', 'oeil_habitue')): im.paste(Image.open(f'{O}/{v}_{s}.png').convert('RGB').resize((w, h), Image.LANCZOS), (k*(w+10), 44+j*(h+10)))
im.save(O + '/vues.jpg', quality=90)
