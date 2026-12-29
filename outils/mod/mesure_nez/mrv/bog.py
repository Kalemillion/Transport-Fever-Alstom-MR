exec(open('ortho.py',encoding='utf8').read().split('def bout')[0].replace("im=np.asarray","im=0;_=np.asarray"))
Xc=g(4032); 
for D in (28.,33.,38.):
    k=lambda px:Xc*p+(g(px)*p-Xc*p)*(1+.42/D)   # plan extérieur des roues, 0,42 m derrière le flanc
    print(D,'voiture 1 : roues',[round(k(q)-14.98,2) for q in (5370,5701.5,6792,7124)],'voiture 2',[round(k(q),2) for q in (3175,3519)])
from surf_mrv import rayon; import numpy as np
