"""Aménagement intérieur des voitures MR3V / MR6V : places assises et voyageurs debout. Sans dépendance ; sert au modèle Blender et au mod.
Repère de la voiture : X + vers le nez (E) ou vers la motrice d'extrémité (R, M), Y + à gauche, origine au centre de la porte 2, Z 0 = rail.
E : motrice d'extrémité, relevé sur P002 et P003 (caméras calées). R : remorque, disposition lue sur la vidéo V005 et confirmée par P004, cotes reprises de E. M : motrice intermédiaire, HYPOTHÉTIQUE, copie de R."""
PLANCHER=1.10; PAS=.51; MUR=1.285                                    # MUR : demi-largeur au dos des sièges longitudinaux
BLEUS=((-1.77,1),(-.03,-1),(.03,1),(1.77,-1))                       # dos des sièges doubles par rapport au centre de la travée, sens du regard
ROUGES=dict(E={-3:(1,[-4.275+PAS*i for i in range(6)],None),3:(-1,[3.335,3.845,4.355],(1.395,3.08))},
            R={-3:(1,[-4.355,-3.845,-3.335],(-3.08,-1.395)),3:(-1,[3.335,3.845,4.355],(1.395,3.08))})
ROUGES['M']=ROUGES['R']                                               # travée -> (côté y du banc rouge, centres des places, panneau d'appui)
def bouts(t): return (-1,) if t=='E' else (-1,1)
COINS=(7.68,8.19)                                                     # centres des places d'about, |x|
def places(t):
    """(x, y, angle °, couleur, genre) ; point d'assise : 0,20 m devant le dossier."""
    r=[]
    for bx,(c,X,_) in ROUGES[t].items():
        r+=[(x,c*(MUR-.32),-90*c,'rouge','longitudinal') for x in X]
        r+=[(bx+o+d*.33,-c*y,0 if d>0 else 180,'bleu','transversal') for o,d in BLEUS for y in (.54,1.04)]
    for h in bouts(t): r+=[(h*x,s*(MUR-.32),-90*s,'bleu','about') for x in COINS for s in (1,-1)]
    return r
def debout(t):
    """(x, y, angle °) : autour des barres centrales, hors du débattement des portes ; quelques-uns dans le couloir."""
    r=[(p+x,y,a) for p in (-6,0,6) for x,y,a in ((-.42,.30,-35),(.45,-.36,150),(.10,.62,-100))]; return r+[(-3.05,.12,170),(3.1,-.10,10)]
Z_SIEGE,Z_DEBOUT=1.105,1.10                                           # origine d'un voyageur assis : 0,40 m sous le coussin
