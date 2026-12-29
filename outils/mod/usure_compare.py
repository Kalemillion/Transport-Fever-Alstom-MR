"""Courbe de salissure des flancs, nos rames contre les métros du jeu  : python usure_compare.py (Python avec embreex)
Même calcul pour tous, depuis les fichiers finis : ce qu'on voit des deux côtés du premier niveau, au-dessus de 0,85 m, par lancer de rayons (un tous les 2 cm), sans les vitres, formule de shaders/util/dirt_rust.fs."""
import os,io,re,sys,zipfile,numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
import geometrie as G
from embreex import rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh
J='C:/Games/Transport Fever 3/base/content/vehicle/'; M_=os.path.join(G.RACINE,'jeu/tf3'); AGES=(.1,.25,.5,.75,1)
def lua(s):
    """table littérale d'un fichier .mdl ou .msh"""
    K=re.findall(r'"(?:[^"\\]|\\.)*"|[{}=,()]|[^\s{}=,()"]+',re.sub(r'--[^\n]*','',s[s.index('return')+6:])); i=0
    def v():
        nonlocal i
        k=K[i]; i+=1
        if k=='_' : i+=1; x=v(); i+=1; return x
        if k!='{': return k[1:-1] if k[0]=='"' else {'true':True,'false':False,'nil':None}[k] if k in('true','false','nil') else float(k) if re.search('[.e]',k) else int(k)
        L=[];D={}
        while K[i]!='}':
            if K[i]==',': i+=1; continue
            if K[i+1]=='=' : n=K[i].strip('[]"'); i+=2; D[n]=v()
            else: L.append(v())
        i+=1; return D or L
    return v()
def lecteur(src,base):
    if src.endswith('.zip'): Z=zipfile.ZipFile(src); N=set(Z.namelist()); return lambda p:(Z.read(base+p) if base+p in N else None)
    return lambda p:open(f'{src}/{p}','rb').read() if os.path.exists(f'{src}/{p}') else None
def mesure(src,base,mdl):
    lit=lecteur(src,base); d=lua(lit(mdl).decode()); T=[]; tx={}; F=[]
    def va(n,X):
        X=np.array(n.get('transf',np.eye(4).ravel()),float).reshape(4,4)@X
        if n.get('mesh') and not n['mesh'].startswith(('/',':')):
            b=lit(n['mesh']); m=lua(b.decode()); B=lit(n['mesh']+'.blob'); A={k:np.frombuffer(B,'<f4',v['count']//4,v['offset']).reshape(-1,v['numComp']) for k,v in m['vertexAttr'].items()}
            for s,mt in zip(m['subMeshes'],n['materials']):
                g=lambda k:A[k][np.frombuffer(B,'<u4',s['indices'][k]['count']//4,s['indices'][k]['offset'])].reshape(-1,3,A[k].shape[1]).astype(float); P=g('position')@X[:3,:3]+X[3,:3]; q=None if mt.startswith(('/',':')) else lit(mt); c=q and re.search(r'cblendDirtRustTex = \{\s*fileName = "([^"]+)"',q.decode()); c=c and c[1]
                if c and re.search('glass|_int',mt): c=None
                if c and c not in tx: q=lit(os.path.normpath(os.path.join('mat',c)).replace('\\','/')); tx[c]=np.asarray(Image.open(io.BytesIO(q)).convert('RGB'))
                F.append((P,g('uv0')[:,:,:2] if 'uv0' in A else np.zeros((len(P),3,2)),c))
        for x in n.get('children') or []: va(x,X)
    va(d['lods'][0]['node'],np.eye(4)); P=np.concatenate([f[0] for f in F]); U=np.concatenate([f[1] for f in F]); K=np.repeat(np.arange(len(F)),[len(f[0]) for f in F]); sc=rs.EmbreeScene(); TriangleMesh(sc,P.astype('f4')); lo,hi=P.reshape(-1,3).min(0),P.reshape(-1,3).max(0); x,z=np.meshgrid(np.arange(lo[0],hi[0],.02),np.arange(.85,min(hi[2],3.7),.02)); V=[];Zs=[]; tout=0
    for s in (1,-1):
        O=np.c_[x.ravel(),np.full(x.size,s*20.),z.ravel()].astype('f4'); R=sc.run(O,np.tile(np.array([0,-s,0],'f4'),(len(O),1)),output=1); ok=R['primID']>=0; p,u,v,zz=R['primID'][ok],R['u'][ok],R['v'][ok],O[ok,2]; tout+=len(p); b=np.c_[1-u-v,u,v]; uv=(U[p]*b[:,:,None]).sum(1); y=(P[p][:,:,1]*b).sum(1)
        for k,f in enumerate(F):
            m=(K[p]==k)&(abs(y)>.8)
            if f[2] and m.any(): I=tx[f[2]]; V.append(I[(uv[m,1]%1*I.shape[0]).astype(int)%I.shape[0],(uv[m,0]%1*I.shape[1]).astype(int)%I.shape[1]]); Zs.append(zz[m])
    V=np.concatenate(V)/255.; return V,np.ones(len(V)),np.concatenate(Zs),len(V)/tout
def film(v,a): return np.clip((v-(1-a))/(a*.92+.01),0,1)
def main():
    L=[(n,f'{J}{t}/{n}.zip',n+'/',None) for t,n in (('train','m_300'),('tram','bombardier_k4000'),('tram','changchun3000'),('tram','vityaz_m'))]+[(n,f'{M_}/kalemillion_alstom_mr/content/vehicle/train/{f}','',n+'.mdl') for f,n in (('mr','mr_remorque'),('mrv','mrv_remorque'))]; R={}
    print('part salie (film > 20 %) puis film moyen, à',*[f'{a:.0%}' for a in AGES])
    for n,s,b,m in L:
        if not m: m=min((x[len(b):] for x in zipfile.ZipFile(s).namelist() if x.endswith('.mdl')),key=len)
        C,w,z,pt=mesure(s,b,m); w=w/w.sum(); q=C[:,1]; R[n]=(C,w,z); o=np.argsort(q); c=np.cumsum(w[o]); bas=z<1.4
        print(f'{n:17s}',*[f'{100*w[film(q,a)>.2].sum():4.0f}' for a in AGES],' |',*[f'{100*(w*film(q,a)).sum():4.0f}' for a in AGES],' | centiles 5 25 50 75 95 :',*[int(255*q[o][np.searchsorted(c,x)]) for x in (.05,.25,.5,.75,.95)],'| médiane bas, haut :',*[int(255*np.median(q[k])) if k.any() else '-' for k in (bas,~bas)],f'| rouille>60 : {100*w[C[:,2]>60/255].sum():.1f} %  mesuré sur {100*pt:.0f} % du profil')
    return R
if __name__=='__main__': main()
