"""Étanchéité des caisses du mod fini : <Trains>/.venv-mailles python etancheite.py MOD scene.json (surfaces_confondues.py lire). Portes fermées, niveaux 0 et 1.
Comme dans le jeu, une face vue de dos est transparente. 1. dedans : depuis la salle, rayons qui sortent sans rencontrer paroi ni vitre. 2. dehors : rayons qui entrent et montrent la salle sans passer par une vitre.
Les bouts ouverts des soufflets (joints à la voiture voisine) ne comptent pas."""
import sys,os,json,pathlib,numpy as np
sys.path.insert(0,os.path.join(os.environ.get('TRAINS',os.path.expanduser('~/Code/Transport_Fever/Trains')),'Metros/MP14/outils/jeu')); import conflits as C,monde
DEDANS=('salle','tissu','passage','pictos','lumiere')
def suit(W,R,o,d,passe=lambda m:False,portee=60.):
    """premier triangle vu de face, ou vitre de dos (-2) ; -1 : rien"""
    o=o.copy(); r=np.full(len(o),-1); reste=np.arange(len(o)); fait=np.zeros(len(o))
    for _ in range(60):
        i,t=R.tir(o[reste],d[reste],portee); ok=i>=0; reste=reste[ok]; i=i[ok]; t=t[ok]
        if not len(reste): break
        face=(W.N[i]*d[reste]).sum(1)<0; vitre=~face&passe[W.C[i]]; vu=face|vitre; r[reste[vu]]=np.where(vitre,-2,i)[vu]; fait[reste]+=t; k=~vu; o[reste[k]]+=d[reste[k]]*(t[k]+1e-4)[:,None]; reste=reste[k]
    return r
if __name__=='__main__':
    MOD,SCN=sys.argv[1:3]; SC=json.load(open(SCN)); g=np.random.default_rng(1); total=0
    for v in SC['voitures']:
        m=C.Mod(MOD); m.D=pathlib.Path(MOD)/'content/vehicle/train'/v.split('/')[0]
        for l in (0,1):
            W=monde.monte(m,SC,v,l,0,('feux_rouges',)); R=monde.Rayons(W.T); mat=[os.path.basename(x)[:-4] for x in W.mats]; verre=np.array([x=='verre' for x in mat]); rien=np.zeros(len(mat),bool); ded=np.array([x.startswith(DEDANS) for x in mat])
            sf=np.concatenate([W.T[W.C==k].reshape(-1,3) for k,x in enumerate(mat) if x in('caisse','soufflet')]); x0,x1=sf[:,0].min(),sf[:,0].max(); nez='extremite' in v; n=400000
            # 1. de la salle vers le dehors
            o=np.c_[g.uniform(x0+.6,x1-.6-(1. if nez else 0),n),g.uniform(-.7,.7,n),g.uniform(1.5,2.9,n)]; d=g.normal(size=(n,3)); d/=np.linalg.norm(d,axis=1)[:,None]; r=suit(W,R,o,d,verre); f=r==-1
            with np.errstate(all='ignore'): t=np.where(d[:,0]>0,(x1-o[:,0])/d[:,0],(x0-o[:,0])/d[:,0]); p=o+d*t[:,None]
            bout=(abs(p[:,1])<1.45)&(p[:,2]>.8)&(p[:,2]<4)&((d[:,0]<0)|(not nez)); f1=np.flatnonzero(f&~bout)
            # 2. du dehors vers la salle, vitres opaques
            a=g.uniform(0,2*np.pi,n); c=np.c_[g.uniform(x0+.3,x1+(1 if nez else -.3),n),g.uniform(-1.3,1.3,n),g.uniform(1.,3.8,n)]; h=np.c_[np.cos(a),np.sin(a),g.uniform(-.15,.8,n)]; h/=np.linalg.norm(h,axis=1)[:,None]; r2=suit(W,R,c+h*25,-h,rien)
            for xb,ok in ((x0,True),(x1,not nez)):      # rayon entré par un bout ouvert : la voiture voisine est là
                if ok:
                    with np.errstate(all='ignore'): u=(xb-c[:,0])/h[:,0]
                    e=c+h*u[:,None]; r2[(u>0)&(abs(e[:,1])<1.45)&(e[:,2]>.8)&(e[:,2]<4.05)]=-1
            k=r2>=0; f2=np.flatnonzero(k)[ded[W.C[r2[k]]]]; q=W.T[r2[f2]].mean(1) if len(f2) else np.zeros((0,3)); w=(q[:,0]>x0+.45)&((q[:,0]<x1-.45)|nez) if len(f2) else np.zeros(0,bool)
            total+=len(f1)+int(w.sum()); print(f'{v} niveau {l} : fuites dedans {len(f1)} sur {n} ({1e6*len(f1)/n:.0f} par million) ; salle vue du dehors sans vitre {int(w.sum())} sur {int(k.sum())} (bouts de soufflet {int((~w).sum())})')
            def lieux(P,titre):
                if len(P): u,z=np.unique(np.round(P/.25)*.25,axis=0,return_counts=True); [print('    ',titre,u[i].tolist(),int(z[i])) for i in np.argsort(-z)[:7]]
            if len(f1):      # endroit de sortie : dernier passage dans l'enveloppe de la caisse
                E=[]; 
                for i in f1[:4000]: s=np.linspace(0,12,600)[:,None]; P=o[i]+d[i]*s; e=(abs(P[:,1])<1.40)&(P[:,2]>1.0)&(P[:,2]<3.8)&(P[:,0]>x0)&(P[:,0]<x1); E.append(P[np.flatnonzero(e)[-1]])
                lieux(np.array(E),'sortie vers')
            lieux(q[w],'vu en'); 
            if w.any(): z,c_=np.unique([W.noms[W.C[i]] for i in r2[f2[w]]],return_counts=True); print('     pièces :',dict(zip(z.tolist(),c_.tolist())))
    print('TOTAL',total)
