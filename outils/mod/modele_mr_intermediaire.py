"""Voitures intermédiaires MR3V / MR6V, extérieur détaillé (ROADMAP, étape 4), et raccord entre voitures.
blender --background --python modele_mr_intermediaire.py -- remorque | motrice | raccord
Repère : X + vers la motrice d'extrémité de la même demi-rame. Caisse, portes et bogies : modele_mr_extremite.py. Mesures : P005, P007, P008 ; statut de chaque partie dans docs/modele/modeles_mr_intermediaires.md."""
import sys, os, math, numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy, modele_mr_extremite as E
from modele_mr_extremite import Lot, objet, sec, rr
def coffre(L,a,b,z0,z1,y,s=1,k='coffre',vis=0,fond=.02):
    L.boite(a,b,s*fond,s*y,z0,z1,k); L.boite(a+.02,b-.02,s*y,s*(y+.006),z0+.02,z1-.02,k); [L.disque((x,s*(y+.006),z),(0,s,0),.012,'acier',8,.006) for x in np.linspace(a+.12,b-.12,vis) for z in (z0+.07,z1-.07)]
def poignees(L,X,z,y,s=1): [L.tube([(x,s*(y+.006),z-.06),(x,s*(y+.04),z-.05),(x,s*(y+.04),z+.05),(x,s*(y+.006),z+.06)],.009,'joint',6) for x in X]
def cables(L,x0,x1,s=1):
    """Faisceau suspendu en guirlande sous la caisse."""
    for k in range(3): L.tube([(x0+(x1-x0)*t,s*(1.02-.05*k),.86-(.16+.02*k)*math.sin(math.pi*t)) for t in np.linspace(0,1,9)],.018,'caoutchouc',6)
    [L.tube([(x,s*1.05,.72+.10*(i%2)),(x,s*1.05,.93)],.016,'cvc',6) for i,x in enumerate(np.linspace(x0-.25,x1+.25,7))]
def coffre_toit(L,a,b,sens):
    """Coffre de toiture plat à fentes basses ; capots ronds sur le côté gauche seulement (vus sur P005, absents sur P008)."""
    z0,z1=3.675,3.900; y=.75; h=sens
    L.boite(a,b,-y,y,z0+.045,z1,'cvc',sauf='z'); L.boite(a+.03,b-.03,-y+.03,y-.03,3.60,z0+.05,'joint'); n=3; w=(b-a)/n
    for s in (1,-1):
        for i in range(n+1): x=min(max(a+i*w,a+.03),b-.03); L.boite(x-.03,x+.03,s*(y-.02),s*(y-.0005),3.60,z0+.045,'cvc')
        [L.disque((x,s*y,z1-.05),(0,s,0),.012,'joint',8,.004) for x in np.linspace(a+.12,b-.12,8)]
    c=a+(b-a)*.52 if h>0 else a+(b-a)*.48
    for m in (-.55,.42):
        x=c+m; q=[(x+.40*math.cos(t),3.660+.130*math.sin(t)) for t in np.linspace(0,math.pi,9)]; L.prisme([(u,y,z) for u,z in q],(0,.20,0),'grille','coffret')
def rail(L,a,b): L.boite(a,b,1.062,1.098,3.605,3.652,'coffret')
def toiture_remorque():
    L=Lot(); E.cvc(L); E.capot(L); rail(L,4.43,8.43); rail(L,-8.43,-4.30); E.joints_toit(L,(-7.52,-4.485,4.485,7.52)); L.miroir()
    coffre_toit(L,4.72,7.13,1); coffre_toit(L,-6.62,-4.37,-1); objet(L,'toiture','Roof',angle=30)
def toiture_motrice():
    """Vue de loin seulement (P005, 55 m) : positions à ± 0,3 m, formes reprises de la motrice d'extrémité."""
    L=Lot(); E.cvc(L); E.capot(L); rail(L,2.87,8.43); E.joints_toit(L,(-7.52,-4.485,4.485,7.52)); L.miroir()
    L.boite(3.62,4.92,-.60,-.02,3.63,3.800,'coffret'); L.boite(3.58,4.96,-.64,.02,3.800,3.815,'coffret'); L.boite(5.98,6.20,.78,.98,3.64,3.80,'barre')
    L.prisme([(-3.62,-.66,3.62),(-3.50,-.66,3.76),(-2.42,-.66,3.76),(-2.30,-.66,3.62)],(0,1.32,0),'cvc'); L.boite(-5.30,-4.10,-.62,.62,3.62,3.725,'coffret'); objet(L,'toiture','Roof',angle=30)
