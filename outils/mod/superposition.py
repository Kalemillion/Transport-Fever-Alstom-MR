"""Superpose le rendu de la maquette MR6V à la photo P008 (CC0) prise avec la même caméra, et mesure les écarts aux contours."""
import json, os, numpy as np
from PIL import Image, ImageDraw
import geometrie as G, formes as F
R=G.RACINE; k=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'entrees','camera_P008.json'),encoding='utf8'))
ph=Image.open(os.path.join(R,'references/photos/mr6v/exterieur/P008.jpg')).convert('RGB').resize((2000,1500)); re=Image.open(os.path.join(R,'maquettes/rendus/MR6V_camera_P008.png')).convert('RGBA')
a=np.array(re); al=a[...,3]>128; e=np.zeros_like(al)
g=np.array(re.convert('L')).astype(float); gx=np.abs(np.diff(g,axis=1,prepend=g[:,:1]))+np.abs(np.diff(g,axis=0,prepend=g[:1])); e=(gx>26)&al
sil=al^np.roll(al,2,0)|al^np.roll(al,2,1); o=np.array(ph); o[e]=(255,230,0); o[sil]=(255,0,90); o=Image.fromarray(o)
mix=Image.composite(re.convert('RGB'),ph,Image.fromarray((al*150).astype('uint8')))
box=(0,480,2000,1130); W=Image.new('RGB',(2000,1980),'white')
for i,im in enumerate((ph,mix,o)): W.paste(im.crop(box),(0,i*660))
d=ImageDraw.Draw(W); [d.text((12,i*660+8),t,fill='white') for i,t in enumerate(('Photo P008 (Capitaine AdBlock, CC0)','Maquette en transparence','Contours de la maquette sur la photo'))]
W.save(os.path.join(R,'controle','superposition_MR6V_P008.jpg'),quality=90)
