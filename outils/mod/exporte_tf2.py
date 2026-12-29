"""Version Transport Fever 2 des deux mods, tirée des mods TF3 finis : python exporte_tf2.py   (n'installe rien)
Écrit jeu/tf2/kalemillion_alstom_mr_1 et ..._mrv_1. Mêmes mailles, textures, animations de portes et sons ; modèles, matières, rames et fiche réécrits.
Repris des exports TF2 du MP14 et du MI20 (Trains, lus seulement) : valeurs des matières et des lampes, bogies fictifs du groupe 0.
Propre à ce projet : soufflets en tranches et sons de la rame.
Soufflets : la première version gardait les os de TF3 ; vu dans TF2 le 29/12/2026, le soufflet entier partait avec l'os « voisine » (aucun véhicule du jeu ne pose un os par des bogies fictifs). Chaque demi-soufflet est maintenant coupé en tranches, chacune un groupe posé sur la voie, de la voiture au plan du joint.
Différences avec TF3 : pas de lampes ni d'heures (une seule copie des surfaces lumineuses, pas de fenêtres éclairées au loin), soufflets non salissables, pas de script de couleur (défaut propre à TF3)."""
import json,os,re,shutil,sys
import numpy as np
from pathlib import Path
from lupa import LuaRuntime
from PIL import Image,ImageOps
D=Path(__file__).resolve().parents[2]/'jeu'; PUB=D.parent/'publication/tf2'
def clair(v):
    if not hasattr(v,'items'): return v
    d={k:clair(x) for k,x in v.items()}
    return [d[i] for i in range(1,len(d)+1)] if d and all(isinstance(k,int) for k in d) else d
def lit(p): L=LuaRuntime(encoding='utf-8'); L.execute('function _(s) return s end'); L.execute(Path(p).read_text(encoding='utf-8-sig')); return clair(L.globals().data())
class Cle(str): pass      # texte à traduire
def lua(o,i=0):
    t='\t'*i
    if isinstance(o,dict): return '{\n'+''.join(f'{t}\t{k} = {lua(v,i+1)},\n' for k,v in o.items())+t+'}'
    if isinstance(o,list): return '{ '+', '.join(lua(v,i+1) for v in o)+' }'
    if isinstance(o,bool): return str(o).lower()
    if isinstance(o,Cle): return f'_({json.dumps(o)})'
    return json.dumps(o,ensure_ascii=False) if isinstance(o,str) else repr(round(o,6))