def dessous(motrice):
    """Côté gauche mesuré sur P005 et P007. Côté droit : deux volumes vus de très loin (voitures 4 et 5 de P005), ESTIMÉ."""
    L=Lot(); y=1.15
    if motrice:
        coffre(L,2.10,2.93,.25,.80,y,vis=2); coffre(L,2.96,3.80,.25,.80,y,vis=2); poignees(L,(2.75,3.12),.52,y); L.boite(3.84,4.28,.30,1.05,.40,.76,'chassis'); L.boite(.62,1.14,.60,1.05,.36,.62,'cvc'); L.boite(-3.0,.35,.02,.95,.20,.74,'joint'); [L.boite(x,x+.06,.95,.975,.22,.72,'coffre') for x in (-2.9,-1.4,.2)]; cables(L,.4,1.9)
        coffre(L,-3.78,-1.46,.22,.66,1.10,-1,vis=5); coffre(L,-.05,2.31,.20,.66,1.10,-1,vis=5); poignees(L,(.6,1.6),.45,1.10,-1); L.boite(-1.46,-.05,-.75,-.02,.30,.80,'joint'); cables(L,2.5,4.0,-1)
    else:
        coffre(L,1.60,3.50,.25,.865,y); [L.boite(x-.012,x+.012,y+.006,y+.03,a,a+.10,'joint') for x,a in ((2.16,.66),(3.24,.46),(2.20,.46))]; L.disque((2.74,y+.0065,.33),(0,1,0),.022,'joint',10,.001)
        L.boite(3.55,3.90,.55,1.02,.56,.75,'chassis'); L.boite(3.55,3.90,.55,1.02,.30,.50,'coffre'); L.boite(3.60,3.85,1.02,1.026,.34,.46,'chassis'); L.tube([(3.72,.60,.53),(3.72,1.0,.53)],.07,'chassis',12)
        L.boite(-3.30,-.62,.02,.92,.24,.78,'joint'); [L.boite(x,x+.10,.92,.95,.26,.76,'coffre') for x in (-3.0,-1.1)]; cables(L,-1.6,-.2); L.tube([(.95,1.02,.86),(.93,1.04,.62),(.80,1.02,.44),(.62,.98,.30)],.045,'chassis',8); L.boite(.10,1.0,.30,.90,.40,.82,'joint')
        coffre(L,-3.90,-1.89,.22,.66,1.10,-1,vis=4); coffre(L,.45,2.0,.20,.66,1.10,-1,vis=4); L.boite(-1.89,.45,-.75,-.02,.30,.80,'joint'); cables(L,2.4,3.9,-1)
    M_=E.accessoires(); M_.miroir(); L.ajoute(M_); objet(L,'dessous','Underframe',angle=35)
def pantographe():
    """Même appareil, du côté + : sur P005 le pied est à + 6,43 m, le genou tourné vers l'about."""
    E.pantographe()
    for n in ('pantographe_replie','pantographe_leve'):
        for v in bpy.data.objects[n].data.vertices: v.co.x*=-1; v.co.y*=-1
