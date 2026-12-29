"""Voir l'usure sans le jeu : python usure_vue.py DOSSIER SORTIE.jpg [mr|mrv] (Python avec embreex). DOSSIER : mailles_*.npz. Mêmes textures et même formule que le jeu, éclairage simplifié."""
import sys,io,os,zipfile,numpy as np
from PIL import Image,ImageDraw
import geometrie as G, usure_rames as US, palette_rames as Q
from embreex import rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh
S,O=sys.argv[1:3]; fam=sys.argv[3] if len(sys.argv)>3 else 'mr'; q=US.poser(dict(np.load(f'{S}/mailles_{fam}.npz'))); g=G.voiture('MR6' if fam=='mr' else 'MRV','E')
P=[]; M=[]
def aj(n,m,d=(0,0,0)): V=q[n+'#V'].copy(); V[:,:3]+=d; P.append(V[q[n+'#I']]); M.append(np.full(len(q[n+'#I']),m))
def scene(l):
    P.clear(); M.clear(); E='extremite|'
    if l>2: aj(f'{E}voiture{l}_l{l}',1); aj(f'{E}nezloin_l{l}',1) if f'{E}nezloin_l{l}#V' in q else 0
    else:
        aj(E+f'caisse_l{l}',0); [aj(E+f'{n}_l{l}',1) for n in ('dehors','nez','pantographe') if E+f'{n}_l{l}#V' in q]; [aj(E+f'{n}_l{l}',2) for n in ('vitres_g','vitres_d','pare_brise') if E+f'{n}_l{l}#V' in q]
        for i,b in enumerate(g['bogies'],1): aj(('bogie_tete' if i==2 else 'bogie_ar' if f'bogie_ar_l{l}#V' in q else 'bogie')+f'_l{l}',1,(b,0,0)); [aj(f'essieu_l{l}',1,(b+m*g['empattement']/2,0,g['roue']/2)) for m in (1,-1)]
        for p in g['portes']:
            for s,k in ((1,'g'),(-1,'d')):
                for m,x in ((1,'av'),(-1,'ar')): [aj(f'vantail_{k}_{x}{e}_l{l}',t,(p+m*g['vantaux']/4,s*g['largeur']/2,0)) for e,t in (('',0),('_vitre',2))]
    T=np.concatenate(P); sc=rs.EmbreeScene(); TriangleMesh(sc,T[:,:,:3].astype('f4')); return sc,T,np.concatenate(M)
lin=lambda a:np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4); srgb=lambda a:np.where(a<=.0031308,a*12.92,1.055*np.clip(a,1e-9,1)**(1/2.4)-.055)
f=lambda i:np.asarray(i.convert('RGB')).astype('f4')/255
ca,_=US.aplats(fam); TX=[(f(ca),US.feuille()/255.),(f(Q.image(fam)),US.colonnes(fam)/255.)]
Z=zipfile.ZipFile('C:/Games/Transport Fever 3/base/content/vehicle/shared.zip'); SH=[f(Image.open(io.BytesIO(Z.read(f'shared/mat/tex/{k}_albedo.dds'))).resize((1024,1024))) for k in ('rust','dirt')]
def lit(a,u,v): h,w=a.shape[:2]; return a[(v%1*h).astype(int)%h,(u%1*w).astype(int)%w]
def vue(l,oeil,cible,L,H,fov,ages):
    sc,T,m=scene(l); oeil,cible=map(np.array,(oeil,cible)); a=cible-oeil; a=a/np.linalg.norm(a); r=np.cross(a,[0,0,1]); r/=np.linalg.norm(r); h=np.cross(r,a); t=np.tan(np.radians(fov/2)); x,y=np.meshgrid(((np.arange(2*L)+.5)/L-1)*t,(H/L-(np.arange(2*H)+.5)/L)*t)
    D=(a+x[...,None]*r+y[...,None]*h).reshape(-1,3); D/=np.linalg.norm(D,axis=1)[:,None]; R=sc.run(np.tile(oeil,(len(D),1)).astype('f4'),D.astype('f4'),output=1); ok=R['primID']>=0; p=R['primID'][ok]; b=np.c_[1-R['u'][ok]-R['v'][ok],R['u'][ok],R['v'][ok]]; A=(T[p]*b[:,:,None]).sum(1); n=A[:,3:6]/np.maximum(np.linalg.norm(A[:,3:6],axis=1),1e-6)[:,None]; o=[]
    for age in ages:
        c=np.zeros((len(p),3))
        for k in (0,1):
            w=m[p]==k; u,v=A[w,6],A[w,7]; al,cd=lit(TX[k][0],u,v),lit(TX[k][1],u,v)
            for i,(nom,ch) in enumerate((('rust',2),('dirt',1))):
                E=US.MATIERE; s=E[nom+'Scale']; col=np.array(E[nom+'Color']); e=lit(SH[i],u*s,v*s); z=np.clip((cd[:,ch]-(1-age))/(age*.92+.01),0,1)[:,None] if age>0 else 0; al=al*(1-z)+(col+(2*e-1)*E[nom+'Opacity'])*z
            c[w]=al.clip(0,1)
        c[m[p]==2]=[.1,.13,.15]; e=.45+.25*n[:,2:]+.45*np.maximum(n@np.array([.35,.6*np.sign(oeil[1]),.7]),0)[:,None]; im=np.full((4*L*H,3),.62); im[ok]=srgb(np.clip(lin(c)*e*1.15,0,1)); im=Image.fromarray((im.reshape(2*H,2*L,3)*255).astype('u1')).resize((L,H),Image.BOX); ImageDraw.Draw(im).text((8,6),f'age {age:.0%}  niveau {l}',fill=(0,0,0)); o.append(im)
    return o
if __name__=='__main__':
    ims=vue(0,(15,9,3.2),(1.5,0,2),1000,430,58,(0,.25,.5,1))+vue(0,(-1,8,6.5),(-1,0,3),1000,430,85,(.5,))+vue(3,(30,22,8),(0,0,2),1000,430,26,(.5,)); w=1000; im=Image.new('RGB',(2*w,3*430))
    for i,x in enumerate(ims): im.paste(x,(i%2*w,i//2*430))
    im.save(O,quality=92)
