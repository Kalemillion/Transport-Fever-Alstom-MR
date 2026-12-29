import numpy as np
from courbes import rayon,proj
def Y(p,pts,y): 
    o,d=rayon(p,np.array(pts,float)); return np.round(o+d*((y-o[1])/d[:,1])[:,None],3)
def a5(q): return [(2400+x/3,1150+y/3) for x,y in q]
def b5(q): return [(3000+x/3,1200+y/3) for x,y in q]
def c5(q): return [(2000+x/3,1000+y/3) for x,y in q]
def r8(q): return [(x/3,1450+y/3) for x,y in q]
def g8(q): return [(300+x/3.2,1480+y/3.2) for x,y in q]
def Xa(p,pts,x):
    o,d=rayon(p,np.array(pts,float)); return np.round(o+d*((x-o[0])/d[:,0])[:,None],3)
def u5(q): return [(2400+x/3,1560+y/3) for x,y in q]
def l5(q): return [(2470+x/3.6,1310+y/3.6) for x,y in q]
def m5(q): return [(3000+x/4.5,1380+y/4.5) for x,y in q]
def k5(q): return [(1500+x/3,1100+y/3) for x,y in q]
def s8(q): return [(x/6,1520+y/6) for x,y in q]
# correction P005 : X mesuré -> réel au flanc (abouts de voitures, pas officiel de 18 m), appliquée par l'angle de visée
_o=rayon('P005',[(0,0)])[0]
_m=np.array([-109,-87.757,-85.956,-66.726,-65.568,-47.001,-46.011,-27.85,-27.071,-9.481,-8.574,20]); _v=np.array([-98.1,-81.455,-80.545,-63.455,-62.545,-45.455,-44.545,-27.455,-26.545,-9.455,-8.545,20])
def V(pts,y,zc=1):
    """P005, positions vraies : même direction de visée ramenée au flanc, corrigée, puis projetée au plan y."""
    q=Y('P005',pts,1.39); xf=np.interp(q[:,0],_m,_v); k=(_o[1]-y)/(_o[1]-1.39); x=_o[0]+(xf-_o[0])*k; r=(xf-_o[0])/(q[:,0]-_o[0]); dz=np.interp(q[:,0],_m,np.r_[.17,.183,.178,.126,.122,.072,.069,.047,.055,.024,.020,0]); z=_o[2]+(q[:,2]-dz-_o[2])*k
    return np.round(np.c_[x,z],3)
def x5(q): return [(2380+x/5,1290+y/5) for x,y in q]
def w5(q): return [(3000+x/3,1560+y/3) for x,y in q]