def raccord():
    """Entre deux voitures, origine au milieu, vide de 0,91 m. Côté − : cadre à crochets fixé à la voiture ; côté + : soufflet au ras de l'about. Mesuré sur P005 (voitures 1 et 2)."""
    d=E.G.v(E.G.MR6['intercirc'])/2; xp=-d+.325; L=Lot()
    ha=lambda e,z0,zh:[(1.33+e,z0),(1.345+e,1.5),(1.350+e,1.95),(1.335+e,2.6),(1.300+e,3.02),(1.265+e,3.16),(1.18+e,zh-.06),(1.05+e,zh),(0,zh+.02)]
    def cont(q,k,vers): L.grille([[(xp,*p) for p in q[0]],[(q[2],*p) for p in q[1]]],k,vers)
    O=[(1.365,.906),(1.383,1.387),(1.385,1.95),(1.372,2.6),(1.345,3.02),(1.325,3.22),(1.24,3.30),(1.10,3.36),(0,3.38)]; I=ha(-.14,1.0,3.24)
    fac=lambda c:(0,c[1],c[2]-2.2)
    for x,h in ((xp,1),(xp-.008,-1)): L.grille([[(x,*p) for p in O],[(x,*p) for p in I]],'chassis',(h,0,0)); L.poly([(x,0,.906),(x,*O[0]),(x,*I[0]),(x,0,1.0)],'chassis',(h,0,0))
    L.grille([[(xp,*p) for p in O],[(xp-.008,*p) for p in O]],'acier',fac)                # tranche claire de la tôle
    R=[(1.20,.95),(1.22,1.95),(1.20,2.7),(1.17,3.1),(1.08,3.24),(0,3.28)]; L.grille([[(-d,*p) for p in R],[(xp-.008,*p) for p in R]],'joint',fac)       # fond noir en retrait
    for z in (1.114,1.533,1.941,2.307,2.715,3.136):         # crochets
        w=float(np.interp(z,[p[1] for p in O[:6]],[p[0] for p in O[:6]])); L.boite(-d,xp-.008,1.18,w-.055,z-.014,z+.014,'chassis'); L.boite(xp-.05,xp-.008,w-.075,w-.012,z-.045,z+.045,'chassis')
    # soufflet : quatre plis
    X=np.linspace(xp,d,17); rg=[ha([-.13,-.085,-.050,-.085][i%4] if 0<i<16 else -.14,1.0,3.27) for i in range(17)]; L.grille([[(x,*p) for p in q] for x,q in zip(X,rg)],'caoutchouc',fac); L.grille([[(x,0,1.0) for x in X],[(x,*q[0]) for x,q in zip(X,rg)]],'caoutchouc',(0,0,-1))
    # couvre-joint clair du toit
    T=[(1.285,3.40),(1.285,3.455),(1.245,3.515),(1.17,3.565),(1.07,3.600),(.60,3.668),(0,3.692)]; L.grille([[(-d,*p) for p in T],[(d-.012,*p) for p in T]],'cvc',(0,.6,1)); B=[(1.280,3.40),(1.08,3.30),(.95,3.30),(0,3.32)]; L.grille([[(-d,*p) for p in B],[(d-.012,*p) for p in B]],'cvc',(0,0,-1))
    for x,h in ((-d,-1),(d-.012,1)): L.poly([(x,*p) for p in T]+[(x,*p) for p in B[::-1]],'cvc',(h,0,0))
    J=[(1.330,3.30),(1.318,3.40),(1.285,3.485),(1.18,3.40),(1.08,3.30)]; L.grille([[(-d+.07,*p) for p in J[:3]],[(xp+.03,*p) for p in J[:3]]],'cvc',(0,1,.3)); [L.poly([(x,*p) for p in J],'cvc',(h,0,0)) for x,h in ((-d+.07,-1),(xp+.03,1))]; L.poly([(-d+.07,*J[0]),(xp+.03,*J[0]),(xp+.03,*J[-1]),(-d+.07,*J[-1])],'cvc',(0,0,-1))      # joue côté cadre
    L.prisme([(xp-.12,1.262,3.34),(xp+.02,1.262,3.34),(xp+.02,1.262,3.44),(xp-.05,1.262,3.52),(xp-.12,1.262,3.52)],(0,.085,0),'cvc','chassis'); L.disque((xp-.05,1.347,3.43),(0,1,0),.02,'joint',10,.004)
    # passage intérieur : ouverture mesurée sur P002, parois supposées
    P=E.PASSAGE; L.grille([[(-d,*p) for p in P],[(d,*p) for p in P]],'grille',lambda c:(0,-c[1],2-c[2])); L.poly([(-d,0,1.10),(d,0,1.10),(d,.80,1.10),(-d,.80,1.10)],'sol',(0,0,1))
    L.miroir(); objet(L,'raccord','Intercirculation',angle=35)
if __name__=='__main__':
    q=E.arg[0]
    if q=='raccord': E.VOIT.name='MR_J'; raccord(); E.finir('MR_raccord.blend','Raccord entre voitures MR3V / MR6V.')
    else:
        m=q=='motrice'; E.regle('I'); E.VOIT.name='MR_M' if m else 'MR_R'; E.caisse(); E.portes(); (toiture_motrice if m else toiture_remorque)(); m and pantographe(); dessous(m)
        E.toles('av',1,True); E.toles('ar',-1); E.bogie(1,-6.0,0); E.bogie(2,6.0,0); E.interieur('M' if m else 'R'); E.finir(f'MR_{"motrice_intermediaire" if m else "remorque"}.blend',f'{"Motrice" if m else "Remorque"} intermédiaire MR3V / MR6V, extérieur détaillé.')
