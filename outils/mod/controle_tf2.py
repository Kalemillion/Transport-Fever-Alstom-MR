"""Contrôle propre à la version TF2, en plus de Trains/outils/controle/tf2.py : python controle_tf2.py   (hors du jeu)"""
import re,sys
from pathlib import Path
import numpy as np
from lupa import LuaRuntime
D=Path(__file__).resolve().parents[2]/'jeu'; G=Path('C:/Games/Transport Fever 2/res'); n=0; bad=[]
def ok(c,*t):
    global n; n+=1
    if not c: bad.append(' '.join(map(str,t)))
def clair(v):
    if not hasattr(v,'items'): return v
    d={k:clair(x) for k,x in v.items()}
    return [d[i] for i in range(1,len(d)+1)] if d and all(isinstance(k,int) for k in d) else d
def lit(p): L=LuaRuntime(encoding='utf-8'); L.execute('function _(s) return s end'); L.execute(Path(p).read_text(encoding='utf8')); return clair(L.globals().data())
def attr(p,k,m): a=m['vertexAttr'][k]; return np.frombuffer(p.with_name(p.name+'.blob').read_bytes(),'<f4',a['count']//4,a['offset']).reshape(-1,a['numComp'])
def pose(a,b,R):      # voiture posée par ses deux pivots sur une courbe de rayon R : repère (centre, angle) en fonction de l'abscisse
    q=lambda s: np.array([R*np.sin(s/R),R*(1-np.cos(s/R))]); A,B=q(a),q(b); u=(A-B)/np.linalg.norm(A-B); return (A+B)/2,u,(a+b)/2
def va(P,p,s0=0):
    c,u,m=p; x=P[:,0]-m; return np.c_[c[0]+x*u[0]-P[:,1]*u[1],c[1]+x*u[1]+P[:,1]*u[0]]
def voie(courbure):      # voie tracée au pas de 5 cm d'après sa courbure
    s=np.arange(-60,240,.05); a=np.cumsum([courbure(v)*.05 for v in s]); X=np.c_[np.cumsum(np.cos(a)*.05),np.cumsum(np.sin(a)*.05)]
    return lambda u:(np.array([np.interp(u,s,X[:,0]),np.interp(u,s,X[:,1])]),(lambda h:np.array([np.cos(h),np.sin(h)]))(np.interp(u,s,a)))
VOIES={'rayon 60 m':voie(lambda s:1/60),'rayon 100 m':voie(lambda s:1/100),'entrée de courbe 100 m':voie(lambda s:min(max((s-50)/20,0),1)/100),'S de 100 m':voie(lambda s:np.clip((s-60)/10,-1,1)/100)}
def repere(v,s0,ap):      # groupe posé par deux appuis (position sur la voie, écart le long de la tangente)
    (p1,o1),(p2,o2)=sorted(ap,key=lambda q:-(q[0]+q[1])); f=lambda p,o:(lambda q:q[0]+o*q[1])(v(s0+p)); A,B=f(p1,o1),f(p2,o2); u=(A-B)/np.linalg.norm(A-B); m=((p1+o1)+(p2+o2))/2; C=(A+B)/2
    return lambda x,y:C+(x-m)*u+y*np.array([-u[1],u[0]])
for f in ('mr','mrv'):
    m=f'kalemillion_alstom_{f}'; O=D/'tf2/kalemillion_alstom_mr_1'; R=O/'res'; P=f'vehicle/train/{m}'; T=lit(O/'strings.lua'); I=lit(O/'mod.lua')['info']
    ok(len(T)==13,'langues'); ok(all(I['description'] in t for t in T.values()),'description du mod')
    for p in sorted((R/f'models/model/{P}').glob('*.mdl')):
        o=lit(p); M=o['metadata']; ok(all(M['description']['description'] in t for t in T.values()),p.stem,'texte')
        for d in ('models_20','models_small'):
            for s in ('','_cblend'): ok((R/f'textures/ui/{d}/{P}/{p.stem}{s}@2x.tga').exists(),p.stem,'icône')
        ok((R/f"config/sound_set/{M['railVehicle']['soundSet']['name']}.lua").exists(),p.stem,'sons')
        for i,l in enumerate(o['lods']):
            N=[]
            def w(q): N.append(q); [w(c) for c in q.get('children') or []]
            w(l['node']); c=M['railVehicle']['configs'][i]; ok(len(N)<256,'nœuds')
            ok(not any('skin' in q for q in N),p.stem,'maille à os restante'); nm=[q['name'] for q in N]; G_={}
            for q in c['fakeBogies']: ok(q['group']<len(N),'groupe'); G_.setdefault(q['group'],[]).append((q['position'],q['offset']))
            ok(all(len(v)==2 for v in G_.values()) and [o_ for _,o_ in G_[0]]==[0,0],p.stem,'deux appuis par groupe',G_); moi=sorted((x for x,_ in G_[0]),reverse=True); L_=o['boundingInfo']['bbMax'][0]
            for bout,cote in (('ar',-1),('av',1)):
                K=sorted((n_ for n_ in nm if n_.startswith(f'joint_{bout}_')),key=lambda z:int(z[9:]))
                if not K: continue
                gr=[None]+[nm.index(z) for z in K]; ok(all(g is None or g in G_ for g in gr),p.stem,'tranche non posée')
                Y=lambda z,g:[(attr(R/f"models/mesh/{e['mesh']}",'position',lit(R/f"models/mesh/{e['mesh']}")),e['name']) for e in (N[g]['children'] if g is not None else [e for e in N[0]['children'] if e['name'].startswith(('soufflet_','passage_')) and e['name'].endswith(f'_{bout}_0')])]
                T_=[np.concatenate([v for v,_ in Y(0,g)]) for g in gr]; E_=[v[abs(v[:,1])<.45] if (abs(v[:,1])<.45).any() else v for v in T_]; bas=[(v[:,0]*cote).min() for v in E_]; haut=[(v[:,0]*cote).max() for v in E_]; ok(all(bas[j+1]<haut[j]-.01 for j in range(len(gr)-1)),p.stem,i,bout,'tranches qui se recouvrent',np.round(bas,3),np.round(haut,3)); y_=max(abs(v[:,1]).max() for v in T_); L_=haut[-1]
                for nom,voie in VOIES.items():
                    pire=0; saut=0
                    for s0 in np.arange(0,120,3.):
                        A=[repere(voie,s0,moi and [(x,0) for x in moi])]+[repere(voie,s0,G_[g]) for g in gr[1:]]
                        for j in range(len(gr)-1):      # au milieu du recouvrement, le même point vu des deux tranches ne doit pas s'écarter plus que le recouvrement
                            xm=cote*(bas[j+1]+haut[j])/2
                            for y in (-y_,y_): e=A[j](xm,y)-A[j+1](xm,y); pire=max(pire,np.linalg.norm(e)/((haut[j]-bas[j+1])/2)); saut=max(saut,np.linalg.norm(e))
                        q=[tuple(x) for x in G_[gr[-1]]]; autre=[(cote*2*L_-p_,-o_) for p_,o_ in q]      # la même tranche, vue de la voiture d'en face (retournée)
                        B_=repere(voie,s0,autre)
                        for y in (-y_,y_): saut=max(saut,np.linalg.norm(A[-1](cote*L_,y)-B_(cote*L_,y)))
                    ok(pire<1.6 and saut<max(.05,.0017*l['visibleFrom']),p.stem,'niveau',i,bout,nom,'jour',round(float(pire),2),round(float(1000*saut)),'mm')
                    if i==0: print(f'{p.stem} {bout} {nom} : décalage entre tranches {1000*saut:.0f} mm au plus, soit {100*pire:.0f} % du recouvrement')
    for p in (R/'config/multiple_unit').glob(m+'_*.lua'):
        u=lit(p); ok(all((R/f"models/model/{v['name']}").exists() for v in u['vehicles']) and (not u.get('groupFileName') or (R/f"models/model/{u['groupFileName']}").exists()),p.name)
    for p in (R/'config/sound_set').glob(m+'_*.lua'):      # exécuté avec les scripts du jeu
        L=LuaRuntime(encoding='utf-8',unpack_returned_tuples=True); L.execute(f'package.path="{(G/"scripts").as_posix()}/?.lua"; math.pow=math.pow or function(a,b) return a^b end; unpack=unpack or table.unpack; function math.mapClamp(x,a,b,c,d) local t=math.max(0,math.min(1,(x-a)/(b-a))) return c+(d-c)*t end'); L.execute('HEURE=100.0; os={clock=function() return HEURE end}'); L.execute(p.read_text(encoding='utf8')); d=L.globals().data(); ap=lambda v,g:d.updateFn(L.table(speed=v,speed01=0,power01=0,brakeDecel=0,sideForce=0,maxSideForce=1,weight=33,numAxles=4,gameSpeedUp=g,topSpeed=30.5)).events.closeDoors.gain
        def passe(n_,v=0,g=1):
            for _ in range(n_): L.execute('HEURE=HEURE+0.05'); z_=ap(v,g)
            return z_
        ok(passe(1)==0,p.name,'première image'); ok(passe(30)==1,p.name,'portes à l’arrêt'); ok(passe(2,10)==0,p.name,'portes en marche'); ok(passe(2,0,2)==0,p.name,'portes en accéléré'); L.execute('HEURE=HEURE+5'); ok(passe(3)==0,p.name,'retour de menu'); ok(passe(30)==1,p.name,'après le retour')
        for t in d.tracks.values(): ok((R/'audio/effects'/t.name).exists(),p.name,t.name)
        for k,v in d.events.items():
            for x in v.names.values(): ok((R/'audio/effects'/x).exists(),p.name,x)
        for kmh in range(0,111):
            for pw,fr in ((1,0),(0,1),(0,0)):
                for g in (1,2,4):
                    r=d.updateFn(L.table(speed=kmh/3.6,speed01=kmh/110,power01=pw,brakeDecel=fr,sideForce=0,maxSideForce=1,weight=33,numAxles=4,gameSpeedUp=g,topSpeed=30.5)); G_=[(t.gain,t.pitch) for t in r.tracks.values()]
                    ok(all(0<=a<=1.01 and .2<b<4.01 for a,b in G_),p.name,kmh,G_); ok(kmh<5 or max(a for a,_ in G_)>.1,p.name,kmh,'silence')
        ok({'openDoors','closeDoors','clacks'}<=set(d.events.keys()),p.name,'événements')
print(n-len(bad),'contrôles réussis,',len(bad),'en échec'); [print('  ÉCHEC',b) for b in bad[:30]]; sys.exit(bool(bad))
