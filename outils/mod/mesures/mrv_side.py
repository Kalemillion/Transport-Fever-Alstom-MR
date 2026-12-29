"""Mesure MRV sur la photo latérale SGP (off/5fe13334.jpg) : ajustement projectif 1D.
Inconnues : a,b,c (homographie 1D) et q (entraxe portes à cheval sur l'intercirculation) en unités p (entraxe interne)."""
import numpy as np
from scipy.optimize import least_squares
obs=dict(D1=1079.25,D2=1788,D3=2489,D4=3367.5,D5=4046,D6=4723,D7=5589,D8=6274.5,D9=6958.5)
order=list(obs); x=np.array([obs[k] for k in order])
def Xm(q): return np.array([0,1,2,2+q,3+q,4+q,4+2*q,5+2*q,6+2*q])-(3+q)
def f(t): a,b,c,q=t; return ((Xm(q)-(-0))*0+ (( (x-4046)/1000*a+b)/(1+c*(x-4046)/1000)) - Xm(q))
s=least_squares(f,[1.45,0,0,1.3]); a,b,c,q=s.x
print('a,b,c,q',s.x,'rms (en p)',np.sqrt(np.mean(s.fun**2)))
g=lambda u:(((u-4046)/1000*a+b)/(1+c*(u-4046)/1000))
marks=dict(joint_cabine_av=716.5,porte_av_bord=934.5,D2g=1646.5,D2d=1929.5,D4g=3229.5,D4d=3505.5,D5g=3910.5,D5d=4183,D6g=4586,D6d=4860,D7g=5450.5,D7d=5727,D9g=6819,D9d=7097.5,
 fin_c1=2866,deb_c2=2998,fin_c2=5089,deb_c3=5221,joint_cabine_ar=7309,nez_bas_ar=7444,nez_pare_ar=7370)
m={k:g(v) for k,v in marks.items()}
for k,v in m.items(): print(f'{k:18s}{v:8.4f} p')
pan=np.mean([m[i+'d']-m[i+'g'] for i in ('D2','D4','D5','D6','D7','D9')]); print('largeur 2 vantaux',pan,'p')
print('caisse intermédiaire',m['fin_c2']-m['deb_c2'],' interc.',m['deb_c2']-m['fin_c1'],m['deb_c3']-m['fin_c2'],' pas de voiture',2+q)
print('demi-rame arrière: D9->joint cabine',m['joint_cabine_ar']-g(6958.5),' joint->nez bas',m['nez_bas_ar']-m['joint_cabine_ar'])
print('avant: joint cabine -> D1',g(1079.25)-m['joint_cabine_av'])
L=2*(m['nez_bas_ar']); print('longueur nez-nez (symétrie) ',L,'p')
for p in (4.90,4.95,5.0,5.05): print(p,'m -> nez-nez',round(L*p,2),'caisse interm.',round((m['fin_c2']-m['deb_c2'])*p,2),'interc',round((m['deb_c2']-m['fin_c1'])*p,2),'2 vantaux',round(pan*p,3),'pas voiture',round((2+q)*p,2))
