"""Motrice d'extrémité MR3V / MR6V, extérieur détaillé (ROADMAP, étape 3).
blender --background --python modele_mr_extremite.py
Cotes : geometrie.py (flanc) et entrees/nez_MR.json (nez, mesuré sur cinq photos). Le statut de chaque partie est dans docs/modele/modele_mr_extremite.md."""
import bpy, sys, os, math, json, numpy as np
from mathutils import Vector, Matrix
from mathutils.geometry import delaunay_2d_cdt
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
import geometrie as G, nez_mr as N, tissu_idfm as TI
arg=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []; R=G.RACINE; OUT=os.path.join(R,'maquettes'); g=G.voiture('MR6','E'); Z=g['z']; sec=N.sec
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; S.unit_settings.system='METRIC'
# ---------------------------------------------------------------- matières
def lin(h): return tuple((lambda c:c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4)(int(h[i:i+2],16)/255) for i in (1,3,5))+(1,)
MD={}
def M(n,h,rug=.5,met=0,alpha=1,em=0,coat=0):
    m=bpy.data.materials.get(n) or bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; I=b.inputs
    I['Base Color'].default_value=lin(h); I['Roughness'].default_value=rug; I['Metallic'].default_value=met; I['Alpha'].default_value=alpha; I['Coat Weight'].default_value=coat; I['Coat Roughness'].default_value=.05; m.diffuse_color=lin(h)[:3]+(alpha,)
    if em: I['Emission Color'].default_value=lin(h); I['Emission Strength'].default_value=em
    MD[n]=m
for a in [('bleu','#4A8FD6',.3,0,1,0,.6),('blanc','#E4E4E1',.32,0,1,0,.6),('gris','#94979C',.36,0,1,0,.5),('carenage','#A9ACB0',.3,.25,1,0,.6),('toit','#D5D7D8',.5),('noir','#0B0C0E',.55),('masque','#08090B',.08,0,1,0,.8),('joint','#101113',.75),
 ('verre','#26343A',.04,0,.38),('diffuseur','#A39FAE',.35,0,1,0,.4),('led_avant','#FFFFFF',.3,0,1,1.6),('led_arriere','#FF2A14',.3,0,1,1.6),('feu','#D9DCE0',.08),('feu_rouge','#7A1418',.12),('chassis','#33373B',.6,.2),('coffre','#4B5257',.5,.15),('acier','#A2A5A8',.32,1),('roue','#6B6460',.5,.7),
 ('cvc','#A9ADB0',.45,.2),('grille','#17191B',.8),('coffret','#22262B',.55),('caoutchouc','#121212',.9),('attelage','#5C6040',.65,.2),('chrome','#C9CBCC',.2,1),('fonte','#7B7670',.55,.8),('laiton','#9A7B3C',.4,.9),('alerte','#E8B312',.5),('paroi','#D9D7D2',.6),('sol','#8E9194',.7),('led_int','#FFF6E8',.3,0,1,6),('barre','#EFEDE8',.35),('siege','#2F7EC4',.9),('coque','#0E4463',.3,0,1,0,.5),('noir_int','#17181B',.4),('acier_sat','#8E8C8C',.35,.6)]: M(*a)
# ---------------------------------------------------------------- outils
v3=lambda p:np.asarray(p,float)
class Lot:
    """Faces accumulées ; chaque face est tournée vers « vers » (vecteur ou point fuyant)."""
    def __init__(s): s.V=[]; s.F=[]; s.I=[]; s.m=[]; s.uv={}      # uv : face -> coordonnées dans la planche du tissu
    def mi(s,k):
        if k not in s.m: s.m.append(k)
        return s.m.index(k)
    def poly(s,P,k,vers=None,uv=None):
        P=[v3(p) for p in P]; q=[]; c=[]
        for i,p in enumerate(P):
            if not q or np.abs(p-q[-1]).max()>1e-6: q.append(p); c.append(uv[i] if uv else None)
        if len(q)>1 and np.abs(q[0]-q[-1]).max()<=1e-6: q.pop(); c.pop()
        if len(q)<3: return
        n=sum(np.cross(a,b) for a,b in zip([p-q[0] for p in q[1:]],[p-q[0] for p in q[2:]]))
        if np.linalg.norm(n)<1e-10: return
        if vers is not None and np.dot(n,vers(sum(q)/len(q)) if callable(vers) else vers)<0: q=q[::-1]; c=c[::-1]; n=-n
        if k in TI.DESSIN: s.uv[len(s.F)]=c if uv else TI.pose(k,0,q,n)
        i=len(s.V); s.V+=[tuple(p) for p in q]; s.F.append(list(range(i,i+len(q)))); s.I.append(s.mi(k))
    def grille(s,A,k,vers,ferme=False):
        A=[[v3(p) for p in r] for r in A]; n=len(A[0])
        for a,b in zip(A,A[1:]):
            for j in range(n if ferme else n-1): l=(j+1)%n; s.poly([a[j],a[l],b[l],b[j]],k,vers)
    def boite(s,x0,x1,y0,y1,z0,z1,k,sauf=''):
        x0,x1=sorted((x0,x1)); y0,y1=sorted((y0,y1)); z0,z1=sorted((z0,z1)); P=lambda i,j,l:((x0,x1)[i],(y0,y1)[j],(z0,z1)[l])
        for n,q,d in (('x',[(0,0,0),(0,1,0),(0,1,1),(0,0,1)],(-1,0,0)),('X',[(1,0,0),(1,1,0),(1,1,1),(1,0,1)],(1,0,0)),('y',[(0,0,0),(1,0,0),(1,0,1),(0,0,1)],(0,-1,0)),('Y',[(0,1,0),(1,1,0),(1,1,1),(0,1,1)],(0,1,0)),('z',[(0,0,0),(1,0,0),(1,1,0),(0,1,0)],(0,0,-1)),('Z',[(0,0,1),(1,0,1),(1,1,1),(0,1,1)],(0,0,1))):
            if n not in sauf: s.poly([P(*i) for i in q],k,d)
    def prisme(s,C,d,k,k2=None,bouts=True):
        """Contour plan C extrudé du vecteur d."""
        C=[v3(p) for p in C]; d=v3(d); n=sum(np.cross(a-C[0],b-C[0]) for a,b in zip(C[1:],C[2:]))      # normale du contour : juste aussi s'il est concave
        for a,b in zip(C,C[1:]+C[:1]): s.poly([a,b,b+d,a+d],k2 or k,np.cross(b-a,n))
        if bouts: s.poly(C,k,-d); s.poly([p+d for p in C],k,d)
    def tube(s,P,r,k,n=8,bouts=True):
        P=[v3(p) for p in P]; ro=[]; t0=P[1]-P[0]; u=np.cross(t0,(0,0,1)); u=u if np.linalg.norm(u)>1e-3*np.linalg.norm(t0) else np.cross(t0,(0,1,0)); u/=np.linalg.norm(u)
        for i,p in enumerate(P):
            t=P[min(i+1,len(P)-1)]-P[max(i-1,0)]; t/=np.linalg.norm(t); u=u-t*np.dot(u,t); u/=np.linalg.norm(u); w=np.cross(t,u); q=r[i] if hasattr(r,'__len__') else r; ro.append([p+q*(math.cos(2*math.pi*j/n)*u+math.sin(2*math.pi*j/n)*w) for j in range(n)])
        for i,(a,b) in enumerate(zip(ro,ro[1:])):
            c=(P[i]+P[i+1])/2
            for j in range(n): l=(j+1)%n; s.poly([a[j],a[l],b[l],b[j]],k,lambda q,c=c,t=P[i+1]-P[i]:(q-c)-t*np.dot(q-c,t)/np.dot(t,t))
        if bouts: s.poly(ro[0],k,P[0]-P[1]); s.poly(ro[-1],k,P[-1]-P[-2])
    def disque(s,c,n,r,k,m=10,e=0):
        c,n=v3(c),v3(n)/np.linalg.norm(n); u=np.cross(n,(0,0,1)) if abs(n[2])<.9 else np.cross(n,(1,0,0)); u/=np.linalg.norm(u); w=np.cross(n,u); C=[c+r*(math.cos(2*math.pi*j/m)*u+math.sin(2*math.pi*j/m)*w) for j in range(m)]
        if e: s.prisme(C,n*e,k)
        else: s.poly(C,k,n)
    def miroir(s):
        n=len(s.V); s.V+=[(x,-y,z) for x,y,z in s.V]; s.F+=[[i+n for i in f][::-1] for f in s.F]; s.I+=s.I; return s
    def ajoute(s,o):
        n=len(s.V); s.uv.update({len(s.F)+i:c for i,c in o.uv.items()}); s.V+=o.V; s.F+=[[i+n for i in f] for f in o.F]; s.I+=[s.mi(o.m[i]) for i in o.I]
OBJ=[]
COL={}
VOIT=bpy.data.collections.new("MR_E"); S.collection.children.link(VOIT)
def objet(L,nom,col,org=(0,0,0),angle=38):
    if not L.F: return None
    if col not in COL: COL[col]=bpy.data.collections.new(col); VOIT.children.link(COL[col])
    m=bpy.data.meshes.new(nom); m.from_pydata([tuple(v3(p)-v3(org)) for p in L.V],[],L.F); [m.materials.append(MD[k]) for k in L.m]
    for p,i in zip(m.polygons,L.I): p.material_index=i
    if L.uv:
        U=m.uv_layers.new(name='tissu').data
        for f,c in L.uv.items():
            for j,(a,b) in zip(m.polygons[f].loop_indices,c): U[j].uv=(a,1-b)      # Blender compte depuis le bas
    import bmesh
    b=bmesh.new(); b.from_mesh(m); bmesh.ops.remove_doubles(b,verts=b.verts,dist=.0004); b.to_mesh(m); b.free(); m.validate(); m.shade_smooth(); m.set_sharp_from_angle(angle=math.radians(angle)); m.update()
    o=bpy.data.objects.new(nom,m); o.location=org; COL[col].objects.link(o); OBJ.append(o); return o
