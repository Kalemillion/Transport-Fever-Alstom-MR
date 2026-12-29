"""Maquettes 1:1 (blockouts) MR3V, MR6V, MRV. blender --background --python blender_maquettes.py -- MR3V [rendu] [fbx]
Volumes simplifiés issus de geometrie.py et formes.py : base de contrôle, pas un modèle final."""
import bpy, sys, os, math, json
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
import geometrie as G, formes as F
arg=sys.argv[sys.argv.index('--')+1:]; NOM=arg[0]; R=G.RACINE; OUT=os.path.join(R,'maquettes')
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; S.unit_settings.system='METRIC'; S.unit_settings.scale_length=1; S.render.fps=24
COL={}
for c in 'References Body Front Roof Underframe Bogies Wheels Doors Windows Interior Intercirculation Couplers Lights Equipment Animations Collision LODs'.split(): COL[c]=bpy.data.collections.new(c); S.collection.children.link(COL[c])
def lin(h): return tuple((lambda c:c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4)(int(h[i:i+2],16)/255) for i in (1,3,5))+(1,)
MD={}
def M(n,h,rug=.5,met=0,alpha=1,em=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes.get('Principled BSDF'); b.inputs['Base Color'].default_value=lin(h); b.inputs['Roughness'].default_value=rug; b.inputs['Metallic'].default_value=met; b.inputs['Alpha'].default_value=alpha; m.diffuse_color=lin(h)[:3]+(alpha,)
    if em: b.inputs['Emission Color'].default_value=lin(h); b.inputs['Emission Strength'].default_value=em
    MD[n]=m
co=json.load(open(os.path.join(H,'entrees','couleurs.json'))); fam=G.RAMES[NOM]['fam']
M('bleu','#4A8FD6' if fam=='MR6' else '#4B83D8',.25); M('blanc','#E9E9E6',.3); M('gris','#94979C',.4); M('toit','#DADCDD',.55); M('noir','#0C0D0F',.12); M('verre','#22333D',.05,0,.45); M('soufflet','#141414',.85)
M('chassis','#33363A',.6,.2); M('acier','#9A9DA0',.28,1); M('cvc','#8A8F95',.5,.3); M('led_avant','#FFFFFF',.3,0,1,4); M('led_arriere','#FF2A14',.3,0,1,3); M('sol','#B4B6B8' if fam=='MR6' else '#4A4C50',.7); M('paroi','#D9D7D2',.5); M('plafond','#A9ACAF',.45); M('led_int','#FFF6E8',.3,0,1,5); M('ecran','#0A0A0C',.15)
M('s_bleu','#2F7EC4',.9); M('s_rouge','#B51E2B',.9); M('s_vert','#86BC2F',.9); M('coque','#1B4F6B' if fam=='MR6' else '#C9CCCE',.4); M('barre','#EFEDE8',.35); M('patin','#A8742A',.6,.5)
def mesh(n,V,Fc,mats,idx=None):
    m=bpy.data.meshes.new(n); m.from_pydata(V,[],Fc); [m.materials.append(MD[k]) for k in mats]
    if idx: [setattr(p,'material_index',i) for p,i in zip(m.polygons,idx)]
    m.validate(); m.update(); return m
class Lot:
    """Accumule des boîtes et surfaces dans un seul maillage."""
    def __init__(s): s.V=[]; s.F=[]; s.I=[]; s.m=[]
    def mi(s,k):
        if k not in s.m: s.m.append(k)
        return s.m.index(k)
    def quad(s,p,k,inv=0): n=len(s.V); s.V+=p; q=list(range(n,n+len(p))); s.F.append(q[::-1] if inv else q); s.I.append(s.mi(k))
    def box(s,x0,x1,y0,y1,z0,z1,k):
        n=len(s.V); s.V+=[(x,y,z) for x in (min(x0,x1),max(x0,x1)) for y in (min(y0,y1),max(y0,y1)) for z in (min(z0,z1),max(z0,z1))]
        for f in ((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)): s.F.append([n+i for i in f]); s.I.append(s.mi(k))
    def tube(s,a,b,r,k,n=10):
        from mathutils import Vector as Ve
        a,b=Ve(a),Ve(b); d=(b-a).normalized(); u=d.orthogonal().normalized(); w=d.cross(u); m=len(s.V)
        for p in (a,b): s.V+=[tuple(p+r*(math.cos(2*math.pi*i/n)*u+math.sin(2*math.pi*i/n)*w)) for i in range(n)]
        for i in range(n): s.F.append([m+i,m+(i+1)%n,m+n+(i+1)%n,m+n+i]); s.I.append(s.mi(k))
        s.F+=[[m+i for i in range(n)][::-1],[m+n+i for i in range(n)]]; s.I+=[s.mi(k)]*2
    def fin(s,n): return mesh(n,s.V,s.F,s.m,s.I)
def souder(m,d=.0005):
    import bmesh
    b=bmesh.new(); b.from_mesh(m); bmesh.ops.remove_doubles(b,verts=b.verts,dist=d); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(m); b.free(); m.shade_smooth()
def ysec(f,z,e=0):
    q=F.SECTION[f]
    if z<=q[0][1]: return q[0][0]-e
    for (a,za),(b,zb) in zip(q,q[1:]):
        if z<=zb: return a+(b-a)*(z-za)/(zb-za)-e
    return 0
def mat_z(g,z): Z=g['z']; return 'gris' if z<Z['gris'] else 'blanc' if z<Z['bleu'] else 'bleu' if z<Z['bleu_haut'] else 'toit'
def rects(g,portes=1):
    Z=g['z']; r=[(a,b,Z['vitre_bas'],Z['vitre_haut']) for a,b in g['vitres']+([g['cabine_vitre']] if g['cabine_vitre'] else [])]
    return r+([(p-g['vantaux']/2,p+g['vantaux']/2,g['plancher'],Z['porte_haut']) for p in g['portes']] if portes else [])
def peau(L,g,e=0,mat=None,trous=1,z0=None):
    """Caisse : flancs percés, toit, plancher bas."""
    f=g['famille']; Z=g['z']; T=rects(g) if trous else []; q=F.SECTION[f]; z0=z0 or Z['bas_caisse']
    xs=sorted({g['arr'],g['av'],*[v for t in T for v in t[:2]]}); zs=sorted({z0,*[z for _,z in q if z>z0],*([Z[k] for k in('gris','bleu','bleu_haut')] if not e else []),*[v for t in T for v in t[2:]]}); zs=[z for z in zs if z<=q[-2][1]]
    for s in (1,-1):
        for a,b in zip(xs,xs[1:]):
            for c,d in zip(zs,zs[1:]):
                mx,mz=(a+b)/2,(c+d)/2
                if any(t[0]<mx<t[1] and t[2]<mz<t[3] for t in T): continue
                P=[(a,s*ysec(f,c,e),c-e*(c>3.3)),(b,s*ysec(f,c,e),c-e*(c>3.3)),(b,s*ysec(f,d,e),d-e*(d>3.3)),(a,s*ysec(f,d,e),d-e*(d>3.3))]
                L.quad(P,mat or mat_z(g,mz),(s>0)!=(e>0))
        c=q[-2][1]; L.quad([(g['arr'],s*ysec(f,c,e),c-e),(g['av'],s*ysec(f,c,e),c-e),(g['av'],0,q[-1][1]-e),(g['arr'],0,q[-1][1]-e)],mat or 'toit',(s>0)!=(e>0))
    if not e: y=ysec(f,z0); L.quad([(g['arr'],-y,z0),(g['av'],-y,z0),(g['av'],y,z0),(g['arr'],y,z0)],'chassis',1)
def about(L,g,x,sens):
    f=g['famille']; q=[(y,z) for y,z in F.SECTION[f]]; n=len(q); por=[(.65,g['plancher']),(.65,1.5),(.65,2.0),(.65,2.6),(.65,3.05),(.6,3.12),(.3,3.12),(0,3.12)][:n]
    for s in (1,-1):
        for i in range(n-1): L.quad([(x,s*q[i][0],q[i][1]),(x,s*q[i+1][0],q[i+1][1]),(x,s*por[i+1][0],por[i+1][1]),(x,s*por[i][0],por[i][1])],'noir',(s>0)!=(sens>0))
    L.quad([(x,-q[0][0],q[0][1]),(x,q[0][0],q[0][1]),(x,.65,g['plancher']),(x,-.65,g['plancher'])],'noir',sens<0)
def rayon(P,t,c):
    dx,dz=math.cos(t),math.sin(t); best=0
    for (a,b),(a2,b2) in zip(P,P[1:]+P[:1]):
        ex,ez=a2-a,b2-b; D=dx*(-ez)+ex*dz
        if abs(D)<1e-12: continue
        r=(a*(-ez)+ex*(b-c))/D; u=(dx*(b-c)-dz*a)/D
        if r>0 and -1e-9<=u<=1+1e-9: best=max(best,r)
    return best
NT=144
def anneaux(g):
    f=g['famille']; c=2.62; r=F.RAYON[f]; e=F.EP_ANNEAU[f]
    bl=[(0,3.52),(1.12,3.42),(1.345,3.257),(1.40,2.5),(1.40,1.93),(1.2,1.50),(.8,1.30),(0,1.24)] if f=='MR6' else [(0,3.62),(.80,3.58),(1.12,3.34),(1.20,2.58),(1.23,1.92),(1.0,1.42),(.75,1.24),(0,1.18)]
    A=F.ANNEAU_EXT[f]; C=dict(face=F.ferme(F.FACE[f],r),bleu=F.ferme(bl,r),ext=F.ferme(A,r),vitre=F.ferme(F.VITRE[f],r)); sec=F.ferme(list(reversed(F.SECTION[f])))
    T=[2*math.pi*i/NT for i in range(NT)]; rr={k:[rayon(v,t,c) for t in T] for k,v in C.items()}; rr['sec']=[rayon(sec,t,c) for t in T]
    rr['bleu']=[min(a,b-.004) for a,b in zip(rr['bleu'],rr['face'])]; rr['ext']=[min(a,b-.006) for a,b in zip(rr['ext'],rr['bleu'])]; rr['int']=[a-e for a in rr['ext']]; rr['vitre']=[min(a,b-.01) for a,b in zip(rr['vitre'],rr['int'])]
    w={'MR6':.667,'MRV':.583}[f]; rr['levre']=[a+w*(b-a) for a,b in zip(rr['face'],rr['bleu'])]   # passe par la pointe du nez
    def pt(k,i,dx=0,fac=1): y=rr[k][i]*fac*math.cos(T[i]); z=c+rr[k][i]*fac*math.sin(T[i]); return (max(F.x_face(f,y,z),g['av']+.06)+dx,y,z)
    return rr,T,c,pt
def bande(L,A,B,k): [L.quad([A[i],A[(i+1)%len(A)],B[(i+1)%len(B)],B[i]],k if isinstance(k,str) else k(i)) for i in range(len(A))]
def nez(g):
    rr,T,c,pt=anneaux(g); Z=g['z']; f=g['famille']; ring=lambda k,dx=0,fac=1:[pt(k,i,dx,fac) for i in range(NT)]
    s0=[(g['av'],rr['sec'][i]*math.cos(T[i]),c+rr['sec'][i]*math.sin(T[i])) for i in range(NT)]; f0=ring('face'); L=Lot()
    def km(i,u=0): z=(s0[i][2]+s0[(i+1)%NT][2])/2; Z=dict(g['z']); Z['bleu']+=(1.42-Z['bleu'])*u; return 'chassis' if z<Z['bas_caisse']+.01 else 'gris' if z<Z['gris']-.1 else 'blanc' if z<Z['bleu'] else 'bleu' if z<Z['bleu_haut'] else 'toit'
    N=8; Rg=[]                                   # nappe caisse -> face, coupée exactement aux limites de couleur
    for j in range(N+1): u=j/N; Rg.append([(tuple(a+(b-a)*w for a,b,w in zip(s0[i],f0[i],(u,u*u,u*u))),s0[i][2],u) for i in range(NT)])
    lim=[lambda u:Z['bas_caisse']+.01,lambda u:Z['gris']-.1*u,lambda u:Z['bleu']+(1.42-Z['bleu'])*u,lambda u:Z['bleu_haut']]; nm=['chassis','gris','blanc','bleu','toit']
    def coupe(P,h):
        a,b=[],[]
        for p,q in zip(P,P[1:]+P[:1]):
            hp,hq=p[1]-h(p[2]),q[1]-h(q[2]); (b if hp>=0 else a).append(p)
            if (hp>=0)!=(hq>=0): t_=hp/(hp-hq); m=(tuple(x+(y-x)*t_ for x,y in zip(p[0],q[0])),p[1]+(q[1]-p[1])*t_,p[2]+(q[2]-p[2])*t_); a.append(m); b.append(m)
        return a,b
    for j in range(N):
        for i in range(NT):
            k=(i+1)%NT; P=[Rg[j][i],Rg[j][k],Rg[j+1][k],Rg[j+1][i]]
            for h,n_ in zip(lim,nm):
                a,P=coupe(P,h)
                if len(a)>2: L.quad([x[0] for x in a],n_)
                if len(P)<3: break
            if len(P)>2: L.quad([x[0] for x in P],'toit')
    bande(L,f0,ring('levre'),'blanc'); bande(L,ring('levre'),ring('bleu'),'blanc'); bande(L,ring('bleu'),ring('ext'),'bleu'); face=L.fin('nez'); souder(face)
    def pt2(i,w): r=rr['int'][i]*(1-w)+rr['vitre'][i]*w; y=r*math.cos(T[i]); z=c+r*math.sin(T[i]); return (max(F.x_face(f,y,z),g['av']+.06)-.004,y,z)
    P=Lot(); [bande(P,[pt2(i,j/6) for i in range(NT)],[pt2(i,(j+1)/6) for i in range(NT)],'noir') for j in range(6)]
    zw=1.90; P.tube((F.x_face(fam,.5,zw)+.03,.5,zw),(F.x_face(fam,.1,zw+.28)+.05,.1,zw+.28),.012,'noir',6); P.tube((F.x_face(fam,.1,zw+.28)+.05,.1,zw+.28),(F.x_face(fam,.75,zw+.26)+.05,-.7,zw+.26),.012,'noir',6)
    V=Lot(); K=4
    for j in range(K): a,b=1-j/K,1-(j+1)/K; bande(V,ring('vitre',-.006,a),ring('vitre',-.006,max(b,.001)),'verre')
    led={}
    for n in ('led_avant','led_arriere'):
        Q=Lot(); bande(Q,ring('ext',.004),ring('int',.004),n)
        if g['famille']=='MRV':
            zs=[1.42,1.52,1.62]; w=[.72,.78,.86]
            for a in range(2):
                for b in range(12):
                    y=lambda t,q:-w[q]+2*w[q]*t/12; Q.quad([(F.x_face('MRV',y(b+u,a+v),zs[a+v])+.008,y(b+u,a+v),zs[a+v]) for u,v in ((0,0),(1,0),(1,1),(0,1))],n)
        led[n]=Q.fin(n)
    return face,P.fin('masque'),V.fin('pare_brise'),led
def cyl_roue(r):
    L=Lot(); n=40
    for a,b,q in ((-.065,.065,r),(-.095,-.065,r+.03)):
        k=len(L.V)
        for y in (a,b): L.V+=[(q*math.cos(2*math.pi*i/n),y,q*math.sin(2*math.pi*i/n)) for i in range(n)]
        for i in range(n): L.F.append([k+i,k+n+i,k+n+(i+1)%n,k+(i+1)%n]); L.I.append(L.mi('acier'))
        L.F+=[[k+i for i in range(n)],[k+n+i for i in range(n)][::-1]]; L.I+=[L.mi('chassis')]*2
    return L.fin('roue')
def construire(g,panto):
    """Renvoie [(collection, nom, maillage, position)] pour une voiture, origine au centre, rail à Z = 0."""
    f=g['famille']; Z=g['z']; o=[]; add=lambda c,n,m,p=(0,0,0),r=0:o.append((c,n,m,p,r)); h=g['largeur']/2; pl=g['plancher']
    L=Lot(); peau(L,g); about(L,g,g['arr'],-1); 
    if not g['nez']: about(L,g,g['av'],1)
    add('Body','caisse',L.fin('caisse'))
    L=Lot(); 
    for a,b,z0,z1 in rects(g,0):
        for s in (1,-1): L.quad([(a,s*(ysec(f,z0)-.012),z0),(b,s*(ysec(f,z0)-.012),z0),(b,s*(ysec(f,z1)-.012),z1),(a,s*(ysec(f,z1)-.012),z1)],'verre',s>0)
    add('Windows','baies',L.fin('baies'))
    va=g['vantaux']/2; q=g['vitre_porte']
    for i,p in enumerate(g['portes'],1):
        for s in (1,-1):
            for m in (1,-1):
                L=Lot(); xs=[0,q[0],q[1],va]; zs=sorted({pl,Z['gris'],Z['bleu'],Z['vitre_bas'],2.55,Z['vitre_haut'],Z['porte_haut']})
                for a,b in zip(xs,xs[1:]):
                    for c,d in zip(zs,zs[1:]):
                        ver=a==q[0] and c>=Z['vitre_bas'] and d<=Z['vitre_haut']; e=.004 if ver else -.008
                        P=[(m*(x-va/2),s*(ysec(f,z)-h-e),z) for x,z in ((a,c),(b,c),(b,d),(a,d))]; L.quad(P,'verre' if ver else mat_z(g,min((c+d)/2,Z['bleu_haut']-.01)),(s>0)!=(m<0))
                        if not ver: L.quad([(x,y-s*.045,z) for x,y,z in P],'paroi',(s>0)==(m<0))
                y0=lambda z:s*(ysec(f,z)-h+.008); y1=lambda z:y0(z)-s*.045      # chants : sans eux, on voit au travers du vantail de biais
                for x,sn in ((0,-m),(va,m)):
                    for c,d in zip(zs,zs[1:]): X=m*(x-va/2); L.quad([(X,y0(c),c),(X,y1(c),c),(X,y1(d),d),(X,y0(d),d)],'noir',s*sn>0)
                for z,sn in ((zs[0],-1),(zs[-1],1)): L.quad([(-va/2,y0(z),z),(va/2,y0(z),z),(va/2,y1(z),z),(-va/2,y1(z),z)],'noir',-s*sn<0)
                add('Doors',f'porte{i}_{"g" if s>0 else "d"}_{"av" if m>0 else "ar"}',L.fin('vantail'),(p+m*va/2,s*h,0),(m,s))
    # intérieur
    L=Lot(); peau(L,g,.09,'paroi',1,pl); w=ysec(f,1.4)-.09; fin=g['nez']-.9 if g['nez'] else g['av']
    L.quad([(g['arr'],-w,pl),(fin,-w,pl),(fin,w,pl),(g['arr'],w,pl)],'sol'); zc=pl+G.v((G.MR6 if f=='MR6' else G.MRV)['interieur_h'])
    L.quad([(g['arr'],-.95,zc),(fin-.3,-.95,zc),(fin-.3,.95,zc),(g['arr'],.95,zc)],'plafond',1)
    for s in (1,-1): L.box(g['arr']+.1,fin-.5,s*.72,s*.82,zc-.03,zc-.005,'led_int'); L.box(g['arr']+.1,fin-.5,s*.98,s*(w-.02),zc-.17,zc-.02,'ecran')
    if g['nez']: L.box(g['nez']-1.75,g['nez']-1.05,-w*.55,w*.55,pl,pl+.78,'coque')
    if f=='MR6':
        for p in g['portes']:
            L.tube((p,0,pl),(p,0,pl+.95),.02,'barre'); [L.tube((p,0,pl+.95),(p,s*.13,zc-.1),.018,'barre') for s in (1,-1)]; L.box(p-.45,p+.45,-.22,.22,zc-.1,zc-.05,'led_int')
    add('Interior','amenagement',L.fin('amenagement')); L=Lot()
    for x,y,a,c,t in F.sieges(f,g['type']):
        ca,sa=math.cos(math.radians(a)),math.sin(math.radians(a)); T=lambda u,v,z:(x+u*ca-v*sa,y+u*sa+v*ca,z)
        def bx(u0,u1,v0,v1,z0,z1,k):
            n=len(L.V); L.V+=[T(u,v,z) for u in (u0,u1) for v in (v0,v1) for z in (z0,z1)]
            for q_ in ((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)): L.F.append([n+i for i in q_]); L.I.append(L.mi(k))
        bx(-.22,.25,-.23,.23,pl+.38,pl+.45,'s_'+c); bx(-.25,-.19,-.23,.23,pl+.40,pl+.95,'s_'+c); bx(-.27,-.25,-.24,.24,pl+.34,pl+.98,'coque')
    add('Interior','sieges',L.fin('sieges'))
    # toiture, dessous
    L=Lot(); a,b=g['cvc']; L.box(a,b,-.95,.95,Z['toit']-.05,Z['cvc'],'cvc'); [L.box(d['x'][0],d['x'][1],-d['y']/2,d['y']/2,Z['toit']-.05,Z['toit']+d['z'],'chassis') for d in g['toit_divers']]; add('Roof','toiture',L.fin('toiture'))
    L=Lot(); [L.box(a,b,-.95,.95,.38,Z['bas_caisse']-.02,'chassis') for a,b in g['caissons']]; add('Underframe','coffres',L.fin('coffres'))
    ro=cyl_roue(g['roue']/2)
    for i,b in enumerate(g['bogies'],1):
        e=g['empattement']/2; r=g['roue']/2; L=Lot(); y=.98 if f=='MR6' else .50
        for s in (1,-1):
            L.box(-e-.2,e+.2,s*(y-.07),s*(y+.07),r-.08,r+.14,'chassis')
            if f=='MR6': L.box(-.55,.55,s*.66,s*.78,.10,.20,'patin'); L.tube((0,s*.98,r+.1),(0,s*.98,Z['bas_caisse']),.24,'noir',16)
            else: L.box(-.40,.40,s*.86,s*1.04,.28,.62,'cvc'); L.box(-.16,.16,s*1.04,s*1.22,.30,.36,'patin')
        L.box(-.25,.25,-y,y,r-.05,r+.12,'chassis'); add('Bogies',f'bogie{i}',L.fin('bogie'),(b,0,0))
        for m in (1,-1):
            L=Lot(); L.tube((0,-.72,0),(0,.72,0),.08,'acier',12); add('Wheels',f'bogie{i}_axe{"A" if m>0 else "B"}',L.fin('axe'),(b+m*e,0,r))
            for s in (1,-1): add('Wheels',f'bogie{i}_roue{"A" if m>0 else "B"}_{"g" if s>0 else "d"}',ro,(b+m*e,s*.7825,r),'roue' if s>0 else 'roue_m')
    if panto:
        z=Z['toit']; ps=g['panto_sens']
        for nm,(kx,kz),(tx,tz) in (('pantographe_replie',(-8.33,z+.18),(-5.80,z+.22)),('pantographe_leve',(-7.85,5.04),(-5.55,6.16))):
            kx,tx=ps*kx,ps*tx; L=Lot(); [L.box(*sorted((-6.8*ps,-6.0*ps)),s*.42,s*.50,z-.04,z+.08,'chassis') for s in (1,-1)]; L.box(*sorted((-6.55*ps,-6.35*ps)),-.5,.5,z,z+.1,'chassis'); L.tube((-6.45*ps,0,z+.1),(kx,0,kz),.045,'chassis'); [L.tube((kx,s*.12,kz),(tx,s*.42,tz),.022,'chassis') for s in (1,-1)]; [L.box(tx+u-.02,tx+u+.02,-.78,.78,tz,tz+.03,'acier') for u in (-.15,.15)]; add('Equipment',nm,L.fin(nm))
    if g['nez']:
        a,b,c,led=nez(g); add('Front','nez',a); add('Front','masque',b); add('Windows','pare_brise',c); [add('Lights',k,m) for k,m in led.items()]
        L=Lot(); n=g['nez']; [L.box(n-1.0,n-.22,s*.62,s*1.16,.62,Z['bas_caisse']+.02,'chassis') for s in (1,-1)]; add('Front','anti_chevauchement',L.fin('anti'))
        L=Lot(); L.box(g['av'],g['attelage']-.3,-.09,.09,.68,.82,'chassis'); L.box(g['attelage']-.3,g['attelage'],-.24,.24,.58,.92,'acier'); add('Couplers','attelage',L.fin('attelage'))
    return o
def simple(g,niv):
    L=Lot(); 
    if niv==1: peau(L,g,trous=0); [L.quad([(a,s*(ysec(g['famille'],z)+.006),z) for a,z in ((x0,u),(x1,u),(x1,v),(x0,v))],'noir',s>0) for x0,x1,z0,z1 in rects(g,0)+[(*sorted((p+m*g['vitre_porte'][0],p+m*g['vitre_porte'][1])),g['z']['vitre_bas'],g['z']['vitre_haut']) for p in g['portes'] for m in (1,-1)] for zz in [[z0,*sorted(z for _,z in F.SECTION[g['famille']] if z0<z<z1),z1]] for u,v in zip(zz,zz[1:]) for s in (1,-1)]
    else:
        h=g['largeur']/2; Z=g['z']; zs=[Z['bas_caisse'],Z['gris'],Z['bleu'],Z['bleu_haut'],Z['toit']]; [L.quad([(g['arr'],s*h,a),(g['av'],s*h,a),(g['av'],s*h,b),(g['arr'],s*h,b)],mat_z(g,(a+b)/2),s>0) for a,b in zip(zs,zs[1:]) for s in (1,-1)]
        for s in (1,-1): L.quad([(g['arr'],s*(h+.01),Z['vitre_bas']),(g['av'],s*(h+.01),Z['vitre_bas']),(g['av'],s*(h+.01),Z['vitre_haut']),(g['arr'],s*(h+.01),Z['vitre_haut'])],'noir',s>0)
        for z,k,i in ((zs[0],'chassis',1),(zs[-1],'toit',0)): L.quad([(g['arr'],-h,z),(g['av'],-h,z),(g['av'],h,z),(g['arr'],h,z)],k,i)
    if g['nez']:
        n=g['nez']; h=g['largeur']/2; Z=g['z']; av=g['av']; xt=av+.3; pts=[(0.97,n-.1),(1.5,n-.35),(3.4,xt),(Z['toit'],av)]
        for (z0,x0),(z1,x1) in zip(pts,pts[1:]): L.quad([(x0,-h*.9,z0),(x0,h*.9,z0),(x1,h*.9,z1),(x1,-h*.9,z1)],'blanc' if z0<1.4 else 'noir' if z0<3 else 'toit'); [L.quad([(av,s*h,z0),(x0,s*h*.9,z0),(x1,s*h*.9,z1),(av,s*h,z1)],'bleu' if z0>1.4 else 'blanc',s>0) for s in (1,-1)]
    a,b=g['cvc']; L.box(a,b,-.95,.95,g['z']['toit'],g['z']['cvc'],'cvc')
    if niv==1: 
        for b in g['bogies']: L.box(b-1.5,b+1.5,-.9,.9,.2,.85,'chassis'); [L.tube((b+m*g['empattement']/2,-.8,g['roue']/2),(b+m*g['empattement']/2,.8,g['roue']/2),g['roue']/2,'chassis',10) for m in (1,-1)]
        for c,d in g['caissons']: L.box(c,d,-.95,.95,.38,.93,'chassis')
    else: L.box(g['bogies'][0]-1.5,g['bogies'][1]+1.5,-.9,.9,.15,.93,'chassis')
    return L.fin(f'lod{niv}')
def objet(n,m,c,loc,par,rot=0):
    ob=bpy.data.objects.new(n,m); COL[c].objects.link(ob); ob.location=loc; ob.parent=par
    if rot=='roue_m': ob.rotation_euler=(0,0,math.pi)
    return ob
cache={}; stats={}; q=G.rame(NOM); racines=[]
for i,c in enumerate(q):
    g=c['geo']; k=(g['type'],c['panto'])
    if k not in cache: cache[k]=(construire(g,c['panto']),simple(g,1),simple(g,2))
    parts,l1,l2=cache[k]; E=bpy.data.objects.new(c['role'],None); COL['References'].objects.link(E); E.location=(c['x'],0,0); E.rotation_euler=(0,0,0 if c['sens']>0 else math.pi); E.empty_display_size=.5; racines.append((E,c,k))
    for co_,n,m,p,r in parts:
        ob=objet(f"{c['role']}__{n}",m,co_,p,E,r)
        if co_=='Lights':                                    # avant blanc en tête, rouge en queue
            vis=(n=='led_avant')==(i==0); ob.hide_render=not vis; ob.hide_viewport=not vis
        if n=='pantographe_leve': ob.hide_render=ob.hide_viewport='calage_seul' not in arg
        if co_=='Doors':
            mm,s=r; COL['Animations'].objects.link(ob)
            for fr,dx,dy in ((1,0,0),(10,0,.07),(62,.83,.07)): ob.location=(p[0]+mm*dx,p[1]+s*dy,p[2]); ob.keyframe_insert('location',frame=fr)
            ob.location=p
    for lv,m in ((1,l1),(2,l2)): ob=objet(f"{c['role']}__lod{lv}",m,'LODs',(0,0,0),E); ob.hide_render=True; ob.hide_viewport=True
    b=Lot(); x1=g['nez'] or g['av']; b.box(g['arr'],x1,-g['largeur']/2,g['largeur']/2,.2,g['z']['cvc'],'verre'); ob=objet(f"{c['role']}__collision",b.fin('collision'),'Collision',(0,0,0),E); ob.display_type='WIRE'; ob.hide_render=True
    tri=lambda ms:sum(len(p.vertices)-2 for m in ms for p in m.polygons); stats[f"{g['famille']}_{'extremite' if g['type']=='E' else 'intermediaire'}{'_panto' if c['panto'] else ''}"]=dict(lod0=tri([m for co_,n,m,p,r in parts]),lod1=tri([l1]),lod2=tri([l2]))
if 'essai' in arg:                                      # mailles du mod d'essai : rien d'autre n'est écrit
    import export_volumes; export_volumes.exporter(sys.modules['__main__'],cache,arg[arg.index('essai')+1]); sys.exit(0)
g=q[0]['geo']; w=g['intercirc']/2; h=g['largeur']/2-.12
L=Lot(); n=9
for j in range(n):
    x0,x1=-w+2*w*j/n,-w+2*w*(j+1)/n; e=.0 if j%2 else .05
    for s in (1,-1): L.box(x0,x1,s*(h-e),s*(h-e-.06),1.0,g['z']['toit']-.1,'soufflet')
    L.box(x0,x1,-h+e,h-e,g['z']['toit']-.16-e,g['z']['toit']-.1-e,'soufflet'); 
L.box(-w,w,-.65,.65,g['plancher']-.05,g['plancher'],'acier'); [L.box(-w,w,s*.65,s*.70,g['plancher'],3.12,'paroi') for s in (1,-1)]; L.box(-w,w,-.7,.7,3.12,3.16,'paroi'); sm=L.fin('soufflet')
for a,b in zip(q,q[1:]):
    d=a['x']-b['x']; ar=a['x']+a['sens']*(a['geo']['arr'] if a['sens']>0 else a['geo']['av'] if a['type']=='I' else a['geo']['arr']); bv=b['x']+(b['geo']['av'] if b['sens']>0 else -b['geo']['arr'])
    o=bpy.data.objects.new(f"soufflet_{a['role']}",sm); COL['Intercirculation'].objects.link(o); o.location=((ar+bv)/2,0,0)
# image de référence calée : planche de la rame, côté droit
p=os.path.join(R,'plans','png',f'rame_{NOM}.png'); im=bpy.data.images.load(p); W=G.longueur(NOM)+3; Hh=25.10; e=bpy.data.objects.new('REF_plan_flanc',None); e.empty_display_type='IMAGE'; e.data=im; e.empty_display_size=W; e.rotation_euler=(math.pi/2,0,0); e.location=(0,4,7.60-Hh/2); COL['References'].objects.link(e); e.hide_render=True
S.frame_start=1; S.frame_end=62; S.frame_set(1); bpy.context.view_layer.update()
from mathutils import Vector
def bornes(cs,filt=lambda n:True):
    P=[o.matrix_world@Vector(v) for c in cs for o in COL[c].objects if o.type=='MESH' and filt(o.name) for v in o.bound_box]; return [[round(min(p[i] for p in P),3),round(max(p[i] for p in P),3)] for i in range(3)]
ctl=dict(rame=NOM,longueur_nez=bornes(['Body','Front'],lambda n:'nez' in n or 'caisse' in n)[0],largeur_caisse=bornes(['Body'])[1],hauteur_sans_panto=bornes(['Body','Roof','Front'])[2],roue_bas=bornes(['Wheels'])[2],triangles=stats,objets=len(bpy.data.objects),collections={k:len(c.objects) for k,c in COL.items()})
json.dump(ctl,open(os.path.join(R,'controle',f'mesures_blender_{NOM}.json'),'w',encoding='utf8'),indent=1,ensure_ascii=False); print('CTL',json.dumps(ctl,ensure_ascii=False))
t=bpy.data.texts.new('LISEZMOI'); t.write('Maquette de volumes 1:1 generee par blender_maquettes.py. Voir docs/modele/guide_blender.md. Interieur, toiture et galbe : estimes ou hypothetiques.')
if 'fbx' in arg:
    for key,(E,c,k) in {k:(E,c,k) for E,c,k in reversed(racines)}.items():
        if c['sens']<0: continue
        for lv in (0,1,2):
            bpy.ops.object.select_all(action='DESELECT'); sel=[o for o in E.children if ('__lod' not in o.name and '__collision' not in o.name if lv==0 else o.name.endswith(f'__lod{lv}'))]; sv=E.location.copy(); E.location=(0,0,0); hv=[o.hide_viewport for o in sel]
            for o in sel: o.hide_viewport=False; o.select_set(True)
            d=os.path.join(OUT,'fbx',NOM.lower()); os.makedirs(d,exist_ok=True); nm=f"{NOM.lower()}_{'extremite' if k[0]=='E' else 'motrice' if k[1] else 'remorque'}_lod{lv}.fbx"
            bpy.ops.export_scene.fbx(filepath=os.path.join(d,nm),use_selection=True,object_types={'MESH'},apply_unit_scale=True,axis_forward='Y',axis_up='Z',bake_anim=False)
            for o,v_ in zip(sel,hv): o.hide_viewport=v_
            E.location=sv
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,NOM+'_blockout.blend'),compress=True,relative_remap=True)
if 'rendu' in arg:
    wd=bpy.data.worlds.new('w'); S.world=wd; wd.use_nodes=True; wd.node_tree.nodes['Background'].inputs[0].default_value=(.75,.82,.9,1); wd.node_tree.nodes['Background'].inputs[1].default_value=.8
    sun=bpy.data.objects.new('soleil',bpy.data.lights.new('s','SUN')); sun.data.energy=3; sun.data.angle=.1; sun.rotation_euler=(math.radians(48),0,math.radians(35)); S.collection.objects.link(sun)
    gl=Lot(); gl.quad([(-90,-40,-.18),(90,-40,-.18),(90,40,-.18),(-90,40,-.18)],'sol'); [gl.box(-90,90,s*.7175,s*.7875,-.17,0,'acier') for s in (1,-1)]; S.collection.objects.link(bpy.data.objects.new('sol',gl.fin('sol')))
    S.render.engine='CYCLES'; S.cycles.samples=48; S.cycles.use_denoising=True; S.view_settings.view_transform='Standard'
    try:
        pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='OPTIX'; pr.get_devices(); [setattr(d,'use',True) for d in pr.devices]; S.cycles.device='GPU'
    except Exception as x: print('CPU',x)
    cam=bpy.data.objects.new('cam',bpy.data.cameras.new('c')); S.collection.objects.link(cam); S.camera=cam; cam.data.clip_end=500; Lg=G.longueur(NOM); n=Lg/2
    def vue(nm,loc,cible,ortho=None,lens=35,res=(1800,900)):
        cam.location=loc; cam.rotation_euler=(Vector(cible)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); cam.data.type='ORTHO' if ortho else 'PERSP'; cam.data.lens=lens
        if ortho: cam.data.ortho_scale=ortho
        S.render.resolution_x,S.render.resolution_y=res; S.render.filepath=os.path.join(OUT,'rendus',f'{NOM}_{nm}.png'); bpy.ops.render.render(write_still=True)
    vue('trois_quarts_avant',(n+7,-7,2.6),(n-5,0,2.0),lens=32); vue('face_avant',(n+20,0,2.05),(n,0,2.05),ortho=4.6,res=(1100,1100)); vue('face_arriere',(-n-20,0,2.05),(-n,0,2.05),ortho=4.6,res=(1100,1100))
    vue('profil',(0,-40,2.2),(0,0,2.2),ortho=Lg+2,res=(3000,int(3000*5/(Lg+2)))); vue('dessus',(0,0,40),(0,0.0001,0),ortho=Lg+2,res=(3000,int(3000*4/(Lg+2)))); vue('interieur',(n-2.6,.25,2.75),(n-12,-.15,2.0),lens=18,res=(1500,1000))
    S.frame_set(62); vue('portes_ouvertes',(n-2,-9,2.4),(n-9,0,2.0),lens=30)
if 'calage' in arg:                                     # même caméra que la photo P008
    from mathutils import Matrix
    k=json.load(open(os.path.join(H,'entrees','camera_P008.json'),encoding='utf8')); a=Vector(k['rotvec']); Rm=Matrix.Rotation(a.length,3,a.normalized()); C=-(Rm.transposed()@Vector(k['t']))
    c0=q[0]; C=Vector((C.x+c0['x']+6,C.y-g['largeur']/2,C.z+g['plancher'])); Rb=Rm.transposed()@Matrix(((1,0,0),(0,-1,0),(0,0,-1)))
    for o in COL['Equipment'].objects: o.hide_render=o.name.endswith('replie')
    cam.data.type='PERSP'; cam.data.sensor_width=36; cam.data.lens=k['f_px']/4000*36; cam.matrix_world=Matrix.Translation(C)@Rb.to_4x4(); S.frame_set(1); S.render.film_transparent=True; S.collection.objects['sol'].hide_render=True
    S.render.resolution_x,S.render.resolution_y=2000,1500; S.render.filepath=os.path.join(OUT,'rendus','MR6V_camera_P008.png'); bpy.ops.render.render(write_still=True)
