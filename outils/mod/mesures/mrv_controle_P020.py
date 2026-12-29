"""Contrôle indépendant de la remorque MRV sur la photo P020 (Poly18-Sep26, Jmex, CC0) : points pris sur la limite bleu/blanc, loi projective à une dimension."""
import numpy as np
from scipy.optimize import least_squares
# position réelle supposée (m), abscisse image (px, agrandissement x3)
P=[('about gauche',-6.98,232),('petite baie g.',-6.46,372),('petite baie d.',-5.88,530),('porte 1 g.',-5.525,648),('porte 1 centre',-4.6,905),('porte 1 d.',-3.675,1152),('baie 1 g.',-3.03,1312),('baie 1 d.',-1.47,1735),('porte 2 centre',0,2127),('porte 2 d.',.925,2382),('baie 2 g.',1.47,2532),('baie 2 d.',3.03,2940),('porte 3 g.',3.675,3088),('porte 3 centre',4.6,3323),('porte 3 d.',5.525,3558),('petite baie g.',5.88,3670),('petite baie d.',6.46,3810),('about droit',6.98,3945)]
X=np.array([p[1] for p in P]); u=np.array([p[2] for p in P],float)
inv=lambda q,u:(q[0]*u+q[1])/(q[2]*u+1)
f=least_squares(lambda q:inv(q,u/1000)-X,[3.7,-7.5,0]); e=inv(f.x,u/1000)-X
print(f'écart quadratique moyen {1000*np.sqrt((e**2).mean()):.0f} mm, maximum {1000*abs(e).max():.0f} mm'); [print(f'{p[0]:16s} {p[1]:7.3f} {1000*x:6.0f} mm') for p,x in zip(P,e)]
# entraxe laissé libre, la caisse (13,96 m) servant d'échelle
a=[0,17]; c=[4,8,13]; g=least_squares(lambda q:np.r_[(inv(q,u[a]/1000)-X[a])*3,inv(q,u[c]/1000)-np.array([-q[3],0,q[3]])],[3.7,-7.5,0,4.6]); print(f'entraxe des portes laissé libre : {g.x[3]:.3f} m (étude 4,95 ; dossier 4,60)')