def ecrit(p,o): p.parent.mkdir(parents=True,exist_ok=True); p.write_text('function data()\nreturn '+lua(o)+'\nend\n',encoding='utf8',newline='\n')
def copie(a,b): b.parent.mkdir(parents=True,exist_ok=True); shutil.copy(a,b)
COM=dict(albedo_scale=dict(albedoScale=[1,1,1]),fade_out_range=dict(fadeOutEndDist=20000,fadeOutStartDist=10000),normal_scale=dict(normalScale=1),polygon_offset=dict(factor=0,forceDepthWrite=False,units=0),two_sided=dict(flipNormal=True,twoSided=False))
EMI=dict(lumiere=[4,3.88,3.72],signal=[2.4,.58,.05],feux_blancs=[.8,.78,.75],feux_rouges=[1,.024,.014])      # face : encore éblouissante à 3,6, avec un halo, pire la nuit (utilisateur, 29/12/2026) ; l'écran sature au blanc à 0,87, l'excédent part en halo. Avant : 17 sur l'anneau : halo « qui tente de remplacer le Soleil » (utilisateur, 29/12/2026) ; les dalles à 5,7, sur la même image, n'en avaient pas : tout passe dessous
CLAIR=dict(salle=1.5,tissu=1.5,passage=1.5)      # TF2 n'a pas de lampe : matières de la salle éclaircies d'autant pour compenser
NT=(8,5,3,3); MARGE=.5      # tranches par demi-soufflet selon le niveau ; recouvrement de chaque côté, en part de tranche
VIDE=('backBackwardParts','backForwardParts','blinkLightsLeft0','blinkLightsLeft1','blinkLightsRight0','blinkLightsRight1','blinkingLights0','blinkingLights1','brakeLights','frontBackwardParts','frontForwardParts','innerBackwardParts','innerForwardParts')
STD={f'{a}_{b}' for a in ('open','close') for b in ('all_doors','doors_left','doors_right')}
SON='''-- Sons de la rame, tirés des fichiers TF3 par exporte_tf2.py : ne pas modifier ici.
local soundsetutil = require "soundsetutil"

local function courbe(points, x)
	if x <= points[1][1] then return points[1][2] end
	for i = 2, #points do
		local a, b = points[i - 1], points[i]
		if x <= b[1] then return a[2] + (b[2] - a[2]) * (x - a[1]) / (b[1] - a[1]) end
	end
	return points[#points][2]
end

local function piste(data, name, refDist, p)
	soundsetutil.addTrack(data, name, refDist, function (track, input)
		local v = courbe(p.vitesse, (input.speed or 0.0) * 3.6)
		local gain = p.volume * courbe(p.gain, v)
		if p.puissance then gain = gain * courbe(p.puissance, input.power01 or 0.0) end
		if p.frein then gain = gain * courbe(p.frein, input.brakeDecel or 0.0) end
		track.gain = gain
		if p.plafond then v = courbe(p.plafond, v) end
		track.pitch = p.reference and math.max(0.25, math.min(4.0, v / p.reference)) or 1.0
	end)
end

-- Portes : seulement à l'arrêt et à vitesse normale. Au retour d'un menu, le jeu recrée les sons et rejoue la fermeture :
-- elle est donc coupée pendant la seconde qui suit toute interruption, et toujours en marche.
local horloge = os and os.clock
local vu, reprise = nil, -10.0
local function portes(data, cle, names, refDist, volume)
	soundsetutil.addEvent(data, cle, names, refDist, function (event, input)
		local t = horloge and horloge() or 0.0
		if horloge and (not vu or t - vu > 0.5) then reprise = t end
		vu = t
		local gain = courbe(volume, input.gameSpeedUp or 1.0)
		if (input.speed or 0.0) > 0.3 or (horloge and t - reprise < 1.0) then gain = 0.0 end
		event.gain = gain
		event.pitch = 1.0
	end)
end
'''
def appuis(moi,lui,w):
    """deux appuis (position sur la voie, écart le long de la voie) qui posent une tranche entre la pose de sa voiture (w=0) et celle de la voisine (w=1).
    Une voiture va d'un pivot à l'autre : son bout déborde vers l'extérieur de la courbe. Un appui « écart » déborde de même, le long de la tangente, comme les attelages à chevaux et les Citadis de TF2.
    Pour une courbe y=x²/2R : corde des pivots a,b : y=((a+b)x-ab)/2R ; appui p+o=x : y=(x²-o²)/2R."""
    (a,b),(c,d)=moi,lui; s=(1-w)*(a+b)+w*(c+d); t=(1-w)*a*b+w*c*d; m=s/2; L=[]; e=max(6.,(max(0.,m*m-t)+1e-9)**.5)      # droite visée : y=(s x - t)/2R
    for x,sg in ((m+e,1),(m-e,-1)):
        o2=x*x-s*x+t; assert o2>-1e-6,(w,x,o2); o=max(o2,0)**.5; L.append((x-sg*o,sg*o))      # appui pris vers le joint
    return L
def coupe(P,lo,hi):
    """triangle limité aux partages compris entre lo et hi"""
    for sg,l in ((1,lo),(-1,-hi)):
        O=[]
        for u,v in zip(P,P[1:]+P[:1]):
            du,dv=sg*u[-1]-l,sg*v[-1]-l
            if du>=-1e-9: O.append(u)
            if (du>1e-9 and dv<-1e-9) or (du<-1e-9 and dv>1e-9): O.append(u+(v-u)*du/(du-dv))
        P=O
        if len(P)<3: return []
    return [(P[0],P[i],P[i+1]) for i in range(1,len(P)-1)]
