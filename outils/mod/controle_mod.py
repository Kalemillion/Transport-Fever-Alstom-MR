"""Contrôle du mod d'essai fini, relu depuis ses propres fichiers : python controle_mod.py MOD [SCENE.npz]
Assemble les rames comme le jeu (extent, forward), vérifie cotes, animations, feux, sièges, capacités, et écrit la scène pour rendu_mod.py."""
import sys, os, re, json, glob, struct, numpy as np, lupa
MOD=sys.argv[1]; C=MOD+'/content/vehicle/train/'; ko=[]; ok=[]
def t(n,c,d=''): (ok if c else ko).append(f'{n} {d}'.strip())
def lua(p):
    R=lupa.LuaRuntime(unpack_returned_tuples=True); R.execute('_=function(x) return x end'); R.execute(open(p,encoding='utf8').read())
    def py(x):
        if lupa.lua_type(x)!='table': return x
        k=list(x.keys()); return [py(x[i]) for i in range(1,len(k)+1)] if k and k[0]==1 else {a:py(x[a]) for a in k} if k else []
    return py(R.globals().data())
def maille(p,_c={}):
    if p not in _c:
        m=lua(p); b=open(p+'.blob','rb').read(); A={k:np.frombuffer(b,'<f4',v['count']//4,v['offset']).reshape(-1,v['numComp']) for k,v in m['vertexAttr'].items()}; s=m['subMeshes'][0]['indices']; I={k:np.frombuffer(b,'<u4',v['count']//4,v['offset']).reshape(-1,3) for k,v in s.items()}
        fin=max(v['count']+v['offset'] for v in [*m['vertexAttr'].values(),*s.values()]); P=A['position'][I['position']]; N=A['normal'][I['normal']]; f=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]).astype(float)
        t(f'maille {p[len(C):]}',fin==len(b) and all((i<len(A[k])).all() for k,i in I.items()) and np.isfinite(P).all() and (np.linalg.norm(f,axis=1)*((f*N.sum(1)).sum(1)<0)).sum()<(.0002 if '_l0' in p else .0015)*np.linalg.norm(f,axis=1).sum() and abs(np.linalg.norm(A['normal'],axis=1)-1).max()<.01); _c[p]=(P,A['uv0'][I['uv0']],N,A['jointWeights'][I['jointWeights']] if 'jointWeights' in A else None)
    return _c[p]
