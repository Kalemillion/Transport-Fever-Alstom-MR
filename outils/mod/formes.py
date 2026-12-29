"""Formes 2D communes aux plans SVG et à Blender (mètres). Relevées sur I-01, I-02, I-07 et P008 ; statut ESTIMÉE sauf mention."""
# Demi-section de caisse (y, z) du bas vers l'axe du toit. Seules la largeur maximale et les hauteurs de bandes sont mesurées ; le galbe est HYPOTHÉTIQUE.
SECTION=dict(MR6=[(1.34,0.95),(1.40,1.39),(1.40,2.55),(1.365,3.257),(1.25,3.55),(1.05,3.655),(0.55,3.69),(0,3.70)],
             MRV=[(1.20,0.94),(1.25,1.34),(1.25,2.50),(1.185,3.34),(1.08,3.58),(0.88,3.67),(0.45,3.71),(0,3.72)])
# Profil axial du nez, x local en fonction de z (corrigé de la profondeur)
NEZ=dict(MR6=[(8.80,0.97),(9.00,1.15),(8.92,1.50),(8.74,2.10),(8.58,2.80),(8.42,3.40),(8.18,3.72),(7.80,3.85)],
         MRV=[(7.85,0.94),(8.08,1.146),(8.02,1.50),(7.96,2.00),(7.82,2.70),(7.68,3.40),(7.45,3.72),(7.10,3.84)])
RETRAIT=dict(MR6=0.40,MRV=0.70)   # recul du bord de face par rapport à l'axe (m), loi parabolique
# Contours de face (demi, y>=0), du haut vers le bas
ANNEAU_EXT=dict(MR6=[(0,3.44),(0.70,3.41),(1.10,3.34),(1.26,3.18),(1.30,2.75),(1.24,2.20),(1.08,1.82),(0.72,1.56),(0,1.50)],
                MRV=[(0,3.44),(0.60,3.43),(0.97,3.36),(1.07,3.10),(1.16,2.58),(0.98,1.86),(0.84,1.46),(0.66,1.35),(0,1.32)])
EP_ANNEAU=dict(MR6=0.10,MRV=0.028)
VITRE=dict(MR6=[(0,3.30),(0.70,3.27),(1.00,3.20),(1.13,3.05),(1.16,2.70),(1.05,2.08),(0,2.02)],
           MRV=[(0,3.27),(0.55,3.26),(0.82,3.20),(1.05,2.82),(0.90,2.14),(0,2.12)])
FACE=dict(MR6=[(0,3.85),(0.70,3.82),(1.10,3.66),(1.34,3.30),(1.40,2.60),(1.40,1.40),(1.36,1.05),(0,0.97)],
          MRV=[(0,3.80),(0.66,3.78),(0.92,3.68),(1.12,3.35),(1.20,2.58),(1.23,1.80),(1.25,1.45),(1.25,1.15),(1.20,0.97),(0,0.94)])
BARRE_MRV=[(0,1.62),(0.80,1.62),(0.95,1.80),(0.98,1.86),(0.84,1.46),(0.70,1.42),(0,1.41)]
def interp(pts,z):
    p=sorted(pts,key=lambda q:q[1])
    if z<=p[0][1]: return p[0][0]
    for (a,za),(b,zb) in zip(p,p[1:]):
        if z<=zb: return a+(b-a)*(z-za)/(zb-za)
    return p[-1][0]
def x_face(f,y,z):
    """x local de la peau de face au point (y, z)."""
    return interp(NEZ[f],z)-RETRAIT[f]*(abs(y)/SECTION[f][1][0])**2
def ferme(d,rayon=0.0,n=4):
    """Contour complet par symétrie ; rayon (m) = arrondi appliqué à chaque angle."""
    q=d+[(-y,z) for y,z in reversed(d) if y>1e-9]
    if not rayon: return q
    o=[]
    for i,(x,y) in enumerate(q):
        A=q[i-1]; B=q[(i+1)%len(q)]; r=[]
        for u in (A,B): L=((u[0]-x)**2+(u[1]-y)**2)**.5; k=min(rayon,.45*L)/L; r.append((x+(u[0]-x)*k,y+(u[1]-y)*k))
        for j in range(n): s=j/(n-1); o.append(tuple((1-s)**2*r[0][c]+2*s*(1-s)*(x,y)[c]+s*s*r[1][c] for c in (0,1)))
    return o
RAYON=dict(MR6=0.30,MRV=0.09)
# Sièges simplifiés des maquettes ; les places viennent des relevés sur photos
SIEGE=dict(largeur=0.49,profondeur=0.50,assise=0.45,dossier=0.95)
def sieges(f,t):
    """Liste (x, y, orientation °, couleur, type). MR : amenagement_mr.py ; MRV : amenagement_mrv.py ; relevés sur photos calées."""
    if f=='MR6': import amenagement_mr as A
    else: import amenagement_mrv as A
    return [(x,y,a,c,'longitudinal' if g=='about' else g) for x,y,a,c,g in A.places('E' if t=='E' else 'R')]