def rr(x0,x1,z0,z1,r,n=5):
    """Rectangle arrondi, sens direct, départ en bas à droite."""
    P=[]
    for cx,cz,t in ((x1-r,z0+r,-90),(x1-r,z1-r,0),(x0+r,z1-r,90),(x0+r,z0+r,180)): P+=[(cx+r*math.cos(math.radians(t+90*i/n)),cz+r*math.sin(math.radians(t+90*i/n))) for i in range(n+1)]
    return P
def fl(x,z,s,e=0): return (x,s*(sec(z)+e),z)
def mat_flanc(z): return 'gris' if z<Z['gris'] else 'blanc' if z<Z['bleu'] else 'bleu' if z<3.262 else 'blanc'
FZ=[float(z) for z in N.FLANC[:,1]]
def panneau(L,s,x0,x1,z0,z1,trous=(),e=0,mat=None,bord=.05,mbord='noir',vers=1,xs=()):
    """Panneau de flanc galbé, percé de baies à angles vifs arrondis ; trous : (x0,x1,z0,z1,r)."""
    trous=[t for t in trous if t[0]>x0-1e-6 and t[1]<x1+1e-6]; X=sorted({x0,x1,*xs,*[v for t in trous for v in (t[0],t[0]+t[4],t[1]-t[4],t[1])]}); ZZ=sorted({z0,z1,*[z for z in FZ if z0<z<z1],*([v for v in (Z['gris'],Z['bleu'],3.262) if z0<v<z1] if mat is None else []),*[v for t in trous for v in (t[2],t[2]+t[4],t[3]-t[4],t[3])]}); d=(0,s*vers,0)
    for a,b in zip(X,X[1:]):
        for c,f in zip(ZZ,ZZ[1:]):
            mx,mz=(a+b)/2,(c+f)/2; t=next((t for t in trous if t[0]<mx<t[1] and t[2]<mz<t[3]),None); k=mat or mat_flanc(mz)
            if not t: L.poly([fl(a,c,s,e),fl(b,c,s,e),fl(b,f,s,e),fl(a,f,s,e)],k,d)
    for t in trous:                                         # coins arrondis
        C=rr(*t[:4],t[4]); n=len(C)//4
        for i,co in enumerate(((t[1],t[2]),(t[1],t[3]),(t[0],t[3]),(t[0],t[2]))):
            A=C[i*n:(i+1)*n]; k=mat or mat_flanc(co[1])
            for p,q in zip(A,A[1:]): L.poly([fl(*co,s,e),fl(*p,s,e),fl(*q,s,e)],k,d)
    if bord:
        for x,h in ((x0,-1),(x1,1)):
            for c,f in zip(ZZ,ZZ[1:]): L.poly([fl(x,c,s,e),fl(x,f,s,e),fl(x,f,s,e-bord),fl(x,c,s,e-bord)],mbord,(h,0,0))
        for z,h in ((z0,-1),(z1,1)): L.poly([fl(x0,z,s,e),fl(x1,z,s,e),fl(x1,z,s,e-bord),fl(x0,z,s,e-bord)],mbord,(0,0,h))
def entre(L,s,A,B,ea,eb,k,vers): 
    """Bande entre deux contours de flanc appariés."""
    for i in range(len(A)): j=(i+1)%len(A); L.poly([fl(*A[i],s,ea),fl(*A[j],s,ea),fl(*B[j],s,eb),fl(*B[i],s,eb)],k,vers)
def baie(L,V,s,x0,x1,z0,z1,r,e=0,jonc=True,w=.032,prof=.0965):
    """Joint noir, vitre en retrait, tableau (chant) jusqu'au doublage."""
    cx,cz=(x0+x1)/2,(z0+z1)/2; O=rr(x0,x1,z0,z1,r); I=rr(x0+w,x1-w,z0+w,z1-w,r-.022); dd=(0,s,0); ded=lambda p:(cx-p[0],0,cz-p[2])
    entre(L,s,O,I,e-.003,e-.005,'joint',dd); entre(L,s,O,O,e+.0005,e-.003,'joint',ded); entre(L,s,I,I,e-.005,e-prof,'joint',ded)
    zs=sorted({round(p[1],5) for p in I}|{z for z in FZ if z0+w<z<z1-w}); g_=[p for p in I if p[0]<cx]; g_.sort(key=lambda p:p[1]); xg=lambda z:np.interp(z,[p[1] for p in g_],[p[0] for p in g_])
    for a,b in zip(zs,zs[1:]): V.poly([fl(xg(a),a,s,e-.012),fl(2*cx-xg(a),a,s,e-.012),fl(2*cx-xg(b),b,s,e-.012),fl(xg(b),b,s,e-.012)],'verre',dd)
    if jonc:                                                # embouti de tôle autour des baies fixes
        a,b,c=(rr(x0-q,x1+q,z0-q,z1+q,r+q) for q in (.048,.054,.060)); entre(L,s,a,b,.0004,.0035,'bleu',dd); entre(L,s,b,c,.0035,.0004,'bleu',dd)
# ---------------------------------------------------------------- caisse
def regle(typ):
    """Règle caisse, portes et bogies pour 'E' (extrémité) ou 'I' (intermédiaire)."""
    global TY,g,VI,VP,AR,AV,JB,JJ,VIS
    TY=typ; g=G.voiture('MR6',typ); VI,VP=baies(g); AR=g['arr']; AV=N.XJ-.015 if typ=='E' else g['av']
    if typ=='I': JB=[-7.52,-4.485,-1.523,1.523,4.485,7.52]; JJ=[-7.52,-4.48,-1.539,1.539,4.48,7.52]; q=(.43,1.307,1.735,2.42,3.575,4.267,4.695,5.568,6.437,7.31,7.72,8.32); VIS=[-x for x in q[::-1]]+list(q); VOIT.name='MR_I'
baies=lambda g:([(*sorted(b),Z['vitre_bas'],Z['vitre_haut'],.075) for b in g['vitres']],[(*sorted((p+m*g['vitre_porte'][0],p+m*g['vitre_porte'][1])),Z['vitre_bas'],Z['vitre_haut'],.065) for p in g['portes'] for m in (1,-1)])
TY='E'; VI,VP=baies(g); VIS=(-8.32,-7.72,-7.31,-6.437,-5.568,-4.695,-4.267,-3.575,-2.42,-1.735,-1.307,-.43,.43,1.307,1.735,2.42,3.575,4.267,4.695,5.568,6.437,7.552)
AR,AV=g['arr'],N.XJ-.015; DV=.9375; JB=[-7.52,-4.485,-1.523,1.523,4.48]; JJ=[-7.52,-4.48,-1.539,1.539,4.48]
PASSAGE=[(.80,1.10),(.80,1.5),(.80,2.),(.80,2.6),(.80,2.90),(.74,2.985),(.60,3.02),(0,3.02)]      # demi-ouverture d'intercirculation, mesurée sur P002 (± 3 cm)
TOIT=[(1.323,3.41),(1.303,3.472),(1.262,3.53),(1.198,3.574),(1.185,3.578),(1.165,3.592),(1.08,3.616),(.90,3.650),(.60,3.685),(.30,3.702),(0,3.708)]   # au-dessus de 3,41 m : ESTIMÉ, calé sur la silhouette de P008
def cabine(L,s):
    xs=np.linspace(6+DV,AV,13)                              # panneau de cabine : limites de couleur courbes
    for a,b in zip(xs,xs[1:]):
        for f0,f1,k in ((lambda x:1.104,lambda x:N.z_flanc('gris_flanc',x),'gris'),(lambda x:N.z_flanc('gris_flanc',x),lambda x:N.z_flanc('bleu_flanc',x),'blanc'),(lambda x:N.z_flanc('bleu_flanc',x),lambda x:3.258,'bleu')):
            za=sorted({0,1,*[(z-f0(a))/(f1(a)-f0(a)) for z in FZ if f0(a)<z<f1(a)]})
            for u,w in zip(za,za[1:]): P=[(x,f0(x)+(f1(x)-f0(x))*t) for x,t in ((a,u),(b,u),(b,w),(a,w))]; L.poly([fl(*p,s) for p in P],k,(0,1,0))
    zz=sorted({1.104,3.258,*[z for z in FZ if 1.104<z<3.258]})
    for x,h in ((6+DV,-1),(AV,1)): [L.poly([fl(x,c,s),fl(x,f,s),fl(x,f,s,-.05),fl(x,c,s,-.05)],'noir',(h,0,0)) for c,f in zip(zz,zz[1:])]
    L.poly([fl(6+DV,1.104,s),fl(AV,1.104,s),fl(AV,1.104,s,-.05),fl(6+DV,1.104,s,-.05)],'noir',(0,0,-1)); L.poly([fl(6+DV,3.258,s),fl(AV,3.258,s),fl(AV,3.258,s,-.05),fl(6+DV,3.258,s,-.05)],'noir',(0,0,1))