def palette(p,_c={}):
    if p not in _c and os.path.basename(p)=='tissu.dds':
        from PIL import Image; a=Image.open(p); t('texture tissu.dds',a.size==(4096,4096) and os.path.getsize(p)==128+sum(max(1,(4096>>k)//4)**2*8 for k in range(13))); _c[p]=np.asarray(a.convert('RGB').resize((1024,1024),4))/255.
    if p not in _c and os.path.basename(p)=='marques.dds':
        from PIL import Image; a=Image.open(p); t('texture marques.dds',a.size==(2048,2048) and os.path.getsize(p)==128+sum(max(1,(2048>>k)//4)**2*16 for k in range(12))); _c[p]=np.asarray(a.convert('RGB').resize((1024,1024),4))/255.
    if p not in _c and os.path.basename(p)=='caisse.dds':      # bandes de couleur : une ligne suffit
        from PIL import Image; a=Image.open(p); t('texture caisse.dds',a.size==(2048,2048) and os.path.getsize(p)==128+sum(max(1,(2048>>k)//4)**2*8 for k in range(12))); _c[p]=np.asarray(a.convert('RGB'))[:,0]/255.
    if p not in _c: b=open(p,'rb').read(); n=struct.unpack('<I',b[16:20])[0]//4; dt=b[84:88]; q=8 if dt==b'DXT5' else 0; s=16 if q else 8; v=[struct.unpack('<H',b[128+s*i+q:130+s*i+q])[0] for i in range(n)]; _c[p]=np.array([[(x>>11)/31,(x>>5&63)/63,(x&31)/31] for x in v]); t(f'texture {os.path.basename(p)}',len(b)==128+sum(max(1,(n*4>>k)//4)**2*s for k in range((n*4).bit_length())))
    return _c[p]
grp=lambda f:'voiture_grp' if '/mrv/' in f.replace(os.sep,'/') else 'voiture_mr6v'
def noeuds(D,n,X,et,out,ouvert,os_={}):
    M=np.array(n['transf'],float).reshape(4,4); a=n.get('animations') or {}
    for e,v in a.items():
        i=v['params']['id']
        if i.startswith('::'):
            if e in et and et[e]==0: return
        elif e==ouvert: k=lua(D+i); M=np.array(k['transfs'][-1],float).reshape(4,4)@M
    X=M@(os_[n['name']] if n['name'] in os_ else X)
    if n['name'].endswith('_nuit') or n['name']=='fenetres': return      # même maille que la version de jour
    if n.get('mesh') or n.get('skin'):
        P,U,N,W=maille(D+(n.get('mesh') or n['skin'])); mt=open(D+(n.get('materials') or n['skinMaterials'])[0],encoding='utf8').read(); tx=re.search(r'(?:albedo\w*|emissive)Tex = \{\s*fileName = "([^"]+)"',mt)[1]; c=palette(D+'mat/'+tx); dessin=c.ndim==3; uv=U if dessin else np.zeros_like(U)-1; m_=(U.mean(1)*1024).astype(int).clip(0,1023); c=c[m_[:,1],m_[:,0]] if dessin else c[np.minimum((U[:,0,1 if tx.endswith('caisse.dds') else 0]*len(c)).astype(int),len(c)-1)]; t('tissu dans sa planche',(U>=0).all() and (U<=1).all()) if dessin else None; em=re.search(r'emissiveScale = \{ ([^}]*)\}',mt); v_=np.array([float(x) for x in em[1].split(',') if x.strip()]) if em else 1; c=c*v_/max(1,np.max(v_)); Q,NQ=P@X[:3,:3]+X[3,:3],N@X[:3,:3]
        if n.get('skin') and os_:
            j=[os_[y['name']] for y in n['children']]; w=W[...,:2]-[1,2]; w=w/w.sum(-1,keepdims=True); Q=sum(w[...,k:k+1]*(P@j[k][:3,:3]+j[k][3,:3]) for k in (0,1)); NQ=sum(w[...,k:k+1]*(N@j[k][:3,:3]) for k in (0,1)); NQ=NQ/np.linalg.norm(NQ,axis=-1,keepdims=True)
        out.append((Q,c,np.full(len(P),4 if tx.endswith('marques.dds') else 3 if dessin else 1 if 'TRANSPARENT' in mt else 2 if em else 0),n['name'],NQ,uv))
        if n.get('skin'): return
    for x in n.get('children') or []: noeuds(D,x,X,et,out,ouvert,os_)
def mailles(n): return ([n[k] for k in ('mesh','skin') if n.get(k)])+[x for c in n.get('children') or [] for x in mailles(c)]
PLAFOND=dict(mr3v=200000,mr6v=300000,mrv=200000); S={}; REEL=dict(mr3v=(54,2.8,500,110,1),mr6v=(108,2.8,1000,110,1),mrv=(46.12,2.5,350,100,0)); bilan={}
for mu in sorted(glob.glob(C+'*/*.mu.lua')):
    n=os.path.basename(mu)[:-7]; D=os.path.dirname(mu).replace('\\','/')+'/'; GRP=grp(D); V=lua(mu)['vehicles']; m=[lua(D+v['name']) for v in V]; L=[d['metadata']['extent']['bbMax'][0]-d['metadata']['extent']['bbMin'][0] for d in m]; tot=sum(L); x=tot/2; R=REEL[n]
    cap=sum(d['metadata']['transportVehicle']['compartments'][0]['loadConfigs'][0]['cargoEntry']['capacity'] for d in m); lv=[d['metadata']['landVehicle'] for d in m]; w=m[0]['metadata']['extent']['bbMax'][1]*2; mo=[bool(l['engines']) for l in lv]
    t(f'{n} : longueur, largeur, capacité, vitesse',abs(tot-R[0])<.01 and abs(w-R[1])<.01 and cap==R[2] and abs(min(l['topSpeed'] for l in lv)*3.6-R[3])<.01,f'{tot:.2f} m, {w:.2f} m, {cap}, {R[3]} km/h')
    for q in ('ferme','ouvert','moyen','loin1','loin2'):
        O=[]; x=tot/2; det=[]
        for i,(v,d,l) in enumerate(zip(V,m,L)):
            e=d['metadata']['extent']; av=v['forward']; X=np.eye(4); X[3,0]=x-(e['bbMax'][0] if av else -e['bbMin'][0]); 
            if not av: X[0,0]=X[1,1]=-1
            tete,queue=i==0,i==len(V)-1; et={'front_forward_parts_on':int(tete and av),'back_backward_parts_on':int(queue and not av)}; o=[]; noeuds(D,d['lods'][{'moyen':1,'loin1':2,'loin2':3}.get(q,0)]['node'],X,et,o,'open_all_doors' if q=='ouvert' else ''); O+=o; det+=[(i,p) for p in o]; x-=l
        P,c,k=[np.concatenate([o[j] for o in O]) for j in (0,1,2)]; S[f'{n}_{q}_P'],S[f'{n}_{q}_C'],S[f'{n}_{q}_K'],S[f'{n}_{q}_N']=P.astype('f4'),c.astype('f4'),k,np.concatenate([o[4] for o in O]).astype('f4'); S[f'{n}_{q}_U']=np.concatenate([o[5] for o in O]).astype('f4')
        if q=='ferme':
            corps=np.concatenate([p[0] for i,p in det if 'caisse' in p[3] or 'dehors' in p[3]]).reshape(-1,3); z=P.reshape(-1,3)[:,2]; att=corps[:,0].max()-tot/2
            blanc=[i for i,p in det if p[3].endswith('feux_blancs')]; rouge=[i for i,p in det if p[3].endswith('feux_rouges')]; t(f'{n} : blanc en tête, rouge en queue',blanc==[0] and rouge==[len(V)-1])
            t(f'{n} : pantographe',any('pantographe' in p[3] for _,p in det)==bool(R[4]),'présent' if R[4] else 'absent, troisième rail'); t(f'{n} : roues sur le rail',abs(z.min()+.03)<.01,f'boudin à {z.min():.3f} m'); bilan[n]=dict(triangles=[sum(len(maille(D+x)[0]) for d in m for x in mailles(d['lods'][l]['node'])) for l in range(len(m[0]['lods']))],haut=round(float(z.max()),2),attelage_depasse=round(float(att),2),caisse=[round(float(abs(corps[:,1]).max()*2),2)])
            t(f'{n} : triangles de près',bilan[n]['triangles'][0]<=PLAFOND[n],f"{bilan[n]['triangles']}, plafond {PLAFOND[n]}")
            for a,b in zip(range(len(V)),range(1,len(V))):
                xa=np.concatenate([p[0] for i,p in det if i==a and 'bogie' not in p[3] and 'essieu' not in p[3]]).reshape(-1,3)[:,0].min(); xb=np.concatenate([p[0] for i,p in det if i==b and 'bogie' not in p[3] and 'essieu' not in p[3]]).reshape(-1,3)[:,0].max(); t(f'{n} : jonction {a+1}-{b+1}',abs(xa-xb)<.005,f'{1000*(xa-xb):.1f} mm')
        if q=='ouvert':
            y=[abs(p[0].reshape(-1,3)[:,1]).max() for i,p in det if p[3].startswith('porte') and not p[3].endswith('_mains')]; t(f'{n} : portes sorties',min(y)>w/2+.02,f'{len(y)} pièces')
    # courbe : chaque caisse tient sur ses deux pivots, chaque os sur les points que lui donne fakeBogies
    def pose(R,c,d,b):
        P=[np.array([R*np.sin((c+d*u)/R),R*np.cos((c+d*u)/R)-R,0]) for u in b]; e=(P[0]-P[1])/np.linalg.norm(P[0]-P[1])*np.sign(b[0]-b[1]); X=np.eye(4); X[0,:3]=e; X[1,:3]=[-e[1],e[0],0]; X[3,:3]=(P[0]+P[1])/2-e*(b[0]+b[1])/2; return X
    for R,lv in ((55,0),(150,0),(400,0),(-55,0),(55,1),(55,2),(150,2)):
        x=tot/2; O=[]; bords=[]; pire=mur=mil=0
        for v,d,l in zip(V,m,L):
            e=d['metadata']['extent']; av=1 if v['forward'] else -1; c=x-(e['bbMax'][0] if av>0 else -e['bbMin'][0]); r=d['metadata']['railVehicle']['config']; g={}
            for f in r['fakeBogies'][lv]: g.setdefault(f['group'],[]).append(f['position'])
            os_={k:pose(R,c,av,b) for k,b in g.items()}; X=os_[GRP]; os_.update({f'bogie{k+1}':pose(R,c,av,(b_+1,b_-1)) for k,b_ in enumerate(sorted(q_['transf'][12] for q_ in d['lods'][0]['node']['children'] if q_['name'].startswith('bogie')))}); fixe=pose(R,c,av,(.01,-.01)); mil=max(mil,max(np.linalg.norm(np.array([b_,0,0,1])@(X-fixe)) for b_ in g[GRP])); et={'front_forward_parts_on':int(av>0 and x==tot/2),'back_backward_parts_on':int(av<0)}; o=[]; noeuds(D,d['lods'][lv]['node'],fixe,et,o,'',os_); O+=o; b={}
            def plis(q):
                if q.get('skin'):
                    P,_,_,W=maille(D+q['skin']); w=W.reshape(-1,4); p=P.reshape(-1,3); f=next(k for k in o if k[3]==q['name'])[0].reshape(-1,3); y=p@X[:3,:3]+X[3,:3]; b[q['name']]=f[w[:,1]-2>.4985]; b[q['name']+'_mur']=np.linalg.norm((f-y)[w[:,1]-2<1e-3],axis=1).max()
                for z in q.get('children') or []: plis(z)
            plis(d['lods'][lv]['node']); bords.append(b); x-=l
        for i in range(len(V)-1):
            for t_ in ('soufflet','passage')[:2 if lv<2 else 1]:
                k,h=[f'{t_}_{"ar" if V[z]["forward"]==(z==i) else "av"}' for z in (i,i+1)]; A,B_=bords[i][k],bords[i+1][h]; pire=max(pire,max(np.linalg.norm(B_-a,axis=1).min() for a in np.unique(A.round(4),axis=0))); mur=max(mur,bords[i][k+'_mur'],bords[i+1][h+'_mur'])
        t(f'{n} : soufflets fermés, rayon {R} m{f", niveau {lv}" if lv else ""}',pire<.002 and mur<.001,f'écart au milieu {1000*pire:.2f} mm, à la paroi {1000*mur:.2f} mm ; caisse à {1000*mil:.0f} mm de la position centrale du jeu')
        if (R,lv)==(55,0): S[f'{n}_courbe_P'],S[f'{n}_courbe_C'],S[f'{n}_courbe_K'],S[f'{n}_courbe_N']=[np.concatenate([o[j] for o in O]).astype('f4' if j!=2 else int) for j in (0,1,2,4)]; S[f'{n}_courbe_U']=np.concatenate([o[5] for o in O]).astype('f4')
for f in sorted(glob.glob(C+'*/msh/vantail_[gd]_a[vr]_l0.msh')):      # chants : sans eux on voit au travers du vantail de biais
    P,_,N,_=maille(f); n_=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); n_/=np.linalg.norm(n_,axis=1)[:,None]; r=[]
    for ax in (0,2):
        for lo,s in ((P[...,ax].min(),-1),(P[...,ax].max(),1)): w=(abs(P[...,ax]-lo)<1e-4).all(1); r.append(w.any() and (n_[w][:,ax]*s>.9).all() and (N[w][...,ax]*s>.9).all())
    t(f'{f.replace(os.sep,"/").split("/")[-3]}/{os.path.basename(f)} : quatre chants vers le dehors',all(r),str(sum(map(bool,r))))
for f in glob.glob(C+'*/*.mdl'):
    d=lua(f); D=os.path.dirname(f)+'/'; md=d['metadata']; n=os.path.basename(f)[:-4]; noms=[]
    def w(x): noms.append(x['name']); [w(y) for y in x.get('children') or []]
    an=lambda x:any('_parts_' in k for k in x.get('animations') or {}) or any(an(y) for y in x.get('children') or []); sk=md['transformatorConfig']['skipFromLod']; t(f'{n} : feux animés à tous les niveaux',all(i<sk for i,l in enumerate(d['lods']) if an(l['node'])),f'{len(d["lods"])} niveaux, arrêt au {sk}')
    # quatre niveaux (choix de l'utilisateur, 29/12/2026) ; du wiki TF3 : allègement à chaque passage, passes de dessin, transparence, lumières
    def couples(x): return [(x.get(k),y) for k,m_ in (('mesh','materials'),('skin','skinMaterials')) if x.get(k) for y in x[m_]]+[c for z in x.get('children') or [] for c in couples(z)]
    CP=[couples(l['node']) for l in d['lods']]; TR=[sum(len(maille(D+a_)[0]) for a_,_ in c) for c in CP]; bb=d['boundingInfo']; lum=md['lightSourceList']['lights']
    TR[3]=sum(len(maille(D+a_)[0]) for a_,m_ in CP[3] if '_nuit' not in m_ and 'feux_rouges' not in m_)      # un seul des quatre feux est dessiné à la fois
    t(f'{n} : triangles par niveau',len(TR)==4 and TR[1]<=TR[0]*.75 and TR[2]*3<=TR[1] and TR[3]<=1200,str(TR)); t(f'{n} : dernier niveau, une passe pour la caisse, fenêtres et anneau allumés',sorted({m_.split('/')[-1][:-4].replace('_nuit','') for _,m_ in CP[-1]})==sorted(['dehors','fenetres']+(['feux_blancs','feux_rouges'] if 'extremite' in n or n=='metropolis' else [])),'passes '+str([len(set(c)) for c in CP])); t(f'{n} : vitres jusqu’à 120 m seulement',not any('verre' in m_ for c in CP[2:] for _,m_ in c) and len({c for c in CP[0] if 'verre' in c[1]})<=9)
    t(f'{n} : lumières de 32 m au plus, dans la boîte englobante, coupées au loin',all(l['radius']<=32 and 0<l['visibleTo']<=400 and all(bb['bbMin'][k]-.01<=l['transf'][12+k]<=bb['bbMax'][k]+.01 for k in range(3)) and (l['type']!='SPOT' or l['transf'][12]+l['radius']<=bb['bbMax'][0]+.01) for l in lum))
    [w(l['node']) for l in d['lods'][:1]]; t(f'{n} : noms uniques',len(noms)==len(set(noms))); t(f'{n} : renvois',set(md['railVehicle']['config']['axles'])|{f['group'] for f in md['railVehicle']['config']['fakeBogies'][0]}<=set(noms) and md['transportVehicle']['engineTransportModes'] in ([],['ELECTRIC_TRAIN']) and all(l['meshId'] in noms for l in md['lightSourceList']['lights']) and all(s['group'] in noms for s in md['seatProvider']['seats']))
    e=md['extent']; X=np.array([s['transf'][12:15] for s in md['seatProvider']['seats']]); t(f'{n} : voyageurs dans la caisse',(abs(X[:,1])<e['bbMax'][1]-.2).all() and (X[:,0]>e['bbMin'][0]).all() and (X[:,0]<e['bbMax'][0]).all(),f'{len(X)} places visibles'); t(f'{n} : {"vendue en rame seulement"}',md['transportVehicle']['multipleUnitOnly'] and not md['transportVehicle']['filterTags'])
    H=[(l.get('fromTime'),l.get('toTime')) for l in md['lightSourceList']['lights'] if l['mask']==32]; t(f'{n} : lampes de salle en relais jour et nuit',len(H)>0 and H.count((6,20))==H.count((20,6))==len(H)/2,f'{len(H)//2} lampes à la fois')
    ic=glob.glob(D+f'icons/{n}_*.tga'); t(f'{n} : icônes',len(ic)==5,f'{len(ic)}/5')
    if len(ic)==5:
        from PIL import Image; I=lambda s:Image.open(D+f'icons/{n}_{s}.tga'); a_,b_=I('icon_small@2x'),I('icon_small_cblend@2x'); z_=np.asarray(b_).astype(float); t(f'{n} : icônes et masques de même taille, bande colorable',a_.size==b_.size and I('icon20@2x').size==I('icon20_cblend@2x').size and a_.mode==I('store').mode=='RGBA' and b_.mode=='L' and .05<(z_>200).mean()<.35 and z_[-9:].max()==0)
    for m_ in ('caisse','dehors'):
        x_=open(D+f'mat/{m_}.mtl',encoding='utf8').read(); t(f'{n} : {m_} colorable par le joueur','PHYSICAL_NRML_MAP_CBLEND_DIRT' in x_ and f"tex/{dict(caisse='caisse_usure',dehors='teinte')[m_]}.dds" in x_ and x_.count('"::/vehicle/shared/mat/tex/')==4); 
    b_=open(D+'mat/tex/teinte.dds','rb').read(); w_=b_[84:88]==b'DXT1' and [struct.unpack('<H',b_[128+8*k:130+8*k])[0]>>11 for k in range(512)]; pb=palette(D+'mat/tex/palette.dds'); bl=[k for k in range(512) if abs(pb[k]-np.array([0x57,0xB4,0xE6])/255).max()<.03]; t(f'{n} : seul le bleu prend la couleur',bool(bl) and [k for k in range(512) if w_[k]<16]==bl,f'{len(bl)//8} teinte(s)')
    # usure : masques remplis, propre à neuf, visible en vieillissant (formule de shaders/util/dirt_rust.fs), chaque triangle dans une seule bande de couleur
    from PIL import Image; import usure_rames as US; cu=np.asarray(Image.open(D+'mat/tex/caisse_usure.dds').convert('RGB')).astype(float)/255; fl=cu[:4*US.HB,:,1]; vu=lambda a:float((np.clip((fl-(1-a))/(a*.92+.01),0,1)>.2).mean()) if a else 0.; x_=open(D+'mat/caisse.mtl',encoding='utf8').read()
    t(f'{n} : usure réglée comme les trains du jeu',all(f'{k} = {v}' in x_ for k,v in US.MATIERE.items() if not isinstance(v,list)) and 'dirtFactor' not in x_); t(f'{n} : usure des flancs croissante avec l\u2019âge',.005<vu(.25)<vu(.5)<vu(1) and vu(.5)>.12 and vu(1)>.9,' '.join(f'{100*vu(a):.0f} %' for a in (.25,.5,.75,1))); t(f'{n} : couleur du joueur sur la seule bande bleue de la caisse',cu[4:US.HB-4,:,0].max()<.05 and cu[US.HB+4:,:,0].min()>.95)
    for p_ in sorted(glob.glob(D+'msh/*caisse_l*.msh')+[y for y in glob.glob(D+'msh/vantail_?_a?_l*.msh')]): v_=maille(p_)[1][:,:,1]*US.W; b_=np.floor(v_/US.HB); b_=np.where(b_>5,6+np.floor((v_-6*US.HB)/32),b_); t(f'bande unique {os.path.basename(p_)}',(np.ptp(b_,1)==0).all() and v_.min()>=0 and v_.max()<US.W)
import wave
for f in sorted(glob.glob(C+'*/*.mdl')):      # sons : chaque voiture a son jeu, présent, au format du jeu
    n=os.path.basename(f)[:-4]; D=os.path.dirname(f)
    if n=='metropolis': continue
    md=lua(f)['metadata']; g=md['soundConfig']['soundSet']['name']; q='motrice' if md['landVehicle']['engines'] else 'remorque'; p=C+g.split('/vehicle/train/')[-1]+'.lua'; w_=re.findall(r'"(gpe/\w+\.wav)"',open(p,encoding='utf8').read()) if os.path.exists(p) else []
    def bon(x): h=wave.open(f'{D}/sound/{x}'); return (h.getnchannels(),h.getsampwidth(),h.getframerate())==(1,2,48000)
    t(f'{n} : jeu de sons',g.startswith(os.path.basename(os.path.normpath(MOD))+'::') and g.endswith(f'gpe_{q}.snd') and len(w_)>=11 and all(os.path.exists(f'{D}/sound/{x}') and bon(x) for x in w_) and os.path.exists(D+'/sound/gpe.script.lua') and 'horn' not in open(p,encoding='utf8').read(),f'{q}, {len(w_)} fichiers')
for a in glob.glob(C+'*/ani/*.ani'): k=lua(a); t('animation '+os.path.basename(a),k['times'][0]==0 and len(k['times'])==len(k['transfs']) and all(len(x)==16 for x in k['transfs']) and np.allclose(k['transfs'][0 if 'open' in a else -1],np.eye(4).ravel()))
j=lambda p:json.load(open(f'{MOD}/{p}',encoding='utf8')); mi,md_,st=j('mod.json'),j('_metadata/modinfo.json'),j('strings.json'); tx={f:open(f,encoding='utf8').read() for f in glob.glob(C+'**/*',recursive=True) if f.endswith(('.mdl','.mu.lua','.mtl'))}
t('les deux familles réunies',sorted(map(os.path.basename,glob.glob(C+'*')))==['mr','mrv']); t('les trois rames dans le même groupe de la boutique',[s.count('::/vehicle/train/mr/metropolis.mdl') for f,s in tx.items() if f.endswith('.mu.lua')]==[1,1,1]); t('identifiant = dossier',mi['modId']==os.path.basename(os.path.normpath(MOD)),mi['modId']); t("aucun renvoi vers l'ancien mod de la MRV",not [f for f,s in tx.items() if 'alstom_mrv' in s])
t('renvois au mod : son propre identifiant',all(x==mi['modId'] for s in tx.values() for x in re.findall(r'(kalemillion\w*)::',s))); cl={x for s in tx.values() for x in re.findall(r'_\("(\w+)"\)',s)}; rv=[(os.path.basename(f),x) for f,s in [*tx.items(),*((f,open(f,encoding='utf8').read()) for f in glob.glob(C+'*/sound/*.lua'))] for i_,x in re.findall(r'"(kalemillion\w*)::(/[^"@]+)',s) if i_!=mi['modId'] or not any(os.path.exists(MOD+'/content'+x+e) for e in ('','.lua','.tl'))]; t('fichiers cités par identifiant : tous présents',not rv,str(rv[:4]) if rv else ''); t('groupe racine unique',all((grp(f) in s) and not ({'voiture_grp','voiture_mr6v'}-{grp(f)}).pop() in s for f,s in tx.items() if f.endswith('.mdl'))); t('renvoi de groupe vers un fichier présent',all(os.path.exists(f'{MOD}/content{x}') or os.path.exists(f'{MOD}/content{x}.lua') for s in tx.values() for x in re.findall(r'groupFileName = "\w+::([^"]+)"',s))); t('noms traduits dans toutes les langues',cl and all(cl==set(v) for v in st.values()),f'{len(cl)} clés, {len(st)} langues')
# portes : les vraies fonctions du jeu doivent rendre une lecture égale à la vitesse de simulation
import zipfile; from lupa import LuaRuntime
Z_=zipfile.ZipFile('C:/Games/Transport Fever 3/base/content/scripts.zip'); K_=LuaRuntime(); lib=lambda n:Z_.read(f'scripts/{n}.lua').decode('utf8')
K_.execute("math.mapClamp=function(x,a,b,c,d) return c+(d-c)*math.max(0,math.min(1,(x-a)/(b-a))) end"); K_.globals().A_=K_.execute(lib('audioutil')); K_.execute('require=function() return A_ end'); K_.globals().U_=K_.execute(lib('soundsetutil')); K_.execute('require=function(n) return n:find("audioutil") and A_ or U_ end')
for f in sorted(glob.glob(C+'*/sound/*.snd.lua')):
    K_.execute(open(f,encoding='utf8').read()); r_=K_.eval('''(function() local r={} for _,u in ipairs(data().updateScript.params.updateFunctions) do if u.eventKey=="openDoors" or u.eventKey=="closeDoors" then for _,s in ipairs{.25,.5,1,2,3,4,8,16} do r[#r+1]=u.type=="SampleCurve" and u.params.pitchScriptingInfoKey=="railVehicle" and u.params.pitchParamName=="gameSpeedUp" and math.abs(A_.sampleCurve(u.params.pitchCurve,s)-s)<1e-6 and math.abs(A_.sampleCurve(u.params.gainCurve,s)-(s<=1 and 1 or 0))<1e-6 end end end return r end)()'''); r_=list(r_.values()); t(f'{os.path.basename(f)} : portes entendues à vitesse normale, muettes en accéléré',len(r_)==16 and all(r_),f'{sum(r_)}/16')
# réglages bas du jeu : textures divisées par 4 (qualité minimum), avec une marge à 8 ; chaque couleur doit y rester la même
import io,palette_rames as Q_,usure_rames as US_; from PIL import Image as Im_
def reduit(p,k):
    b=open(p,'rb').read(); L=struct.unpack('<I',b[16:20])[0]; assert b[84:88]==b'DXT1'; o=128+sum(max(1,(L>>i)//4)**2*8 for i in range(k)); n=L>>k; h=bytearray(b[:128]); h[12:24]=struct.pack('<3I',n,n,max(1,n//4)**2*8); h[28:32]=struct.pack('<I',1); return np.asarray(Im_.open(io.BytesIO(bytes(h)+b[o:o+max(1,n//4)**2*8])).convert('RGB')).astype(float)
def lu(a,u,v): x,y=u*a.shape[1]-.5,v*a.shape[0]-.5; i,j=int(np.floor(x)),int(np.floor(y)); r,s=x-i,y-j; g=lambda j,i:a[j%a.shape[0],i%a.shape[1]]; return (g(j,i)*(1-r)+g(j,i+1)*r)*(1-s)+(g(j+1,i)*(1-r)+g(j+1,i+1)*r)*s      # lecture adoucie, comme la carte graphique
for D_ in sorted(glob.glob(C+'*/mat/tex')):
    cas=[(f_,(i+.5)/Q_.NC+d,.5) for f_ in ('palette','palette_mga') for i in range(len(Q_.COL)) for d in (-US_.DU,0,US_.DU)]+[(f_,.5,(i*US_.HB+US_.HB/2)/US_.W) for f_ in ('caisse','caisse_mga') for i in range(len(US_.BANDES))]+[(f_,.5,(len(US_.BANDES)*US_.HB+32*i+16)/US_.W) for f_ in ('caisse','caisse_mga') for i in range(len(US_.CASES))]+[('teinte',(i+.5)/Q_.NC,.5) for i in range(len(Q_.COL))]
    for k_ in (2,3): I_={f_:(reduit(f'{D_}/{f_}.dds',0),reduit(f'{D_}/{f_}.dds',k_)) for f_ in ('palette','palette_mga','caisse','caisse_mga','teinte')}; e_=[(float(abs(lu(I_[f_][0],u,v)-lu(I_[f_][1],u,v))[:1 if f_=='teinte' else 3].max()),f_,round(u,3),round(v,3)) for f_,u,v in cas]; t(f'couleurs justes, textures divisées par {2**k_}',max(e_)[0]<10,f'écart {max(e_)} sur 255')
for f_ in sorted(glob.glob(C+'*/mr*_extremite.mdl')):      # caméra avant : rien de la rame dans son champ
    D_=os.path.dirname(f_); p_=lua(f_)['metadata']['cameraConfig']['positions'][0]; o_=np.array(p_['transf'][12:15]); r_=np.tan(np.radians(p_['fov']/2)); X_=np.concatenate([maille(y)[0].reshape(-1,3) for y in glob.glob(D_+'/msh/extremite_*_l0.msh')])-o_; d_=X_[:,0]; g_=(d_>0)&(abs(X_[:,2])<d_*r_)&(abs(X_[:,1])<d_*r_*2.4); t(f'{os.path.basename(f_)[:-4]} : caméra avant devant la vitre, champ libre',X_[abs(X_[:,2])<.6][:,0].max()<-.05 and not g_.any(),f'x = {o_[0]:.2f} m, {-100*X_[abs(X_[:,2])<.6][:,0].max():.0f} cm devant la face')
# à haute vitesse, la traction domine l'ambiance (demande de l'utilisateur, 29/12/2026)
import sons_bilan
for D_ in sorted(glob.glob(C+'*/sound')): fa_='mrv' if 'mrv' in os.path.basename(os.path.dirname(D_)) else 'mr'; e_=sons_bilan.ecarts(D_,fa_,(70,80,90,100)); t('traction au-dessus de l’ambiance de 70 à 100 km/h',min(q[1] for q in e_)>=6 and min(q[2] for q in e_)>=3,f'{min(q[1] for q in e_)} dB à pleine puissance, {min(q[2] for q in e_)} dB à vitesse stable')
for D_ in sorted(glob.glob(C+'*/sound')): a_=sons_bilan.aigu(D_,'mrv' if 'mrv' in os.path.basename(os.path.dirname(D_)) else 'mr'); t('pas de bruit suraigu au-delà de 70 km/h',max(q[1] for q in a_)<-8,f'au-dessus de 1 950 Hz : {max(q[1] for q in a_)} dB au plus par rapport au tout')
for D_ in sorted(glob.glob(C+'*/sound')):      # « trop électrique », « aigu gênant au-delà de 70 » (utilisateur, 29/12/2026)
    fa_='mrv' if 'mrv' in os.path.basename(os.path.dirname(D_)) else 'mr'; n_={s:sons_bilan.notes(f'{D_}/gpe/{s}.wav') for s in ('motor_2','ebrake_3')}; t('moteur : notes pures discrètes',max(v[0] for v in n_.values())<=.35 and max(v[1] for v in n_.values())<10,str({k:(round(100*a_),round(b_)) for k,(a_,b_) in n_.items()}))
    K_2,L_2=sons_bilan.lit(D_); h_={p['s']:[round(float(sons_bilan.ton(K_2,p,sons_bilan.f(K_2['VITESSE'],v))),3) for v in range(70,111,10)] for p in L_2 if p['s'].startswith(('motor','ebrake')) and p['ref']}; t('moteur : hauteur plafonnée au-delà de 70 km/h',bool(h_) and all(q[-1]/q[0]<1.08 and q[-1]<=1.12 for q in h_.values()) and not {p['s'] for p in L_2}&{'motor_3','motor_4','ebrake_4'},str(h_))
for D_ in sorted(glob.glob(C+'*/mat')): v_={n:[float(x) for x in re.search(r'emissiveScale = \{ ([^}]*)\}',open(f'{D_}/{n}.mtl',encoding='utf8').read())[1].split(',') if x.strip()] for n in ('feux_blancs','feux_rouges','feux_blancs_nuit','feux_rouges_nuit')}; t('bandes LED sous le seuil de blanc de l’écran',max(v_['feux_blancs'])<=.87 and 2*max(v_['feux_blancs_nuit'])<=.87 and max(v_['feux_rouges'])<=1.1 and 2*max(v_['feux_rouges_nuit'])<=1.1,str({k:max(v) for k,v in v_.items()}))
for D_ in sorted(glob.glob(C+'*/mat/soufflet.mtl')): t('soufflets salissables comme la caisse','SKINNING_PHYS_NRML_MAP_CBLEND_DIRT' in open(D_,encoding='utf8').read())
# script de couleur : essayé contre un faux moteur de jeu, avec les valeurs relevées en jeu
D_=C+'mr/'; L_=LuaRuntime(); t('couleur : un seul script, déclaré',len(glob.glob(C+'*/couleur.gs.lua'))==1 and 'couleur.script@guiUpdate' in open(D_+'couleur.gs.lua',encoding='utf8').read()); L_.execute("""
V={[1]={-2.4e-9,0,.5},[2]={-1,-1,-1},[3]={.3,.2,.1},[4]={-5.9e-12,.5,.5},[5]={-.2,.01,.02}} MODELE={} N=0
api={type={ComponentType={TRANSPORT_VEHICLE=1},enum={Carrier={RAIL=1}},Vec3f={new=function(x,y,z) return {x,y,z} end}},res={modelRep={getName=function(i) return MODELE[i] or MOD.."::/vehicle/x.mdl" end}},
cmd={makeEntitySetColorCmd=function(e,c) return {e,c} end,sendCommand=function(c) V[c[1]]=c[2] N=N+1 end},engine={entityExists=function(e) return V[e]~=nil end,util={vehicle={getVehiclesByCarrier=function() return {1,2,3,4,5} end}},
getComponent=function(e) local p={part={modelId=e,color={x=V[e][1],y=V[e][2],z=V[e][3]}}} return {transportVehicleConfig={vehicles={p,p,p}}} end}}"""); L_.globals().MOD=mi['modId']; L_.execute("MODELE[4]='autre_mod::/vehicle/x.mdl'"); L_.execute(open(D_+'couleur.script.lua',encoding='utf8').read()); L_.execute("G=data().guiUpdate for i=1,4 do G() end A=N V[1]={-2.4e-9,0,.5} G() B=N for i=1,9 do G() end")
g_=L_.globals(); v_=lambda e:[g_.V[e][k] for k in (1,2,3)]; t('couleur : rouge infime corrigé, recorrigé à l’image suivante, sans envois répétés',v_(1)==[.002,.002,.5] and g_.A==1 and g_.B==2 and g_.N==2,f'{g_.N} envois'); t('couleur : autres rames et autres mods intacts',v_(2)==[-1,-1,-1] and v_(3)==[.3,.2,.1] and v_(4)[0]<0 and v_(5)[0]==-.2)
LG={'en','fr','de','es','it','nl','pl','pt_BR','ru','ja','ko','zh_CN','zh_TW'}; t('descriptions dans les 13 langues du jeu',set(st)==LG and all(set(v)==set(st['en']) and all(60<=len(x) or l_ in ('ja','ko','zh_CN','zh_TW') for x in v.values()) for l_,v in st.items()),f'{len(st)} langues'); t('aucune mention essai dans les textes','essai' not in (json.dumps(md_,ensure_ascii=False)+json.dumps(st,ensure_ascii=False)).lower() and 'publier' not in json.dumps(md_,ensure_ascii=False)); t('nom de 32 caractères au plus',len(md_['name'])<=32,md_['name']); an_=[int(x) for f,s in tx.items() for x in re.findall(r'yearFrom = (\d+)',s)]; t('disponible à partir de 2027',set(an_)=={2027})
if len(sys.argv)>2: np.savez(sys.argv[2],**S)
print(len(ok),'contrôles réussis,',len(ko),'en échec'); [print('  ÉCHEC',x) for x in ko]; [print('  ',x) for x in ok if ':' in x and 'maille' not in x]; print(json.dumps(bilan))
json.dump(dict(reussis=ok,echecs=ko,rames=bilan),open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../controle/controle_'+os.path.basename(os.path.normpath(MOD))+'.json'),'w',encoding='utf8'),indent=1,ensure_ascii=False)
