"""Aménagement intérieur des voitures MRV (ligne 18) : places assises et voyageurs debout. Sans dépendance ; sert au modèle Blender et au mod.
Repère de la voiture : X + vers le nez, Y + à gauche, origine au centre de la porte 2, Z 0 = rail. E : motrice, R : remorque (symétrique par rapport à son centre).
Relevé sur P011 à P014 (caméras calées), I-19 et I-20 (mesure seulement). Attribution : numéro R4005-2 lu sur P013, autocollants de vitres de P016 pour P011 et P014."""
PLANCHER=1.10; TRAVEE=2.30; DOS=.80; MUR=1.150                      # DOS : milieu des dossiers face à face, depuis le centre de la travée
# (sens x de la travée, côté y) -> module. double : 2 + 2 face à face ; seul : 1 + 1 ; ufr : place fauteuil et 2 sièges ; appui : deux appuis verts et leur console
MODULES=dict(E={(1,1):'ufr',(1,-1):'seul',(-1,1):'seul',(-1,-1):'double'},R={(-1,1):'appui',(-1,-1):'double',(1,1):'double',(1,-1):'appui'})
COULOIR=dict(E='s_bleu',R='s_rouge')                                  # place côté couloir des doubles : bleue sur P011, rouge sur P012 et P013
Y_DOUBLE=(.405,.890); Y_SEUL=(.93,); X_UFR=(.50,.97)                  # centres des places
def bancs(t):
    """(bout, côté y, tissu, centres |x|, coussin de dos |x|, anneau |x|) : bancs d'about ; en regardant vers le bout, vert à gauche et bleu à droite, sauf à l'avant, tout vert"""
    f=(5.78,6.42),(5.72,6.80),5.99; g=(5.75,6.34),(5.72,6.75),5.90      # anneau mesuré sur P012 : 5,96 à 6,05 (motrice), 5,84 (remorque)
    r=[(-1,-1,'s_vert',*(f if t=='E' else g)),(-1,1,'s_bleu',*(f if t=='E' else g))]
    return r+([(1,s,'s_vert',(5.80,6.28),(5.62,6.49),6.05) for s in (1,-1)] if t=='E' else [(1,1,'s_vert',*g),(1,-1,'s_bleu',*g)])
def places(t):
    """(x, y, angle °, couleur, genre) ; point d'assise : 0,20 m devant le dossier. Les strapontins, repliés, ne comptent pas."""
    r=[]
    for (h,s),m in MODULES[t].items():
        if m in ('double','seul'): r+=[(h*TRAVEE+d*(-DOS+.27),s*y,0 if d>0 else 180,'rouge' if m=='seul' or (y<.5 and t=='R') else 'bleu','transversal') for d in (1,-1) for y in (Y_DOUBLE if m=='double' else Y_SEUL)]
        if m=='ufr': r+=[(h*(TRAVEE+x),s*(MUR-.30),-90*s,'bleu','longitudinal') for x in X_UFR]
    return r+[(h*x,s*(MUR-.30),-90*s,k[2:],'about') for h,s,k,X,*_ in bancs(t) for x in X]
strapontins=lambda t:sum({'double':4,'seul':2}.get(m,0) for m in MODULES[t].values())
def debout(t):
    """(x, y, angle °) : autour des barres centrales, hors du débattement des portes ; un voyageur par appui vert"""
    r=[(p+x,y,a) for p in (-4.6,0,4.6) for x,y,a in ((-.40,.28,-35),(.42,-.34,150),(.10,.58,-100))]
    return r+[(h*TRAVEE+d*.62,s*.80,-90*s) for (h,s),m in MODULES[t].items() if m=='appui' for d in (1,-1)]
Z_SIEGE,Z_DEBOUT=1.130,1.10
if __name__=='__main__': print({t:(len(places(t)),strapontins(t),len(debout(t))) for t in 'ER'})
