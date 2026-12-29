"""Bogie et dessous, côté droit : rame voisine de P010, recalée (position et lacet) sur ses portes, son joint de cabine et ses joints de jupe."""
import numpy as np
from scipy.optimize import least_squares
from courbes import proj,rayon
O=np.array([3900,2950]); sec=lambda z:np.interp(z,[.94,1.098,1.39],[1.349,1.358,1.372])
A=[(5.0625,1.10,808,150),(6,1.10,1090,128),(6.9375,1.10,1416,103),(7.79,.94,1783,172),(7.79,1.098,1760,75),(4.48,1.098,661,165),(4.48,.94,662,235)]
def T(v,X): c,s=np.cos(v[3]),np.sin(v[3]); X=np.asarray(X,float); return np.c_[v[0]+c*X[:,0]-s*X[:,1],v[1]+s*X[:,0]+c*X[:,1],v[2]+X[:,2]]
uv=np.array([a[2:] for a in A])+O; f=lambda v:(proj('P010',T(v,[(a[0],-sec(a[1]),a[1]) for a in A]))-uv).ravel()
s=min((least_squares(f,[a,b,0,0]) for a in (-3,0,3) for b in (4,6,8)),key=lambda q:q.cost); v=s.x; print(v.round(4),np.abs(f(v)).round(1))
def m(pts,y):
    o,d=rayon('P010',np.array(pts,float)+O); c,sn=np.cos(v[3]),np.sin(v[3]); R=np.array([[c,-sn,0],[sn,c,0],[0,0,1]]); o2=(o-v[:3])@R; d2=d@R; q=o2+d2*((y-o2[1])/d2[:,1])[:,None]; return [(round(a-6,3),round(b,3)) for a,_,b in q]
for n,y,p in [('roue AR contact/centre moyeu',-.79,[(975,655),(1090,520),(840,560)]),('roue AV',-.79,[(1755,705),(1880,650),(1600,600)]),('boite AR (axe)',-1.12,[(795,460)]),('boite AR contour',-1.1,[(775,430),(870,425),(780,520),(880,540)]),
 ('amort. incliné',-1.10,[(945,285),(985,283),(990,470),(1015,490)]),('coffret gris',-1.2,[(1062,425),(1160,420),(1070,512),(1168,512)]),('coffret gris arr',-1.0,[(1215,405),(1225,505)]),('amort vertical',-1.18,[(1215,285),(1240,280),(1245,560),(1270,600)]),('tige',-1.15,[(1315,205),(1325,290),(1330,440)]),
 ('soufflet air blanc',-.98,[(1055,290),(1185,300),(1120,335)]),('soufflet bas',-.98,[(1050,335),(1310,335),(1130,395)]),('longeron',-1.0,[(870,375),(980,375),(1030,440),(1290,405),(1325,370),(1390,375),(1830,370)]),('coffret av bogie',-1.2,[(1505,435),(1585,430),(1505,565),(1595,565)]),
 ('coffret nez bogie face',-1.075,[(1850,410),(1930,407),(1860,555),(1940,555)]),('coffre 1',-1.22,[(50,325),(355,318),(65,498),(375,505)]),('coffre 2',-1.22,[(375,365),(590,362),(380,505),(625,500)]),('rail gris sous caisse',-1.25,[(35,290),(400,270),(40,318),(400,303)]),('platine articulation',-1.25,[(1710,205),(1810,175),(1790,290)]),('ressort primaire',-1.03,[(1630,390),(1745,385),(1640,430)]),('coussinet',-1.05,[(1360,410),(1350,495)])]: print(n,m(p,y))