def tranche(a,b,k,n):
    """tranche k sur n d'une maille à os, coupée net aux valeurs voulues du partage entre les deux voitures ; débords identiques à la voisine, donc sans jour en courbe"""
    m=lit(a); B=a.with_name(a.name+'.blob').read_bytes(); at=lambda c:(lambda q:np.frombuffer(B,'<f4',q['count']//4,q['offset']).reshape(-1,q['numComp']))(m['vertexAttr'][c]); K=('position','normal','uv0','tangent')
    J=at('jointWeights'); w=((np.floor(J)==2)*(J%1)).sum(1)/.999; X=np.c_[tuple(at(c) for c in K)+(w,)].astype(float); h=.5/(n-1); lo,hi=(k-.5-MARGE)*h,(k+.5+MARGE)*h; T=[]
    for s in m['subMeshes']:
        q=s['indices']['position']; assert all(v['offset']==q['offset'] for v in s['indices'].values())
        I=np.frombuffer(B,'<u4',q['count']//4,q['offset']).reshape(-1,3); _,g=np.unique(np.round(X[:,:3]*1e4),axis=0,return_inverse=True); g=g.reshape(-1)[I]; e=np.arange(g.max()+1)
        while True:      # morceaux d'un seul tenant : échelle, câbles et boîtiers vont entiers dans une tranche, sans doublure ; seules les enveloppes, larges de plus de 1,2 m, sont coupées
            f=e.copy(); np.minimum.at(f,g.ravel(),np.repeat(e[g].min(1),3)); f=f[f]
            if (f==e).all(): break
            e=f
        for c_ in np.unique(e[g[:,0]]):
            G_=X[I[e[g[:,0]]==c_]]
            if np.ptp(G_[...,1])<1.2:
                if int(np.floor(G_[...,-1].mean()/h+.5))==k: T+=[tuple(t) for t in G_]
                continue
            T+=[u for t in G_ for u in coupe(list(t),lo,hi)]
    if not T: return False
    T=np.array(T); T=T[np.linalg.norm(np.cross(T[:,1,:3]-T[:,0,:3],T[:,2,:3]-T[:,0,:3]),axis=1)>1e-9]
    if not len(T): return False
    V=T.reshape(-1,X.shape[1])[:,:-1]; V[:,3:6]/=np.linalg.norm(V[:,3:6],axis=1)[:,None]; V[:,8:11]/=np.maximum(np.linalg.norm(V[:,8:11],axis=1),1e-9)[:,None]; V[:,11]=np.where(V[:,11]<0,-1,1)
    _,i,j=np.unique(V.round(6),axis=0,return_index=True,return_inverse=True); V=V[i].astype('<f4'); o=0; va={}; D_=b''
    for c,(p,q) in zip(K,((0,3),(3,6),(6,8),(8,12))): z=V[:,p:q].tobytes(); va[c]=dict(count=len(z),numComp=q-p,offset=o); o+=len(z); D_+=z
    z=j.reshape(-1).astype('<u4').tobytes(); ecrit(b,dict(subMeshes=[dict(indices={c:dict(count=len(z),offset=o) for c in K})],vertexAttr=va)); b.with_name(b.name+'.blob').write_bytes(D_+z); return True
def exporte(f):
    m=f'kalemillion_alstom_{f}'; A=D/'tf3/kalemillion_alstom_mr'; S=A/'content/vehicle/train'/f; P=f'vehicle/train/{m}'; OUT=D/'tf2/kalemillion_alstom_mr_1'; R=OUT/'res'      # un seul mod, chemins inchangés : les rames déjà achetées restent valables
    if f=='mr' and OUT.exists(): shutil.rmtree(OUT)
    mats,mailles,anis,texs=set(),set(),set(),set()
    def tex(x):
        if x.startswith('tex/'): texs.add(x[4:]); return f'models/{P}/{x[4:]}'
        assert x.startswith('::/vehicle/shared/mat/tex/'),x; return 'models/vehicle/'+x.split('/')[-1]
    def matiere(n):
        t=lit(S/f'mat/{n}.mtl'); p=t['params']; ty=t['type']; sam={k:v['fileName'] for q in p.values() for k,v in (q.get('fragmentSamplers') or {}).items()}; pr=lambda k: p[k]['fragmentProperties'][0]
        sm=lambda k,rg=False: dict(fileName=tex(sam[k]),**(dict(redGreen=True) if rg else {}),type='TWOD',wrapS='REPEAT',wrapT='REPEAT')
        if ty=='EMISSIVE':
            q=dict(emissive_scale=dict(emissiveScale=EMI.get(n) or [v*12 for v in pr('emissive_scale')['emissiveScale']]),fade_out_range=COM['fade_out_range'],map_emissive=dict(fileName=tex(sam['emissiveTex']),type='TWOD'),polygon_offset=dict(factor=-1,forceDepthWrite=False,units=-1),two_sided=COM['two_sided'])
        else:
            if ty.startswith('SKINNING'): ty='PHYSICAL_NRML_MAP'; sam.setdefault('normalTex','tex/plat.dds')
            q=dict(COM,map_metal_gloss_ao=sm('metalGlossAoTex'),map_normal=sm('normalTex',True))
            if 'polygon_offset' in p: o=pr('polygon_offset'); q['polygon_offset']=dict(factor=o['factor'],forceDepthWrite=False,units=o['units'])
            if ty=='PHYS_TRANSPARENT_NRML_MAP':
                q.update(alpha_scale=dict(alphaScale=1),alpha_test=dict(a2CThreshold=.9,alphaThreshold=.5,cutout=True,disableDepthAndNormalWrite=False,sorted=False) if pr('alpha_test')['cutout'] and n!='marques' else dict(a2CThreshold=0,alphaThreshold=0,cutout=False,disableDepthAndNormalWrite=True,sorted=True),map_albedo_opacity=sm('albedoOpacityTex'))
            else: q['map_albedo']=sm('albedoTex')
            if n in CLAIR: q['albedo_scale']=dict(albedoScale=[CLAIR[n]]*3)
            if ty=='PHYSICAL_NRML_MAP_CBLEND_DIRT':
                d=pr('dirt_rust'); q.update(color_blend=dict(albedoScales=[pr('color_blend')['albedoScales'][0]],colors=[[0,0,0]]),dirt_rust=dict(age=0,**{k:d[k] for k in ('dirtColor','dirtOpacity','dirtScale','rustColor','rustOpacity','rustScale')}),
                    map_cblend_dirt_rust=sm('cblendDirtRustTex'),map_dirt=sm('dirtTex'),map_dirt_normal=sm('dirtNormalTex',True),map_rust=sm('rustTex'),map_rust_normal=sm('rustNormalTex',True))
            else: assert ty in ('PHYSICAL_NRML_MAP','PHYS_TRANSPARENT_NRML_MAP'),ty
        ecrit(R/f'models/material/{P}/{n}.mtl',dict(__version='',order=0,params=q,type=ty))
    def mat(l): l=[x[4:-4] for x in l]; mats.update(l); return [f'{P}/{x}.mtl' for x in l]
    def noeud(n):
        if n['name'].endswith('_nuit') or n['name']=='fenetres' or 'skin' in n: return None
        d=dict(name=n['name'],transf=n['transf'])
        if n.get('mesh'): mailles.add(n['mesh'][4:]); d['mesh']=f"{P}/{n['mesh'][4:]}"; d['materials']=mat(n['materials'])
        a={e:dict(type='FILE_REF',params=dict(id=P+v['params']['id'][3:])) for e,v in (n.get('animations') or {}).items() if e in STD}
        if a: d['animations']=a; anis.update(v['params']['id'].split('/')[-1] for v in a.values())
        c=[x for x in map(noeud,n.get('children') or []) if x]
        if c: d['children']=c
        return d
    def plat(n): return [n]+[x for c in n.get('children',[]) for x in plat(c)]
    def modele(v):
        o=lit(S/f'{v}.mdl'); m_=o['metadata']; lods,cfg=[],[]; rv=m_['railVehicle']['config']
        for i,l in enumerate(o['lods']):
            r=noeud(l['node']); T_=[]; bog=rv['fakeBogies'][min(i,len(rv['fakeBogies'])-1)]
            for bout in ('ar','av'):      # tranches du soufflet et du passage, réunies par place
                sk=[n for n in plat(l['node']) if 'skin' in n and n['name'].endswith('_'+bout)]
                if not sk: continue
                moi,lui=([b['position'] for b in bog if b['group'].startswith(g) or b['group'].endswith('_'+g) and b['group'].startswith(sk[0]['name'])] for g in ('voiture','voisine')); assert len(moi)==2 and len(lui)==2,(moi,lui)
                for k in range(NT[i]):
                    w=.5*k/(NT[i]-1); c=[]
                    for n in sk:
                        x=f"{n['skin'][4:-4]}_t{k}.msh"
                        if tranche(S/n['skin'],R/f'models/mesh/{P}/{x}',k,NT[i]): c.append(dict(name=f"{n['name']}_{k}",transf=n['transf'],mesh=f'{P}/{x}',materials=mat(n['skinMaterials'])))
                    if not c: continue
                    if k: T_.append((f'joint_{bout}_{k}',appuis(moi,lui,w))); r['children'].append(dict(name=f'joint_{bout}_{k}',transf=n['transf'],children=c))
                    else: r['children']+=c      # première tranche : fixée à la voiture
            N=plat(r); nm=[n['name'] for n in N]; assert len(set(nm))==len(nm),nm; c={k:[] for k in VIDE}
            if 'feux_blancs' in nm: c['frontForwardParts']=[nm.index('feux_blancs')]; c['backBackwardParts']=[nm.index('feux_rouges')]      # numéro du nœud, en profondeur, racine = 0
            c['axles']=sorted({n['mesh'] for n in N if '/essieu' in n.get('mesh','')}); fb=[]
            fb+=[dict(group=0,offset=0,position=b['position'],upright=False) for b in bog if b['group'].startswith('voiture')]      # toute la voiture
            fb+=[dict(group=nm.index(g),offset=o,position=p,upright=False) for g,q in T_ for p,o in q]
            c['fakeBogies']=fb; lods.append(dict(node=r,static=False,visibleFrom=l['visibleFrom'],visibleTo=l['visibleTo'])); cfg.append(c)
            if i==0: ref=nm
        lv,tv=m_['landVehicle'],m_['transportVehicle']; mot=[{k:e[k] for k in ('power','tractiveEffort','type')} for e in lv.get('engines') or []]; gr=lambda g: ref.index(g) if g in ref else 0
        jeu=m_['soundConfig']['soundSet']['name'].split('/')[-1][:-4]; ex=m_['extent']
        ecrit(R/f'models/model/{P}/{v}.mdl',dict(boundingInfo=dict(bbMin=ex['bbMin'],bbMax=ex['bbMax']),collider=dict(type='BOX',params=o['collider']['params'],transf=o['collider']['transf']),lods=lods,metadata=dict(
            availability=m_['availability'],cost=dict(price=-1,priceScale=1),description=dict(name=m_['description']['name'],description=Cle(m_['description']['description'])),emission=dict(idleEmission=-1,powerEmission=-1,speedEmission=-1),labelList=dict(labels=[]),
            cameraConfig=dict(positions=[dict(group=0,transf=c['transf'],fov=c['fov']) for c in m_['cameraConfig']['positions']]),maintenance=dict(lifespan=36525,runningCostScale=1,runningCosts=-1),
            railVehicle=dict(blinkInterval=500,configs=cfg,engines=mot,soundSet=dict(horn='',name=f'{m}_{jeu}'),topSpeed=lv['topSpeed'],weight=lv['weightEmpty']/1000),
            seatProvider=dict(crewModels=[],drivingLicense='RAIL',seats=[dict(animation=s['animation'],crew=False,forward=True,group=gr(s['group']),transf=s['transf']) for s in m_['seatProvider']['seats']]),
            transportVehicle=dict(carrier='RAIL',compartmentsList=[dict(loadConfigs=[dict(cargoEntries=[dict(capacity=c['loadConfigs'][0]['cargoEntry']['capacity'],seats=[],type='PASSENGERS')],toHide=[])]) for c in tv['compartments']],groupFileName='',loadSpeed=tv['loadSpeed'],multipleUnitOnly=True,reversible=True),versioning=dict(__version='_v09')),version=1))
    V=sorted(p.stem for p in S.glob('*.mdl'))
    for v in V: modele(v)
    for n in sorted(mats): matiere(n)
    for x in mailles: [copie(S/f'msh/{x}{e}',R/f'models/mesh/{P}/{x}{e}') for e in ('','.blob')]
    for x in anis: copie(S/f'ani/{x}',R/f'models/animation/{P}/{x}')
    for x in texs: copie(S/f'mat/tex/{x}',R/f'textures/models/{P}/{x}')
    for p in S.glob('*.mu.lua'):
        u=lit(p); g=u.get('groupFileName')
        ecrit(R/f"config/multiple_unit/{m}_{p.name[:-7]}.lua",dict(vehicles=[dict(name=f"{P}/{x['name']}",forward=x['forward']) for x in u['vehicles']],name=u['name'],desc=Cle(u['desc']),**(dict(groupFileName=f"vehicle/train/kalemillion_alstom_{g.split('/')[-2]}/{g.split('/')[-1]}") if g else {})))
    for v in V:
        for a,d in (('icon_small','models_small'),('icon20','models_20')):
            for s in ('','_cblend'): copie(S/f'icons/{v}_{a}{s}@2x.tga',R/f'textures/ui/{d}/{P}/{v}{s}@2x.tga')
    for p in (S/'sound').glob('*.snd.lua'):      # mêmes réglages que TF3 ; l'essieu de référence est en tonnes, et l'entrée des portes n'a qu'un nom
        t=p.read_text(encoding='utf8'); reg='\n'.join(re.findall(r'^local [A-Z_]+ = .*$',t,re.M)); corps=t[t.index('function data()'):]
        for a,b in ((r'"gpe/',f'"{P}/'),('10.0 * 1000.0','10.0'),(', PORTES_LECTURE, { "railVehicle", "gameSpeedUp" }',''),('soundsetutil.addEventParam01(','portes(')): assert a in corps,(p.name,a); corps=corps.replace(a,b)
        q=R/f'config/sound_set/{m}_{p.name[:-8]}.lua'; q.parent.mkdir(parents=True,exist_ok=True); q.write_text(SON+'\n'+reg+'\n\n'+corps,encoding='utf8',newline='\n')
        for w in set(re.findall(r'"gpe/([^"]+\.wav)"',t)): copie(S/f'sound/gpe/{w}',R/f'audio/effects/{P}/{w}')
    [shutil.copy2(PUB/n,OUT/n) for n in ('mod.lua','strings.lua','image_00.tga','modio_preview.jpg','modio_fileid.txt')]      # fiche, textes et images en ligne, retouchés par l'auteur
    print(OUT.name,len(V),'modèles',len(mailles),'mailles',len(anis),'animations',len(mats),'matières',len(texs),'textures',sum(x.stat().st_size for x in OUT.rglob('*') if x.is_file())//2**20,'Mo')
for f in ('mr','mrv'): exporte(f)