def caisse():
    L,V=Lot(),Lot(); s=1
    seg=[(AR,-6-DV),(-6+DV,-DV),(DV,6-DV)]+([(6+DV,AV)] if TY=='I' else [])
    for a,b in seg: panneau(L,s,a,b,1.104,3.258,VI)
    if TY=='E': cabine(L,s)
    for J,z0,z1,k in ((JJ,Z['bas_caisse']-.01,1.094,'blanc'),(JB,3.266,3.41,'blanc')):
        q=[AR,*J,AV]
        for i,(a,b) in enumerate(zip(q,q[1:])): panneau(L,s,a+.0025*(i>0),b-.0025*(i<len(q)-2),z0,z1,mat=k,bord=.03)
    q=[AR,*JB,AV]
    for i,(a,b) in enumerate(zip(q,q[1:])):                 # bandeau galbé, coupé aux mêmes joints
        a+=.0025*(i>0); b-=.0025*(i<len(q)-2); [L.poly([(a,*p),(b,*p),(b,*r),(a,*r)],'blanc',lambda c:(0,c[1],c[2]-2.6)) for p,r in zip(TOIT[:4],TOIT[1:4])]
    [L.poly([(AR,*p),(AV,*p),(AV,*r),(AR,*r)],'joint' if i==3 else 'toit',(0,.3,1)) for i,(p,r) in enumerate(zip(TOIT,TOIT[1:])) if i>=3]
    for t in VI: baie(L,V,s,*t)
    trous=[(a+.0315,b-.0315,c+.0315,d-.0315,r-.022) for a,b,c,d,r in VI]+[(p-g['passage']/2,p+g['passage']/2,1.10,3.10,.0005) for p in g['portes']]                    # peau noire étanche, puis doublage tourné vers l'intérieur
    panneau(L,s,AR,AV,Z['bas_caisse']-.01,3.41,trous,e=-.051,mat='noir',bord=0)      # le doublage est dans modele_mr_interieur.py
    for p in g['portes']:                                   # embrasure et seuil de porte : passage libre officiel de 1,65 m, hauteur 2,00 m estimée
        h=g['passage']/2; q=[1.10,*[z for z in FZ if 1.10<z<3.10],3.10]
        for x,k in ((p-h,1),(p+h,-1)): [L.poly([fl(x,c,s,-.050),fl(x,d,s,-.050),fl(x,d,s,-.098),fl(x,c,s,-.098)],'joint',(k,0,0)) for c,d in zip(q,q[1:])]
        L.poly([fl(p-h,3.10,s,-.050),fl(p+h,3.10,s,-.050),fl(p+h,3.10,s,-.098),fl(p-h,3.10,s,-.098)],'joint',(0,0,-1)); L.poly([fl(p-h,1.104,s,-.047),fl(p+h,1.104,s,-.047),(p+h,1.26,1.106),(p-h,1.26,1.106)],'acier',(0,0,1))
    [L.poly([(AR,p[0]-.03,p[1]-.02),(AV,p[0]-.03,p[1]-.02),(AV,max(r[0]-.03,0),r[1]-.02),(AR,max(r[0]-.03,0),r[1]-.02)],'noir',(0,.5,1)) for p,r in zip(TOIT,TOIT[1:])]
    for x in VIS: y=sec(3.32); L.disque((x,y+.001,3.32),(0,1,.06),.012,'joint',10); L.disque((x,y+.0018,3.32),(0,1,.06),.006,'chassis',6)
    for p in g['portes']:                                   # seuil métallique vissé sous chaque porte
        y=sec(1.07); L.prisme([(p-.96,y,1.096),(p-.96,y+.034,1.096),(p-.96,y+.034,1.086),(p-.96,y+.020,1.080),(p-.96,y+.016,1.034),(p-.96,y,1.030)],(1.92,0,0),'acier')
        for i in range(12): L.disque((p-.875+i*.159,y+.0185,1.057),(0,1,-.09),.010,'chassis',8)
    L.miroir(); V.miroir()
    ya=float(sec(.94))-.003; L.poly([(AR,-ya,.955),(AV,-ya,.955),(AV,ya,.955),(AR,ya,.955)],'chassis',(0,0,-1))
    # about côté intercirculation : cadre et passage
    q=[(float(y),float(z)) for y,z in N.FLANC]+TOIT[1:]; an=lambda p:math.atan2(p[1]-2.1,p[0])
    def rayon(C,t):                                         # point du contour C vu du centre (0 ; 2,1) sous l'angle t
        if t<=an(C[0]): return C[0]
        for a,b in zip(C,C[1:]):
            if an(a)<=t<=an(b)+1e-9: u=np.array([math.sin(t),-math.cos(t)]); f=lambda p:p[0]*u[0]+(p[1]-2.1)*u[1]; k=f(a)/(f(a)-f(b)) if abs(f(a)-f(b))>1e-12 else 0; return (a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k)
        return C[-1]
    tt=sorted({round(an(p),7) for p in q+PASSAGE}); q0=q; q=[rayon(q0,t) for t in tt]; po=[rayon(PASSAGE,t) for t in tt]; n=len(tt)
    for x,h in ((AR,-1),)+(((AV,1),) if TY=='I' else ()):
        for sy in (1,-1): [L.poly([(x,sy*q[i][0],q[i][1]),(x,sy*q[i+1][0],q[i+1][1]),(x,sy*po[i+1][0],po[i+1][1]),(x,sy*po[i][0],po[i][1])],'joint',(h,0,0)) for i in range(n-1)]
        L.poly([(x,-q[0][0],q[0][1]),(x,q[0][0],q[0][1]),(x,.80,1.10),(x,-.80,1.10)],'joint',(h,0,0))
    objet(L,'caisse','Body'); objet(V,'baies','Windows')
def toles(fin,h=1,avancee=False):
    """Tôles inclinées sous un about ; h = sens de l'about, avancee : du côté qui porte le cadre du soufflet. Mesurées sur P005 (flanc gauche), supposées symétriques."""
    L=Lot(); q=[(8.87,1.375,.906),(7.75,1.340,.895),(8.0,1.10,.717),(8.87,1.10,.717),(7.40,1.12,.895)] if avancee else [(8.50,1.330,.895),(7.35,1.330,.895),(7.45,1.08,.705),(8.20,1.08,.705),(6.95,1.10,.895)]; A,B,C,D,E=[(h*x,y,z) for x,y,z in q]; F=(A[0],1.08,A[2]); c=lambda p:(p[0]-h*7.9,p[1]-1.0,p[2]-1.0)
    L.poly([A,B,C,D],'chassis',(0,1,-1)); L.poly([B,E,C],'coffre',(-h,.4,-.6)); L.poly([A,D,F],'coffre',(h,0,0)); L.poly([F,D,C,E],'joint',(0,-1,0)); L.poly([A,B,E,F],'joint',(0,0,1))
    x=D[0]+(-h*.12 if avancee else -h*.05); L.tube([(x,1.13,.74),(x,1.13,.60)],.012,'cvc',6); L.tube([(x+.035*math.cos(t),1.13,.545+.055*math.sin(t)) for t in np.linspace(0,2*math.pi,9)],.009,'cvc',5)      # anneau d'arrimage
    L.miroir(); objet(L,f'toles_{fin}','Underframe',angle=25)
def portes():
    for i,p in enumerate(g['portes'],1):
        for s in (1,-1):
            for m in (1,-1):
                L,V=Lot(),Lot(); a,b=sorted((p+m*.015,p+m*.9285)); t=next(t for t in VP if a<t[0] and t[1]<b); panneau(L,s,a,b,1.108,3.250,[t],e=-.006,bord=.042); baie(L,V,s,*t,e=-.006,jonc=False,prof=.0415)
                panneau(L,s,a,b,1.108,3.250,[(t[0]+.0315,t[1]-.0315,t[2]+.0315,t[3]-.0315,.043)],e=-.048,mat='coque',bord=0,vers=-1)
                c,d=sorted((p,p+m*.0155)); panneau(L,s,c,d,1.108,3.250,e=-.003,mat='joint',bord=.045,mbord='joint'); c,d=sorted((p+m*.005,p+m*.010)); panneau(L,s,c,d,1.108,3.250,e=.002,mat='joint',bord=.006,mbord='joint')
                xo=p+m*.065; L.poly([fl(xo-.008,1.412,s,-.0052),fl(xo+.008,1.412,s,-.0052),fl(xo+.008,1.515,s,-.0052),fl(xo-.008,1.515,s,-.0052)],'acier',(0,s,0))
                if m==s:                                    # serrure sur le vantail de gauche, vu de l'extérieur (côté gauche : supposé identique)
                    xc=p+m*.196; C=rr(xc-.044,xc+.044,1.42,1.508,.012,3); L.prisme([fl(*q,s,-.006) for q in C],(0,s*.002,0),'blanc','joint'); L.disque(fl(xc+m*.006,1.455,s,-.0035),(0,s,0),.010,'joint',8); [L.disque(fl(xc+u*.033,1.464+w*.033,s,-.0035),(0,s,0),.004,'joint',6) for u in (1,-1) for w in (1,-1)]
                org=(p+m*g['vantaux']/4,s*g['largeur']/2,0); n=f'porte{i}_{"g" if s>0 else "d"}_{"av" if m>0 else "ar"}'; L.ajoute(V); objet(L,n,'Doors',org)
# ---------------------------------------------------------------- nez
def coupe(P,f):
    """Coupe un polygone par f(point)=0 : (négatif, positif)."""
    a,b=[],[]; v=[f(p) for p in P]
    for i,p in enumerate(P):
        q=P[(i+1)%len(P)]; h,k=v[i],v[(i+1)%len(P)]; (b if h>=0 else a).append(p)
        if (h>=0)!=(k>=0): m=p+(q-p)*(h/(h-k)); a.append(m); b.append(m)
    return a,b
FC=lambda p:(p[0]-7.2,p[1],(p[2]-2.4)*.8)
def nez():
    L=Lot(); A,B=N.peau(22,14); fb=lambda p:p[2]-float(N.z_bleu(p[0],p[1])); fh=lambda p:p[2]-3.264
    for q in (A,B):
        for i in range(len(q)-1):
            for j in range(q.shape[1]-1):
                P=[q[i,j],q[i,j+1],q[i+1,j+1],q[i+1,j]]; bas,P=coupe(P,fb)
                if len(bas)>2: L.poly(bas,'blanc',FC)
                if len(P)>2:
                    mi,ha=coupe(P,fh)
                    if len(mi)>2: L.poly(mi,'bleu',FC)
                    if len(ha)>2: L.poly(ha,'blanc',FC)
    # retour vers l'intérieur au joint de cabine et sous la jupe
    j=[*A[:,-1],*B[1:,-1]]; [L.poly([a,b,b*[1,.96,.99],a*[1,.96,.99]],'noir',(-1,0,0)) for a,b in zip(j,j[1:])]; u=B[-1]; [L.poly([a,b,b*[1,.97,1]+[-.02,0,.02],a*[1,.97,1]+[-.02,0,.02]],'blanc',(0,0,-1)) for a,b in zip(u,u[1:])]
    # lèvre claire puis gorge noire autour de l'anneau
    n3=lambda q:N.normale(q[:,0],q[:,1]); p3=lambda q,e=0:np.c_[N.F(q[:,0],q[:,1]),q]+n3(q)*e
    e0,e1=N.sur('ext',.007),N.sur('ext',.0015); L.grille([p3(e0),p3(e1,-.002)],'blanc',(1,0,0)); L.grille([p3(e1,-.002),p3(e1,-.03)],'joint',lambda c:(0,-c[1],2.6-c[2])); L.grille([p3(e1,-.03),p3(N.sur('int',-.02),-.03)],'joint',(1,0,0)); L.miroir()
    j=[*A[:,-1],*B[1:,-1]]; objet(L,'nez','Front',angle=50)
    gorge()
def gorge():
    """Joint noir de cabine : fond en retrait entre caisse et nez."""
    L=Lot(); q=[(float(N.sec(z))-.03,z) for z in np.linspace(.94,3.41,14)]+[(y-.03,z-.025) for y,z in N.TOIT_NEZ[1:-1]]+[(0,N.TOIT_NEZ[-1][1]-.025)]
    L.grille([[(7.74,*p) for p in q],[(7.84,*p) for p in q]],'joint',lambda c:(0,c[1],c[2]-2.2)); L.poly([(7.74,0,.94),(7.84,0,.94),(7.84,1.32,.94),(7.74,1.32,.94)],'joint',(0,0,-1))
    ext=[(y+.027,z) for y,z in q[:14]]+[(y,z-.003) for y,z in N.TOIT_NEZ[1:]]      # cloison sous le bord de la caisse : sans elle, une vue rasante passe au-dessus du fond et montre la salle (vu en jeu le 29 décembre 2026)
    L.grille([[(7.768,*p) for p in q],[(7.768,*p) for p in ext]],'joint',lambda c:(1,0,0)); L.miroir(); objet(L,'joint_cabine','Front')
def anneau():
    """Anneau lumineux segmenté (six joints) ; variantes allumées avant / arrière, et feux de position."""
    e,i=N.sur('ext',-.008),N.sur('int',.0); S0=N.SE; J=N.ancres('ext')[1:4]; ks=[0,.12,.5,.88,1]; hs=[-.006,.002,.006,.002,-.006]
    def grille(d): 
        q=[(e*(1-k)+i*k,h+d) for k,h in zip(ks,hs)]; return np.array([np.c_[N.F(a[:,0],a[:,1]),a]+N.normale(a[:,0],a[:,1])*h for a,h in q])
    for nom,k,d in (('anneau','diffuseur',0),('anneau_avant','led_avant',.0015),('anneau_arriere','led_arriere',.0015)):
        L=Lot(); Q=grille(d); se=N.absc(e); sj=np.interp(J,S0,se)
        for a in range(len(e)-1):
            u0,u1=0.,1.; l=se[a+1]-se[a]
            for x in sj:
                if abs(se[a]-x)<1e-6: u0=.0045/l
                if abs(se[a+1]-x)<1e-6: u1=1-.0045/l
            for b in range(4): p,q,r,s=Q[b,a],Q[b,a+1],Q[b+1,a+1],Q[b+1,a]; L.poly([p+(q-p)*u0,p+(q-p)*u1,s+(r-s)*u1,s+(r-s)*u0],k,(1,0,0))
        L.miroir(); objet(L,nom,'Lights')
    L=Lot(); a,b=np.array([1.026,1.950]),np.array([.960,1.818]); t=(b-a)/np.linalg.norm(b-a); n=np.array([t[1],-t[0]])
    def obl(a,b,r,h): 
        P=[c+r*(math.cos(w)*n+math.sin(w)*t*g_) for c,g_,ws in ((b,1,np.linspace(0,math.pi,7)),(a,1,np.linspace(math.pi,2*math.pi,7))) for w in ws]; P=np.array(P); return np.c_[N.F(P[:,0],P[:,1]),P]+N.normale(P[:,0],P[:,1])*h
    for a_,b_,r,k,h in ((a,b,.032,'diffuseur',.017),(a,(a+b)/2-t*.004,.021,'feu',.021),((a+b)/2+t*.004,b,.021,'feu_rouge',.021)): q=obl(a_,b_,r,h); L.poly(q,k,(1,0,0)); [L.poly([q[i],q[(i+1)%len(q)],q[(i+1)%len(q)]-[.016,0,0],q[i]-[.016,0,0]],k,q[i]-q.mean(0)) for i in range(len(q))]
    c_=lambda x,z:(lambda c:np.array([x,np.interp(x,c[::-1,0],c[::-1,1])+.0025,z]))(N.contour(z)); xs=np.linspace(7.835,7.925,6); zb=np.linspace(3.040,2.988,6); [L.poly([c_(a,u),c_(b,w),c_(b,w+.022),c_(a,u+.022)],'joint',(0,1,0)) for a,b,u,w in zip(xs,xs[1:],zb,zb[1:])]     # petite plaque sombre près du joint, sans inscription
    L.miroir(); objet(L,'feux_position','Lights')
def dedans(p,C):
    x,y=p; r=False
    for (a,b),(c,d) in zip(C,C[1:]+C[:1]):
        if (b>y)!=(d>y) and x<(c-a)*(y-b)/(d-b)+a: r=not r
    return r
def nappe(L,ext,trous,k,h,pas=.12,vers=(1,0,0)):
    """Surface de face limitée par un contour (y, z), percée de trous."""
    cs=[[(float(y),float(z)) for y,z in c] for c in (ext,*trous)]; V=[];E=[]
    for c in cs: n=len(V); V+=[Vector(p) for p in c]; E+=[(n+i,n+(i+1)%len(c)) for i in range(len(c))]
    ys=[p[0] for p in cs[0]]; zs=[p[1] for p in cs[0]]
    for y in np.arange(min(ys),max(ys),pas):
        for z in np.arange(min(zs),max(zs),pas):
            q=[p for c in cs for p in c]
            if dedans((y,z),cs[0]) and not any(dedans((y,z),c) for c in cs[1:]) and min((a-y)**2+(b-z)**2 for a,b in q)>(pas*.4)**2: V.append(Vector((y,z)))
    vv,_,ff,*_=delaunay_2d_cdt(V,E,[],1,1e-6); W=np.array([tuple(v) for v in vv]); X=np.c_[N.F(W[:,0],W[:,1]),W]+N.normale(W[:,0],W[:,1])*h
    for f in ff:
        c=W[list(f)].mean(0)
        if dedans(c,cs[0]) and not any(dedans(c,t) for t in cs[1:]): L.poly([X[i] for i in f],k,vers)
tour=lambda q:[(y,z) for y,z in q]+[(-y,z) for y,z in q[-2:0:-1]]
def face3(q,h): q=np.array(q); return np.c_[N.F(q[:,0],q[:,1]),q]+N.normale(q[:,0],q[:,1])*h
def cordon(L,q,w,h,k,h0=0,ferme=True):
    """Filet en relief de largeur w le long d'un contour de face."""
    q=np.array(q); t=(np.roll(q,-1,0)-np.roll(q,1,0)) if ferme else np.gradient(q,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; n=np.c_[-t[:,1],t[:,0]]; r=[face3(q+n*w*u,h0+h*v) for u,v in ((-.5,0),(-.2,1),(.2,1),(.5,0))]; r=[np.vstack([a,a[:1]]) if ferme else a for a in r]; L.grille(r,k,(1,0,0))
def masque():
    L,V=Lot(),Lot(); I=N.sur('int',-.010); vi=N.C['vit']; vi=vi[np.unique(np.r_[np.arange(0,len(vi),4),len(vi)-1])]; vi=np.vstack([vi]) ; T=tour(vi); E=tour(I)
    ess=rr(-.508,-.318,1.842,2.006,.030,4); cam=rr(.266,.532,1.838,2.002,.026,4)
    nappe(L,E,[T,ess,cam],'masque',-.001); nappe(V,T,[],'verre',-.0015)
    q=face3(E,-.001); L.grille([np.vstack([q,q[:1]]),np.vstack([q,q[:1]])-[.03,0,0]],'joint',lambda c:(0,c[1],c[2]-2.5))
    # cadre du pare-brise et joint avec le bandeau bas (relevés sur P009 et P010)
    so=N.decale(N.C['vit'],.048); so=so[np.unique(np.r_[np.arange(0,len(so),4),len(so)-1])]; so[:,1]=np.maximum(so[:,1],2.118); cordon(L,tour(so),.010,.004,'joint'); s2=N.decale(N.C['vit'],.066); s2=s2[(s2[:,1]>2.20)][::4]; [cordon(L,s2*[k,1],.006,.004,'joint',ferme=False) for k in (1,-1)]
    for k in (1,-1): cordon(L,np.array([(1.030,2.150),(1.075,2.158),(1.118,2.166)])*[k,1],.008,.003,'joint',ferme=False)
    for C,p in ((ess,.045),(cam,.085)):                     # logements : essuie-glace et caméra
        a=face3(C,-.001); b=a-[p,0,0]; L.grille([np.vstack([a,a[:1]]),np.vstack([b,b[:1]])],'joint',lambda c,m=a.mean(0):(0,m[1]-c[1],m[2]-c[2])); L.poly(b,'joint',(1,0,0)); cordon(L,C,.012,.006,'masque')
    x=float(N.F(.40,1.92)); L.boite(x-.10,x-.022,.335,.445,1.845,1.985,'coffre'); L.tube([(x-.025,.40,1.945),(x-.002,.40,1.945)],.024,'joint',14); L.disque((x-.0018,.40,1.945),(1,0,0),.017,'masque',14); V.poly([p-np.array([.012,0,0]) for p in face3(cam,0)],'verre',(1,0,0))
    # essuie-glace : pivot, bras, balai
    P=lambda y,z,h:face3([(y,z)],h)[0]; pv=P(-.392,1.945,-.03); po=P(-.392,1.945,.045); L.tube([pv,po],.017,'chassis',10); L.tube([po,P(-.40,1.947,.062)],.026,'joint',12); ar=[P(-.40,1.945,.048),P(-.30,2.005,.055),P(-.10,2.115,.05),P(.045,2.203,.040)]; L.tube(ar,[.020,.017,.011,.009],'joint',6); L.tube([P(-.445,1.925,.045),P(-.40,1.945,.050)],[.008,.016],'joint',6)
    ba=[P(y,z,h) for y,z,h in ((-.07,2.196,.012),(.08,2.214,.020),(.25,2.219,.020),(.42,2.212,.018),(.60,2.196,.014),(.80,2.170,.010),(.925,2.150,.008))]; L.tube(ba,.007,'caoutchouc',5); L.tube([p+[.008,0,.010] for p in ba[1:5]],.008,'joint',5); L.tube([P(.045,2.203,.040),P(.33,2.224,.030)],.009,'joint',6)
    objet(L,'masque','Front',angle=30); objet(V,'pare_brise','Windows')
# ---------------------------------------------------------------- carénages, absorbeurs, attelage
def carenages():
    L=Lot(); zb,zt=.945,1.112
    ex=np.array([(7.805,1.358),(8.0,1.350),(8.2,1.334),(8.4,1.304),(8.58,1.266),(8.70,1.238),(8.764,1.215),(8.810,1.188),(8.842,1.160),(8.864,1.135),(8.874,1.105),(8.882,1.06),(8.890,1.00),(8.899,.93),(8.908,.85),(8.914,.790),(8.918,.745),(8.920,.711),(8.916,.660),(8.898,.625),(8.86,.600),(8.80,.582),(8.70,.560),(8.607,.541)])
    s=N.absc(ex); A,B=ex[9],ex[17]; so=(s[9],s[17]); r=.052; sf=sorted({*s,so[0]-.001,so[1]+.001,*[so[0]+q*r for q in (.03,.13,.29,.5,.75,1)],*[so[1]-q*r for q in (.03,.13,.29,.5,.75,1)]}); X=N.a(ex,np.array(sf),s); t=N.a(ex,np.array(sf)+.02,s)-N.a(ex,np.array(sf)-.02,s); t/=np.linalg.norm(t,axis=1)[:,None]; n=np.c_[-t[:,1],t[:,0]]; n*=np.sign(n[0,1])
    def bas(u): 
        d=min(u-so[0],so[1]-u)
        return zb if d<-1e-9 else 1.092-r+math.sqrt(max(r*r-(r-min(d,r))**2,0))
    H_=N.accroche(); sH=N.absc(H_); iA=int(np.argmin(np.hypot(H_[:,0]-8.47,H_[:,1]-.955))); iB=int(np.argmin(np.hypot(H_[:,0]-8.625,H_[:,1]-.62)))
    pr=[(0,0),(-.004,.016),(-.015,.030),(-.032,.038)]       # arrondi de l'arête haute
    rang=[]
    for i,u in enumerate(sf):
        p=X[i]; m=n[i]; hx=N.a(H_,np.interp(u,[0,s[9],s[19],s[-1]],[0,sH[iA],sH[iB],sH[-1]]),sH); q=min(1,max(0,(p[0]-7.80)/.72)); q=q*q*(3-2*q); f=min(1,max(0,(s[-1]-u)/.16)); f=f*f*(3-2*f)
        zr=(hx[2]-.012)*(1-q)+(zt-.034)*q; zr=zr*f+(1.10)*(1-f); b=bas(u); k_=q*f; pts=[np.array([*p,b+(zr-b)*k]) for k in (0,.5,1)]
        pts=[a_+np.array([*(m*((sec(a_[2])-sec(b)+.004)*(1-q)*f)),0]) for a_ in pts]; hx=hx+np.array([*(m*.004*(1-q)),0]); e0=pts[-1]; pts+=[e0+np.array([*(m*a_),h])*max(k_,.02) for a_,h in pr[1:]]; e=pts[-1]; pts+=[e+(hx-e)*k+np.array([0,0,.030*k_*math.sin(math.pi*k)]) for k in (.2,.4,.6,.8,1)]; rang.append(pts)
    ce=lambda c:(c[0]-8.3,c[1]-.75 if c[1]>1. or c[0]<8.8 else (c[1]-.93)*.2,(c[2]-1.0)*.8); L.grille(rang,'carenage',ce)
    ba=[q[0] for q in rang]; ri=[b-np.array([*(n[i]*.022),0]) for i,b in enumerate(ba)]; L.grille([ba,ri],'carenage',(0,0,-1)); dbl=[ri,[p+[0,0,.10] if p[2]<1.0 else p+[0,0,.006] for p in ri]]; [L.poly([dbl[0][i],dbl[0][i+1],dbl[1][i+1],dbl[1][i]],'joint',np.array([*(-n[i]),0])) for i in range(len(ri)-1)]; L.poly([(8.79,.66,1.0),(8.79,1.12,1.0),(8.79,1.12,1.10),(8.79,.66,1.10)],'joint',(1,0,0)); L.grille([[p-[0,0,.0005] for p in ba],ri],'joint',(0,0,1))
    # absorbeur : platine arrondie, bloc et nervures anti-chevauchement
    L.prisme([(8.62,y,z) for y,z in rr(.655,1.185,.742,1.10,.055,4)],(.10,0,0),'coffre','chassis'); L.boite(8.70,8.945,.735,1.100,.762,1.062,'grille'); L.boite(8.70,8.80,.70,1.125,.755,1.075,'joint')
    for z in (1.028,.956,.884,.811): L.prisme([(8.944,.730,z-.017),(8.985,.730,z-.006),(8.985,.730,z+.005),(8.944,.730,z+.014)],(0,.372,0),'chassis')
    for z in (.992,.920,.848): L.boite(8.944,8.951,.745,1.090,z-.011,z+.011,'chassis')
    # caissons sous carénage (P005)
    L.boite(7.70,8.18,1.02,1.215,.748,.928,'coffre'); L.boite(8.20,8.56,1.04,1.215,.762,.930,'coffre'); L.boite(8.56,8.62,.70,1.18,.76,.94,'chassis'); L.boite(7.95,8.62,.60,1.02,.80,.93,'chassis')
    L.tube([(7.75,1.10,.70),(8.45,1.08,.70),(8.60,1.0,.70),(8.62,.72,.70)],.011,'acier',6); L.miroir(); objet(L,'carenages','Front',angle=50)
def attelage():
    L=Lot(); X=9.55
    q=[(-.240,.70),(-.235,.850),(-.191,.893),(-.126,.916),(-.108,.938),(.115,.938),(.151,.914),(.215,.880),(.240,.825),(.232,.68),(.130,.604),(.004,.578),(-.118,.600),(-.199,.651)]; hole=[(.103+.099*math.cos(a),.764+.099*math.sin(a)) for a in np.linspace(0,2*math.pi,24,endpoint=False)]
    vv,_,ff,*_=delaunay_2d_cdt([Vector(p) for p in q+hole],[(i,(i+1)%14) for i in range(14)]+[(14+i,14+(i+1)%24) for i in range(24)],[],1,1e-6); W=[tuple(v) for v in vv]
    for f in ff:
        c=np.mean([W[i] for i in f],0)
        if not dedans(c,hole): L.poly([(X,*W[i]) for i in f],'attelage',(1,0,0)); L.poly([(X-.05,*W[i]) for i in f],'attelage',(-1,0,0))
    c=(X,0,.76); [L.poly([(X,*a),(X,*b),(X-.05,*b),(X-.05,*a)],'attelage',(0,(a[0]+b[0])/2,(a[1]+b[1])/2-.76)) for a,b in zip(q,q[1:]+q[:1])]
    h2=[(y*1,z) for y,z in hole]; L.grille([[(X,*p) for p in h2],[(X-.17,.103+(p[0]-.103)*.82,.764+(p[1]-.764)*.82) for p in h2]],'joint',lambda c:(0,.103-c[1],.764-c[2]),True); L.poly([(X-.17,.103+(p[0]-.103)*.82,.764+(p[1]-.764)*.82) for p in h2],'joint',(1,0,0))
    L.tube([(X-.002,-.106,.764),(X+.03,-.106,.764),(X+.09,-.106,.764),(X+.125,-.106,.764),(X+.14,-.106,.764)],[.104,.100,.078,.055,.02],'fonte',24); L.boite(X+.0,X+.05,-.012,.012,.735,.79,'acier')
    L.tube([(X-.01,.0,.645),(X+.008,.0,.645)],.022,'joint',14); L.tube([(X+.002,0,.645),(X+.012,0,.645)],.010,'acier',10); [L.disque((X+.001,y,z),(1,0,0),.010,'acier',8,.006) for y,z in ((-.029,.914),(.017,.914),(.0,.60),(-.038,.645),(.035,.645))]
    L.boite(X-.13,X-.05,-.205,.205,.60,.92,'attelage'); L.tube([(X-.13,0,.76),(X-.30,0,.76)],.105,'joint',16); L.tube([(X-.30,0,.76),(8.35,0,.765)],.078,'joint',14); L.tube([(X-.42,0,.76),(X-.36,0,.76)],.115,'chassis',16); L.boite(X-.32,X-.14,-.19,-.10,.70,.83,'cvc'); L.boite(X-.30,X-.22,-.194,-.188,.715,.815,'alerte')
    L.boite(8.15,8.45,-.17,.17,.62,.93,'chassis')           # chape
    L.boite(9.27,9.445,-.188,.208,.430,.563,'cvc'); L.boite(9.445,9.452,-.190,.210,.545,.566,'chrome'); L.boite(9.445,9.452,-.190,.210,.428,.449,'chrome')
    for y in (-.115,.120): L.poly([(9.448,y-.042,.455),(9.448,y+.042,.455),(9.448,y+.042,.540),(9.448,y-.042,.540)],'alerte',(1,0,0)); L.poly([(9.451,y-.034,.463),(9.451,y+.034,.463),(9.451,y,.532)],'joint',(1,0,0)); L.poly([(9.454,y-.024,.469),(9.454,y+.024,.469),(9.454,y,.518)],'alerte',(1,0,0))
    [L.boite(9.20,9.30,s*.15-.02,s*.15+.02,.52,.66,'chassis') for s in (1,-1)]
    # coffret gris et grille sous le nez
    n=lambda y:float(N.F(y,1.12)); L.prisme([(n(-.51)-.02,-.513,.888),(n(-.225)-.02,-.222,.888),(n(-.225)-.14,-.222,.888),(n(-.51)-.14,-.513,.888)],(0,0,.166),'cvc'); L.boite(n(-.2)-.12,n(-.2)-.03,-.222,-.122,.930,1.046,'cvc'); [L.boite(n(y)-.10,n(y)-.05,y-.012,y+.05,1.054,1.12,'acier') for y in (-.45,-.25)]
    x=n(.35)-.03; [L.boite(x-.012,x,a,a+.013,.980,1.112,'coffre') for a in np.linspace(.240,.455,9)]; L.boite(x-.012,x,.240,.468,.972,.985,'coffre'); L.boite(x-.012,x,.240,.468,1.095,1.118,'coffre'); L.tube([(n(-.16)-.03,-.15,.99),(n(-.1),-.11,.975),(n(0),-.06,1.0),(n(0)-.02,-.045,1.11)],.007,'barre',6)
    L.boite(8.0,8.62,-.62,.62,.86,1.085,'joint')             # fond sous le nez
    for P,r in (([(8.45,-.30,.80),(8.75,-.30,.52),(9.05,-.24,.42),(9.22,-.17,.48)],.022),([(8.45,-.20,.72),(8.8,-.22,.40),(9.1,-.14,.38),(9.28,-.10,.46)],.018),([(8.5,.16,.70),(8.85,.12,.38),(9.12,.04,.36),(9.30,.02,.45)],.018),([(8.5,.26,.72),(8.85,.24,.42),(9.15,.16,.40),(9.32,.12,.46)],.022),([(8.4,-.42,.86),(8.55,-.44,.66),(8.62,-.38,.56),(8.5,-.28,.52)],.026)):
        p=np.array(P); u=np.linspace(0,1,9); q=[(1-t)**3*p[0]+3*(1-t)**2*t*p[1]+3*(1-t)*t*t*p[2]+t**3*p[3] for t in u]; L.tube(q,r,'caoutchouc',7)
    objet(L,'attelage','Couplers',angle=35)
# ---------------------------------------------------------------- toiture
zt=lambda y:float(np.interp(abs(y),[p[0] for p in TOIT[::-1]],[p[1] for p in TOIT[::-1]]))
def cvc(L):
    """Climatisation, moitié gauche : même place dans toutes les voitures d'une demi-rame (P005)."""
    x0,x1,xa,xb=-.935,2.995,.266,1.815; pr=[(.90,3.655),(.90,3.785),(.725,3.932),(.45,3.950),(0,3.958)]
    for a,b in zip(pr,pr[1:]): L.poly([(x0,*a),(x1-.045,*a),(x1-.045,*b),(x0,*b)],'cvc',(0,.6,1) if a[0]!=b[0] else (0,1,0))
    ra=[(3.0,.90,3.655),(2.96,.90,3.785),(2.95,.725,3.932),(2.95,.45,3.950),(2.95,0,3.958)]; pi=[(3.03,.90,3.655),(3.06,.86,3.70),(3.19,.62,3.70),(3.19,.4,3.70),(3.19,0,3.70)]; L.grille([ra,pi],'cvc',(1,0,.6)); L.poly([(2.95,.90,3.655),*ra[:2],(2.95,.90,3.785)],'cvc',(0,1,0)); L.poly([(2.95,.90,3.785),ra[1],ra[2]],'cvc',(0,1,1)); L.poly([(x0,*p) for p in pr]+[(x0,0,3.655)],'cvc',(-1,0,0))
    n=np.array([0,.147,.175]); n/=np.linalg.norm(n); pt=lambda x,u,h=0:np.array([x,.90-.175*u,3.785+.147*u])+n*h
    for a,b in [(x0+.05+i*.375,x0+.05+i*.375+.345) for i in range(3)]+[(xb+.04+i*.365,xb+.04+i*.365+.335) for i in range(3)]+[(xa+.10,xa+.50),(xb-.50,xb-.10)]:      # grilles inclinées
        L.poly([pt(a,.12,.004),pt(b,.12,.004),pt(b,.88,.004),pt(a,.88,.004)],'grille',n); [L.poly([pt(a+.01,u,.007),pt(b-.01,u,.007),pt(b-.01,u+.05,.012),pt(a+.01,u+.05,.012)],'coffret',(0,.6,1)) for u in (.2,.33,.46,.59,.72)]
        for u in (.09,.88): L.poly([pt(a-.01,u,.006),pt(b+.01,u,.006),pt(b+.01,u+.03,.006),pt(a-.01,u+.03,.006)],'cvc',n)
        for x in (a-.012,b): L.poly([pt(x,.09,.006),pt(x+.012,.09,.006),pt(x+.012,.91,.006),pt(x,.91,.006)],'cvc',n)
    for a,b in ((x0+.05,xa-.02),(xb+.03,x1-.08)):
        for z,d in ((3.757,0),(3.735,.035),(3.713,0)): [L.poly([(x,.904,z-.006),(x+.05,.904,z-.006),(x+.05,.904,z+.006),(x,.904,z+.006)],'grille',(0,1,0)) for x in np.arange(a+d,b-.05,.07)]
    for x in (xa,xb): L.boite(x-.012,x+.012,.725,.912,3.66,3.80,'cvc'); L.tube([(x,.907,3.795),(x,.735,3.94),(x,0,3.966)],.010,'cvc',5)
    for x in (.62,1.45): L.boite(x,x+.11,.90,.955,3.66,3.735,'cvc'); L.boite(x+.115,x+.21,.90,.935,3.665,3.71,'coffret')
    L.boite(x0,x1-.05,.88,.915,3.640,3.662,'chassis'); [L.boite(x,x+.06,.90,.96,3.635,3.668,'chassis') for x in (-.75,-.2,.3,1.1,1.9,2.6)]
def capot(L):
    """Capot de toiture près de l'about arrière (P005 et P008)."""
    q=[(-8.52,3.62),(-8.36,3.905),(-7.93,3.905),(-7.64,3.62)]; L.prisme([(x,0,z) for x,z in q],(0,.87,0),'coffre','grille'); L.poly([(-8.30,.8715,3.86),(-7.97,.8715,3.86),(-7.84,.8715,3.77),(-8.30,.8715,3.77)],'cvc',(0,1,0))
def joints_toit(L,X): [L.poly([(x-.006,p[0]+.001,p[1]+.0015),(x+.006,p[0]+.001,p[1]+.0015),(x+.006,q[0],q[1]+.0015),(x-.006,q[0],q[1]+.0015)],'joint',(0,.3,1)) for x in X for p,q in zip(TOIT[5:],TOIT[6:])]
def toiture():
    L=Lot(); cvc(L)
    # coffret noir (P005 et P008)
    L.boite(4.863,5.992,0,.690,3.63,3.892,'coffret'); L.boite(4.905,5.935,0,.660,3.892,3.912,'coffret'); [L.boite(x,x+.05,.69,.73,3.63,3.68,'acier') for x in (4.95,5.08,5.65,5.78)]
    # plaques d'antenne inclinées, contrefiches et ailerons
    a,b=np.array([6.295,.895,3.652]),np.array([6.295,.556,3.934]); d=np.array([.505,0,0]); m=np.array([0,.282,.339]); m/=np.linalg.norm(m); L.prisme([a,a+d,b+d,b],-m*.006,'cvc'); [L.prisme([(x,.88,3.655),(x,.556,3.925),(x,.556,3.68)],(.005,0,0),'coffret') for x in (6.30,6.79)]
    c=(a+b)/2+d*.5+(b-a)*.06; e=(b-a)/np.linalg.norm(b-a); f=[(-.125,.0),(-.05,.045),(.03,.062),(.10,.052),(.12,.0)]; ba=[c+np.array([u,0,0])+e*w for u,w in ((-.13,-.0),(-.06,.032),(.06,.036),(.125,.024),(.125,-.024),(.06,-.036),(-.06,-.032))]; cr=[c+np.array([u,0,0])+m*h for u,h in f]
    for i,j in (((0,1,2,3),(0,1,2,3)),): 
        for sg,ids in ((1,(0,1,2,3)),(-1,(0,6,5,4))):
            for k in range(3): L.poly([ba[ids[k]],ba[ids[k+1]],cr[k+1],cr[k]],'joint',m+e*sg*2)
    L.poly([ba[3],ba[4],cr[4]],'joint',(1,0,0)); L.poly([ba[3],cr[3],ba[4]],'joint',(1,0,0))
    # raccord de toit vers la cabine, plus haute que la caisse
    TN=[tuple(p) for p in N.TOIT_NEZ[3:]]; tb=[(p[0],zt(p[0])) for p in TN]; ti=[(p[0],max(p[1]-.004,q[1]+.002)) for p,q in zip(TN,tb)]
    L.grille([[(7.47,y,z+.001) for y,z in tb],[(7.565,*p) for p in ti],[(AV,*p) for p in ti]],'toit',(-.2,.3,1)); L.poly([(7.47,*tb[0]),(7.565,*ti[0]),(AV,*ti[0]),(AV,*tb[0])],'joint',(0,1,0)); L.grille([[(AV,*p) for p in ti],[(AV,p[0],p[1]-.04) for p in ti]],'joint',(1,0,0))
    # rail de toiture, coffret, capotage arrière (positions ESTIMÉES)
    L.boite(-8.50,-2.87,1.062,1.098,3.605,3.652,'coffret'); 
    capot(L); joints_toit(L,(-4.485,4.2))
    L.miroir(); L.boite(-2.72,-1.42,.02,.60,3.63,3.800,'coffret'); L.boite(-2.76,-1.38,-.02,.64,3.800,3.815,'coffret'); [L.boite(x,x+.05,.60,.625,3.66,3.76,'chassis') for x in (-2.5,-1.7)]; L.boite(-6.20,-5.98,-.98,-.78,3.64,3.80,'barre'); objet(L,'toiture','Roof',angle=30)
def pantographe():
    zf=3.80
    for nom,kn,te in (('pantographe_replie',(-8.24,3.93),(-5.69,3.955)),('pantographe_leve',(-7.85,5.04),(-5.55,6.16))):
        L=Lot()
        for s in (1,-1):
            L.boite(-7.05,-5.85,s*.40,s*.45,zf-.03,zf+.02,'chassis'); [L.tube([(x,s*.425,3.68),(x,s*.425,3.70),(x,s*.425,3.72),(x,s*.425,3.74),(x,s*.425,3.77)],[.045,.030,.045,.030,.040],'barre',10) for x in (-6.95,-5.95)]
        [L.boite(x-.03,x+.03,-.45,.45,zf-.03,zf+.02,'chassis') for x in (-7.0,-6.45,-5.9)]; L.tube([(-6.45,-.20,zf+.06),(-6.45,.20,zf+.06)],.045,'chassis',12)
        k=np.array([kn[0],0,kn[1]]); f=np.array([-6.45,0,zf+.06]); t=np.array([te[0],0,te[1]]); L.tube([f,f+(k-f)*.5,k],[.050,.043,.036],'chassis',10); L.tube([(-6.62,.07,zf+.03),k+[-.06,.07,-.07]],.012,'chassis',6); L.tube([k-[0,.16,0],k+[0,.16,0]],.038,'chassis',10)
        for s in (1,-1): L.tube([k+[0,s*.13,0],t+[-.02,s*.40,-.07]],[.026,.017],'chassis',8); L.tube([(-6.42,s*.14,zf+.05),(-5.97,s*.14,zf+.04)],.022,'chassis',8)
        L.tube([k+[.05,0,.05],t+[0,0,-.06]],.008,'chassis',5); L.tube([t+[-.02,-.42,-.07],t+[-.02,.42,-.07]],.016,'chassis',8)
        for u in (-.15,.15): L.boite(t[0]+u-.018,t[0]+u+.018,-.52,.52,t[2]-.005,t[2]+.018,'joint'); L.boite(t[0]+u-.021,t[0]+u+.021,-.54,.54,t[2]-.022,t[2]-.005,'acier'); [L.tube([t+[u,s*.53,-.01],t+[u,s*.66,-.03],t+[u,s*.76,-.10],t+[u,s*.80,-.19]],.010,'acier',6) for s in (1,-1)]
        [L.boite(t[0]-.15,t[0]+.15,s*.40-.012,s*.40+.012,t[2]-.055,t[2]-.022,'chassis') for s in (1,-1)]; o=objet(L,nom,'Equipment'); o.hide_render=o.hide_viewport=nom.endswith('leve')
# ---------------------------------------------------------------- dessous
def accessoires():
    """Pattes, longerons et câbles sous caisse, moitié gauche : communs aux trois voitures."""
    L=Lot()
    for a in np.arange(-4.6,4.5,.62): L.boite(a,a+.10,1.02,1.25,.83,.925,'chassis'); L.boite(a+.16,a+.24,1.10,1.22,.80,.90,'cvc'); L.tube([(a+.05,1.13,.80),(a+.05,1.13,.93)],.012,'acier',6); L.boite(a+.30,a+.44,1.00,1.16,.835,.90,'joint')
    L.boite(-4.7,4.6,1.225,1.27,.895,.935,'chassis'); L.boite(-4.7,4.6,.70,.80,.84,.92,'chassis')
    [L.tube([(-4.6,q,z),(4.4,q,z)],.022,'caoutchouc',6) for q,z in ((1.0,.87),(.93,.88),(.86,.87))]
    return L
def dessous():
    """Côté gauche : P005 et P007. Côté droit : P006 et rame voisine de P010. Les deux côtés sont différents."""
    G_,D=Lot(),Lot(); L=G_; y=1.20
    def coffre(a,b,z0,z1,k='coffre',vis=0,y=1.20): L.boite(a,b,.02,y,z0,z1,k); L.boite(a+.02,b-.02,y,y+.006,z0+.02,z1-.02,k); [L.disque((x,y+.006,z),(0,1,0),.012,'acier',8,.006) for x in np.linspace(a+.12,b-.12,vis) for z in (z0+.07,z1-.07)]
    def triangle(x,z,y,r=.05): L.poly([(x-r,y,z-r*.8),(x+r,y,z-r*.8),(x,y,z+r)],'alerte',(0,1,0)); L.poly([(x-r*.24,y+.003,z-r*.5),(x+r*.24,y+.003,z-r*.5),(x,y+.003,z+r*.5)],'joint',(0,1,0))
    coffre(1.21,2.80,.34,.785,vis=6); triangle(2.0,.57,y+.0075)
    coffre(-.185,.925,.36,.815,vis=3); [L.boite(x-.012,x+.012,y+.006,y+.035,.55,.67,'joint') for x in (.17,.57)]; triangle(.38,.68,y+.010,.022)
    L.boite(2.80,3.54,0,1.10,.34,.76,'joint'); [L.tube([(x,1.05,.40),(x,1.05,.42),(x,1.05,.76),(x,1.05,.78)],[.06,.075,.075,.06],'cvc',14) for x in (3.62,3.80)]; L.boite(3.64,3.78,1.05,1.17,.42,.70,'cvc'); L.boite(3.66,3.76,1.17,1.175,.58,.66,'feu_rouge'); L.boite(3.60,4.05,.30,1.0,.42,.80,'chassis')
    coffre(-1.43,-.82,.36,.835); L.boite(-1.32,-.98,y+.006,y+.008,.44,.76,'joint'); [L.boite(x,x+.03,y+.008,y+.02,.50,.70,'acier') for x in (-1.25,-1.15,-1.05)]; coffre(-2.33,-1.44,.35,.815,vis=4); [L.boite(a,a+.32,y+.006,y+.022,.43,.71,'coffre') for a in (-2.25,-1.86)]; coffre(-3.14,-2.34,.345,.81,vis=4); [L.poly([(x,y+.010+d,.55),(x+.06,y+.010+d,.55),(x+.06,y+.010+d,.68),(x,y+.010+d,.68)],'alerte',(0,1,0)) for x,d in ((-2.72,0),(-1.74,.016))]
    for i in range(5): z=.45+.06*i; L.tube([(-.82,1.08,z),(-.60,1.14,z-.05-.01*i),(-.38,1.14,z-.04),(-.185,1.05,z+.02)],.020,'caoutchouc',6)
    L.boite(-.82,-.185,.02,1.0,.36,.82,'joint')
    L=D; y=1.10
    coffre(1.15,2.85,.27,.755,vis=0,y=y); [L.poly([(x-.02,y+.010,.655),(x+.02,y+.010,.655),(x+.02,y+.010,.70),(x-.02,y+.010,.70)],'alerte',(0,1,0)) for x in (1.32,2.0,2.68)]; [triangle(x,.52,y+.010,.032) for x in (1.62,1.92,2.22)]; L.disque((2.5,y+.010,.53),(0,1,0),.034,'barre',12,.001); L.disque((2.5,y+.013,.53),(0,1,0),.020,'feu_rouge',12,.001); [L.boite(x-.03,x+.03,y-.02,y+.012,.255,.275,'chassis') for x in (1.35,2.0,2.65)]
    L.boite(2.88,3.95,.02,1.02,.285,.638,'coffre'); L.boite(3.10,3.68,1.02,1.027,.50,.515,'joint'); L.boite(3.10,3.115,1.02,1.027,.42,.515,'joint'); [L.disque((x,1.02,.31),(0,1,0),.012,'acier',8,.006) for x in np.linspace(3.0,3.85,4)]; [L.boite(x,x+.12,.75,1.0,.638,.86,'chassis') for x in (2.95,3.30,3.68)]
    coffre(-1.45,-.15,.25,.712,vis=3,y=y); [L.tube([(x,y+.006,.44),(x,y+.04,.45),(x,y+.04,.54),(x,y+.006,.55)],.009,'joint',6) for x in (-1.05,-.55)]; coffre(-2.35,-1.47,.255,.718,vis=2,y=y)
    L.boite(-.15,1.15,.02,.72,.30,.80,'joint'); L.boite(.02,.40,.72,.98,.36,.62,'chassis'); [L.tube([(x,.92,.62),(x,.92,.70),(x,.92,.74)],[.035,.035,.02],'laiton',8) for x in (.55,.68,.81)]; L.tube([(.45,.92,.66),(.95,.92,.66)],.018,'acier',6); L.tube([(.95,.92,.66),(1.0,.92,.55),(.95,.90,.40)],.014,'caoutchouc',6); L.boite(.45,.95,.80,.92,.40,.58,'coffre')
    L.boite(1.15,3.2,1.12,1.20,.785,.862,'cvc'); [L.boite(x,x+.04,1.10,1.21,.775,.875,'chassis') for x in (1.6,2.3,2.9)]
    D.V=[(x,-y,z) for x,y,z in D.V]; D.F=[f[::-1] for f in D.F]; L=Lot(); L.ajoute(G_); L.ajoute(D)
    M_=accessoires(); L0,L=L,M_
    c=(7.655,1.25,.845); pl=[(7.50,.935),(7.80,.935),(7.80,.86),(7.74,.77),(7.66,.755),(7.57,.79)]; L.prisme([(x,1.235,z) for x,z in pl],(0,.022,0),'coffre'); L.disque((7.655,1.2575,.845),(0,1,0),.034,'joint',14,.0015)     # platine percée sous le joint de cabine
    M_.miroir(); L0.ajoute(M_); objet(L0,'dessous','Underframe',angle=35)
def roue(L,x,s,r=.43):
    pr=[(.0,.06),(.10,.06),(.115,.025),(r-.085,.022),(r-.065,.062),(r,.066),(r+.001,.0),(r+.004,-.050),(r+.028,-.058),(r+.028,-.072),(r-.01,-.074),(r-.065,-.070),(r-.085,-.028),(.13,-.028),(.12,-.075),(0,-.075)]; n=36
    G_=[[(x+q*math.cos(2*math.pi*j/n),s*(.7825+w),r+q*math.sin(2*math.pi*j/n)) for j in range(n)] for q,w in pr]
    for i,(a,b) in enumerate(zip(G_,G_[1:])):
        c=((pr[i][0]+pr[i+1][0])/2,(pr[i][1]+pr[i+1][1])/2); d=(pr[i+1][0]-pr[i][0],pr[i+1][1]-pr[i][1]); nr,nw=-d[1],d[0]
        for j in range(n): l=(j+1)%n; t=2*math.pi*(j+.5)/n; L.poly([a[j],a[l],b[l],b[j]],'acier' if pr[i][0]>=r-.001 and pr[i+1][0]>=r-.001 else 'roue',(nr*math.cos(t),s*nw,nr*math.sin(t)))
def bogie(i,xb,av):
    e=g['empattement']/2; r=g['roue']/2; L=Lot(); y=1.03
    hz=[(-e-.30,.575),(-e+.16,.612),(-.75,.612),(-.58,.490),(.24,.520),(.38,.615),(e-.14,.612),(e+.34,.600)]; bz=[(e+.34,.500),(e-.14,.505),(.46,.480),(.24,.375),(-.58,.355),(-.72,.470),(-e+.16,.500),(-e-.30,.480)]
    P=[(x,z) for x,z in hz+bz]; hz_,bz_=hz,bz[::-1]                                             # longeron extérieur à col de cygne
    for (a,za),(b,zb),(c,zc),(d,zd) in zip(hz_,hz_[1:],bz_,bz_[1:]):
        for yy,h in ((y+.055,1),(y-.055,-1)): L.poly([(a,yy,za),(b,yy,zb),(d,yy,zd),(c,yy,zc)],'chassis',(0,h,0))
        L.poly([(a,y-.055,za),(b,y-.055,zb),(b,y+.055,zb),(a,y+.055,za)],'chassis',(0,0,1)); L.poly([(c,y-.055,zc),(d,y-.055,zd),(d,y+.055,zd),(c,y+.055,zc)],'chassis',(0,0,-1))
    for i,h in ((0,-1),(-1,1)): x=hz[i][0]; L.poly([(x,y-.055,hz_[i][1]),(x,y+.055,hz_[i][1]),(x,y+.055,bz_[i][1]),(x,y-.055,bz_[i][1])],'chassis',(h,0,0))
    for m in (1,-1):
        x=m*e; L.boite(x-.19,x+.19,y-.06,y+.075,.290,.462,'chassis'); L.tube([(x,y+.07,r),(x,y+.125,r)],[.098,.085],'coffre',16); [L.disque((x+.065*math.cos(a),y+.118,r+.065*math.sin(a)),(0,1,0),.010,'acier',6,.008) for a in np.arange(.5,6.5,math.pi/2)]
        L.tube([(x,y,.462),(x,y,.475),(x,y,.488),(x,y,.500),(x,y,.512)],[.135,.120,.135,.120,.135],'caoutchouc',16); L.tube([(x,y,.612),(x,y,.640)],[.10,.085],'chassis',12)
        L.boite(x-.10,x+.10,.55,.70,.60,.72,'chassis'); L.boite(x-m*.55,x-m*.42,.62,.90,.30,.56,'chassis')                              # frein
    L.tube([(0,.98,.45),(0,.98,.565)],.20,'chassis',18); L.tube([(0,.98,.565),(0,.98,.61),(0,.98,.665),(0,.98,.725),(0,.98,.765)],[.215,.262,.272,.258,.20],'caoutchouc',20); L.tube([(0,.98,.765),(0,.98,.80)],.21,'cvc',18); L.boite(-.30,.30,.55,1.12,.80,.935,'chassis')   # suspension pneumatique
    L.boite(-.22,.09,y+.057,y+.17,.330,.515,'cvc'); L.boite(-.20,.07,y+.17,y+.175,.350,.495,'cvc'); L.tube([(-.10,y+.16,.515),(-.10,y+.16,.55),(-.18,y+.12,.58)],.012,'alerte',6)     # coffret gris
    L.tube([(-.555,1.12,.36),(-.575,1.12,.52)],.030,'acier',10); L.tube([(-.572,1.12,.50),(-.612,1.12,.86)],.062,'grille',14); L.tube([(-.610,1.12,.845),(-.620,1.12,.93)],.066,'acier',14); L.boite(-.62,-.48,1.03,1.17,.335,.375,'chassis')     # amortisseur incliné
    L.tube([(.31,1.18,.17+i*.0225) for i in range(34)],[.034 if i%2 else .042 for i in range(34)],'chassis',8); L.tube([(.31,1.13,.185),(.31,1.23,.185)],.045,'chassis',10); L.boite(.22,.62,1.04,1.15,.165,.215,'chassis'); L.boite(.27,.35,1.10,1.22,.92,.94,'chassis')     # barre verticale à soufflet
    L.tube([(.56,1.15,.40),(.56,1.15,.93)],.009,'acier',6); L.boite(.52,.60,1.10,1.18,.78,.83,'cvc'); L.boite(.545,.60,1.18,1.185,.785,.825,'alerte'); L.tube([(.50,1.02,.55),(.50,1.12,.55)],.055,'chassis',12); L.boite(.42,.56,1.02,1.10,.36,.52,'chassis')
    L.boite(1.075,1.29,y+.125,y+.20,.275,.510,'coffre'); [L.disque((x,y+.20,z),(0,1,0),.011,'acier',8,.006) for x in (1.11,1.255) for z in (.31,.385,.475)]; [L.boite(x,x+.035,y+.11,y+.18,.19,.275,'cvc') for x in (1.09,1.24)]; L.tube([(.42,1.17,.225),(1.05,1.18,.225),(1.45,1.16,.24),(1.66,1.10,.33)],.010,'cvc',6)
    for q in (([(.90,1.12,.86),(.86,1.19,.62),(.84,1.20,.34),(1.06,1.19,.26)]),([(1.30,1.20,.45),(1.52,1.22,.42),(1.42,1.20,.24),(1.10,1.18,.235)]),([(-1.25,1.14,.75),(-1.42,1.18,.55),(-1.30,1.18,.32),(-1.10,1.15,.30)]),([(-1.0,1.12,.78),(-.95,1.17,.60),(-1.08,1.17,.42),(-1.15,1.14,.40)])): p=np.array(q); L.tube([(1-t)**3*p[0]+3*(1-t)**2*t*p[1]+3*(1-t)*t*t*p[2]+t**3*p[3] for t in np.linspace(0,1,8)],.012,'caoutchouc',5)
    L.miroir(); L.boite(-.30,.30,-1.0,1.0,.36,.52,'chassis'); [L.boite(m*.34,m*.95,-.30*m-.22,-.30*m+.22,.26,.60,'chassis') for m in (1,-1)]; [L.tube([(m*.95,-.30*m+.30,r),(m*.95,-.30*m+.52,r)],.24,'coffre',16) for m in (1,-1)]     # traverse, moteurs, réducteurs
    if av:                                                  # nez de bogie : coffrets et barre basse (P009, P010, P006)
        for s in (1,-1): L.boite(1.46,1.70,s*1.0,s*1.06,.47,.56,'chassis'); L.boite(1.70,1.98,s*.89,s*1.075,.265,.528,'coffre'); L.disque((1.98,s*1.0,.47),(1,0,0),.028,'joint',12,.012); [L.boite(1.76,1.80,s*q-.02,s*q+.02,.17,.27,'chassis') for q in (.96,1.06)]
        L.boite(1.74,1.79,-1.13,1.13,.118,.185,'cvc')
    objet(L,f'bogie{i}','Bogies',(0,0,0),35).location=(xb,0,0)
    for m in (1,-1):
        L=Lot(); [roue(L,0,s,r) for s in (1,-1)]; L.tube([(0,-.72,r),(0,.72,r)],.085,'roue',14); L.V=[(x,y_,z-r) for x,y_,z in L.V]; o=objet(L,f'bogie{i}_essieu{"A" if m>0 else "B"}','Wheels'); o.location=(xb+m*e,0,r)
def interieur(typ='E'):
    import modele_mr_interieur; modele_mr_interieur.monter(sys.modules[__name__],typ)
def finir(fichier,titre):
    tri={o.name:sum(len(p.vertices)-2 for p in o.data.polygons) for o in OBJ}; print('TRIANGLES',sum(tri.values()),json.dumps(tri))
    t=bpy.data.texts.new('LISEZMOI'); t.write(titre+" Généré par script : corriger le script, pas ce fichier. Statut des cotes : MODELE_MR_EXTREMITE.md et MODELES_MR_INTERMEDIAIRES.md.")
    bpy.context.view_layer.update(); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,fichier),compress=True)
if __name__=='__main__':
    caisse(); portes(); nez(); anneau(); masque(); carenages(); attelage(); toiture(); pantographe(); dessous(); toles('ar',-1); bogie(1,-6.0,0); bogie(2,6.0,1); interieur()
    for n,v in (('anneau_avant',True),('anneau_arriere',False)): o=bpy.data.objects[n]; o.hide_render=o.hide_viewport=not v
    finir('MR_motrice_extremite.blend',"Motrice d'extrémité MR3V / MR6V, extérieur détaillé.")
