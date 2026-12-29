"""Écrit la configuration préliminaire Transport Fever 3 depuis geometrie.py. Les .msh restent à produire : rien ici n'a été chargé dans le jeu."""
import json, os, math
import geometrie as G, formes as F, amenagement_mr as A, amenagement_mrv as AV
D=os.path.join(G.RACINE,'archives','mod_preliminaire','grand_paris_express_1')
# valeurs de jeu : (capacité, masse à vide kg, charge max kg, moteurs [(kW, kN)], années, vitesse m/s)
JEU={'gpe_mr/mr_extremite':dict(f='MR6',t='E',cap=167,vide=33400,charge=16700,mot=(600,60),an=2027,v=30.556),
     'gpe_mr/mr_motrice':dict(f='MR6',t='I',cap=167,vide=33400,charge=16700,mot=(600,60),an=2027,v=30.556),
     'gpe_mr/mr_remorque':dict(f='MR6',t='I',cap=166,vide=33200,charge=16600,mot=None,an=2027,v=30.556),
     'gpe_mrv/mrv_extremite':dict(f='MRV',t='E',cap=117,vide=26000,charge=8190,mot=(650,64),an=2027,v=27.778),
     'gpe_mrv/mrv_remorque':dict(f='MRV',t='I',cap=116,vide=26000,charge=8120,mot=None,an=2027,v=27.778)}
RAMES={'gpe_mr/mr3v':[('mr_extremite',1),('mr_remorque',1),('mr_extremite',0)],
       'gpe_mr/mr6v':[('mr_extremite',1),('mr_remorque',1),('mr_motrice',1),('mr_motrice',0),('mr_remorque',0),('mr_extremite',0)],
       'gpe_mrv/mrv':[('mrv_extremite',1),('mrv_remorque',1),('mrv_extremite',0)]}
K4500,GAIN=[1,.97,.93],.963      # 4 500 K (S034 p. 33 à 38) tels que l'œil les voit, blanc neutre à peine chaud, même teinte que le MP14. La couleur brute du corps noir, [1, .727, .502], sortait jaune : le jeu affiche sur un blanc à 6 500 K sans adaptation (retour de l'utilisateur, 29/12/2026). Le gain garde les lux de la teinte de départ [1, .93, .82] ; pas pour la rampe du capot, qui serait brûlé
LIGNE,RAMPE=(9.20,-.41,.515,1.40),(3.6,1.3,7.40)      # MRV de tête : ligne principale (longueur, x, y, force), rampe au-dessus du pare-brise (longueur, force, x)
OUVRE,AVERTIT,FERME=2800,1000,3050      # portes, en ms : ouverture ; signal seul avant la fermeture ; fermeture, durée mesurée sur l'enregistrement V011. sons_mod.py coupe les sons sur ces durées
class L(str): pass                                   # expression Lua brute
def lua(v,n=0):
    t='\t'*n
    if isinstance(v,L): return str(v)
    if isinstance(v,bool): return 'true' if v else 'false'
    if isinstance(v,str): return json.dumps(v,ensure_ascii=False)
    if isinstance(v,int): return str(v)
    if isinstance(v,(int,float)): return f'{v:.6g}' if v else '0'
    if isinstance(v,dict): return '{\n'+''.join(f'{t}\t{k} = {lua(x,n+1)},\n' for k,x in v.items())+t+'}' if v else '{ }'
    if all(isinstance(x,(int,float,str)) for x in v): return '{ '+' '.join(lua(x)+',' for x in v)+' }'
    return '{\n'+''.join(f'{t}\t{lua(x,n+1)},\n' for x in v)+t+'}'
def ecrire(rel,txt): p=os.path.join(D,rel); os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'w',encoding='utf8',newline='\n').write(txt)
def data(v,com=''): return (f'-- {com}\n' if com else '')+'function data()\nreturn '+lua(v)+'\nend\n'
def tr(x=0,y=0,z=0,a=0): c,s=math.cos(math.radians(a)),math.sin(math.radians(a)); return [round(c,6),round(s,6),0,0,round(-s,6)+0.0,round(c,6),0,0,0,0,1,0,round(x,4),round(y,4),round(z,4),1]
ref=lambda i:dict(type='FILE_REF',params=dict(id=i))
def noeud(nom,mesh=None,mats=None,pos=(0,0,0),enf=None,ani=None,a=0):
    d={}
    if ani: d['animations']=ani
    if enf: d['children']=enf
    if mesh: d['materials']=mats; d['mesh']=mesh
    d['name']=nom; d['transf']=tr(*pos,a); return d
def modele(cle):
    j=JEU[cle]; dos,nom=cle.split('/'); g=G.voiture(j['f'],j['t']); mr=j['f']=='MR6'; h=g['largeur']/2; pl=g['plancher']; q=g['intercirc']/2; ar=g['arr']-q; av=g['nez'] or g['av']+q
    M=lambda *k:[f'mat/{dos}_{x}.mtl' for x in k]; E='::/vehicle/train/emissive/'; msh=lambda n,l=0:f'msh/{nom}/{n}_lod{l}.msh'; r=g['roue']/2
    enf=[noeud('caisse',msh('caisse'),M('ext')),noeud('amenagement',msh('amenagement'),M('int')),noeud('sieges',msh('sieges'),M('int')),noeud('toiture',msh('toiture'),M('ext')),noeud('coffres',msh('coffres'),M('ext')),noeud('demi_soufflet_ar',msh('demi_soufflet_ar'),M('soufflet'))]
    if not g['nez']: enf.append(noeud('demi_soufflet_av',msh('demi_soufflet_av'),M('soufflet')))
    if mr and j['mot']: enf.append(noeud('pantographe',msh('pantographe_leve'),M('ext')))
    axes=[]
    for i,b in enumerate(g['bogies'],1):
        k=[]
        for m,x in ((1,'a'),(-1,'b')): n=f'bogie{i}_axe_{x}'; axes.append(n); k.append(noeud(n,f'msh/{dos}_essieu_lod0.msh',M('ext'),(m*g['empattement']/2,0,r)))
        enf.append(noeud(f'bogie{i}',f'msh/{dos}_bogie_{"moteur" if j["mot"] else "porteur"}_lod0.msh',M('ext'),(b,0,0),k))
    for i,p in enumerate(g['portes'],1):
        for s,c in ((1,'left'),(-1,'right')):
            for m,x in ((1,'av'),(-1,'ar')):
                an={e:ref(f'ani/{"open" if e.startswith("open") else "close"}_{c}_{x}.ani') for e in (f'open_doors_{c}',f'close_doors_{c}','open_all_doors','close_all_doors')}
                enf.append(noeud(f'porte{i}_{c}_{x}',f'msh/{dos}_vantail_{c}_{x}_lod0.msh',M('ext','int'),(p+m*g['vantaux']/4,s*h,0),[noeud(f'porte{i}_{c}_{x}_vitre',f'msh/{dos}_vantail_vitre_{c}_{x}_lod0.msh',M('vitre'))],an))
    feux=[]
    if g['nez']:
        enf+=[noeud('nez',msh('nez'),M('ext')),noeud('masque',msh('masque'),M('ext')),noeud('attelage',msh('attelage'),M('ext'))]
        for n,mesh,k in (('feux_blancs_avant','led_avant','front_forward_parts'),('feux_rouges_avant','led_arriere','back_backward_parts')):
            enf.append(noeud(n,msh(mesh),[E+'train_all_lights.mtl'],ani={f'{k}_{o}':ref(f'::/vehicle/shared/ani/{k}_{o}.ani') for o in ('on','off')}))
        c,s=math.cos(math.radians(10)),math.sin(math.radians(10))
        for y in (-.8,.8): feux.append(dict(type='SPOT',mode='LIGHT',meshId='feux_blancs_avant',lightId='',mask=0,invertMask=True,color=[.9,.92,1],strength=3,radius=25,angleMin=5,angleMax=25,visibleFrom=-1,visibleTo=400,fadeOutStart=250,transf=[c,0,-s,0,0,1,0,0,s,0,c,0,g['nez']+.05,y,1.7,1])); feux.append(dict(type='SPOT',mode='LIGHT',meshId='feux_rouges_avant',lightId='',mask=0,invertMask=True,color=[1,.08,.05],strength=1,radius=5,angleMin=0,angleMax=35,visibleFrom=-1,visibleTo=200,fadeOutStart=120,transf=[c,0,-s,0,0,1,0,0,s,0,c,0,g['nez']+.05,y,1.7,1]))      # réglages des trains du jeu (BR 185, ETR 450, TGV Duplex) : les phares éclairent la voie, pas l'anneau
    # lumière de salle, charte IDFM (S034 p. 32 à 38) : 150 lux à 80 cm du sol, homogène, intercirculations comprises ; 150 lux = 1,5 dans la formule du jeu, comme le MI20 et les trains récents du jeu.
    # Deux lignes sur les bandeaux LED, réglées sur la rame entière, puis une ligne basse de chaque côté pour les seuils (75 lux) et le dessous des sièges (15 lux), vue de près seulement
    lg,x0,yb,fo=(10.42,-.60,.589,1.44) if mr and g['nez'] else (11.02,0,.589,1.44) if mr else LIGNE if g['nez'] else (9.41,0,.515,1.40)
    # voiture de tête : ligne arrêtée 1,20 m plus tôt vers le nez, sinon le reflet des lampes brûle le capot, et courte rampe en travers au-dessus du pare-brise pour l'éclairer également (révision 7)
    ligne=lambda x,y,z,lo,st,r,vt:dict(type='CYLINDRICAL',mode='LIGHT',meshId='amenagement',lightId='',mask=32,invertMask=False,backFaceLit=True,color=K4500,strength=round(st*(1 if r==3.2 else GAIN),3),radius=r,length=lo,angleMin=9,angleMax=179,visibleFrom=-1,visibleTo=vt,fadeOutStart=vt*3//5,transf=[1,0,0,0,0,0,-1,0,0,1,0,0,x,y,z,1])
    for y in (1,-1): feux+=[ligne(x0,y*yb,3.225,lg,fo,4,200),ligne(0,y*(h-.28),pl+.40,round(max(abs(p) for p in g['portes'])+.9+1.1,2),.42,1.1,60)]
    if g['nez']: lo_,st_,x_=(3.8,1.3,8.3) if mr else RAMPE; feux.append(dict(ligne(0,0,0,lo_,st_,3.2,200),transf=[0,1,0,0,0,0,-1,0,-1,0,0,0,x_,0,3.1,1]))
    for x in [g['arr']-g['intercirc']/2]+([] if g['nez'] else [g['av']+g['intercirc']/2]): feux.append(dict(ligne(x,0,3.0,2.4,.5,2.4,100)))      # intercirculation : 147 lux à 80 cm du sol avec la lampe de la voiture voisine (150 demandés, S034 p. 36)
    enf+=[noeud('vitres',msh('baies'),M('vitre'))]+([noeud('pare_brise',msh('pare_brise'),M('vitre'))] if g['nez'] else [])
    zt=g['z']['cvc']; lon=(av-ar)/2; mil=(av+ar)/2
    racine=lambda e:noeud('RootNode',enf=e)
    lods=[dict(node=racine(enf),visibleFrom=0,visibleTo=100),dict(node=racine([noeud('lod1',msh('voiture',1),M('ext'))]),visibleFrom=100,visibleTo=400),dict(node=racine([noeud('lod2',msh('voiture',2),M('ext'))]),visibleFrom=400,visibleTo=1600)]
    appui=lambda n:[dict(group=n,offset=0,position=b) for b in g['bogies']]
    dessous=.20 if mr else .22
    ent=[dict(path=[[p,s*3,pl],[p,0,pl]]) for p in g['portes'] for s in (1,-1)]
    am=A if mr else AV; k_=dict(mr_extremite='E',mr_remorque='R',mr_motrice='M',mrv_extremite='E',mrv_remorque='R')[nom]; sieges=[dict(animation='sitting',group='caisse',transf=tr(x,y,am.Z_SIEGE,a)) for x,y,a,c_,t_ in am.places(k_)]
    modes=["ELECTRIC_TRAIN"]                             # décision de l'utilisateur du 27/12/2026 : électrique seulement, MRV comprise
    md=dict(availability=dict(yearFrom=j['an'],yearTo=0),cost=dict(price=-1),description=dict(name=L(f'_("{nom}_name")'),description=L(f'_("{nom}_desc")')),
      emissions=dict(noise=dict(score=35),pollution=dict(score=0)),extent=dict(bbMin=[ar,-h,0],bbMax=[av,h,zt]),
      landVehicle=dict(brakeDeceleration=2.5,curveSpeedScale=1,engines=[dict(type='ELECTRIC',power=j['mot'][0],tractiveEffort=j['mot'][1])] if j['mot'] else [],friction=.02,topSpeed=j['v'],weightEmpty=j['vide'],weightMaxPayload=j['charge']),
      lightSourceList=dict(lights=feux),maintenance=dict(lifespan=14600,runningCosts=-1),
      railVehicle=dict(config=dict(axles=axes,fakeBogies=[[],appui('lod1'),appui('lod2')])),
      seatProvider=dict(crewModels=[],drivingLicense='RAIL',seats=sieges),
      soundConfig=dict(soundSet=dict(name='::/vehicle/train/shared/sound/train_electric_modern.snd' if j['mot'] else '::/vehicle/waggon/shared/sound/waggon_modern.snd')),
      transformatorConfig=dict(skipFromLod=2,transformator=dict(name='::/vehicle/train/shared/default_train.trf')),
      transportVehicle=dict(carrier='RAIL',comfortFactor=.5,compartments=[dict(loadConfigs=[dict(cargoEntry=dict(capacity=j['cap'],cargoTypeSet=dict(cargoClassesIncluded=['PASSENGERS'],cargoClassesExcluded=[],cargoTypesIncluded=[],cargoTypesExcluded=[]),loadIndicator='',seats=[]),toHide=[])])],
        departureDelay=AVERTIT+FERME+50,engineTransportModes=modes,entrances=ent,filterTags=[],loadSpeed=6,multipleUnitOnly=True,reversible=True,transportModes=['TRAIN','ELECTRIC_TRAIN']))
    if g['nez']: md['cameraConfig']=dict(positions=[dict(group='caisse',fov=70,transf=tr(g['nez']+.1,0,pl+1.5))])
    return dict(boundingInfo=dict(bbMin=[ar-.5,-h-.2,-.1],bbMax=[av+.5,h+.2,6.3]),collider=dict(type='BOX',params=dict(halfExtents=[lon,h,(zt-dessous)/2]),transf=tr(mil,0,(zt+dessous)/2)),lods=lods,metadata=md,version=2)
def genere():
    noms={'mr3v_name':('MR3V – Grand Paris Express, lignes 16 et 17','MR3V – Grand Paris Express, lines 16 and 17'),'mr6v_name':('MR6V – Grand Paris Express, ligne 15','MR6V – Grand Paris Express, line 15'),'mrv_name':('MRV – Grand Paris Express, ligne 18','MRV – Grand Paris Express, line 18'),
     'mr3v_desc':('Rame automatique de 3 voitures : 54 m, 500 voyageurs, 110 km/h, caténaire 1 500 V.','Driverless 3-car train: 54 m, 500 passengers, 110 km/h, 1,500 V overhead line.'),'mr6v_desc':('Rame automatique de 6 voitures : 108 m, 1 000 voyageurs, 110 km/h, caténaire 1 500 V.','Driverless 6-car train: 108 m, 1,000 passengers, 110 km/h, 1,500 V overhead line.'),'mrv_desc':('Rame automatique de 3 voitures : 47 m, 350 voyageurs, 100 km/h, troisième rail 1 500 V.','Driverless 3-car train: 47 m, 350 passengers, 100 km/h, 1,500 V third rail.')}
    for k,(a,b) in {'mr_extremite':('MR3V/MR6V : motrice d’extrémité','MR3V/MR6V end motor car'),'mr_motrice':('MR6V : motrice intermédiaire','MR6V intermediate motor car'),'mr_remorque':('MR3V/MR6V : remorque','MR3V/MR6V trailer'),'mrv_extremite':('MRV : motrice d’extrémité','MRV end motor car'),'mrv_remorque':('MRV : remorque','MRV trailer')}.items(): noms[k+'_name']=(a,b); noms[k+'_desc']=('Vendue seulement en rame complète.','Sold only as a full set.')
    com='PRELIMINAIRE : jamais charge en jeu, maillages .msh et textures a produire. Genere par config_tf3.py'
    for k in JEU: ecrire(f'content/vehicle/train/{k}.mdl',data(modele(k),com))
    for k,v in RAMES.items(): n=k.split('/')[1]; ecrire(f'content/vehicle/train/{k}.mu.lua',data(dict(vehicles=[dict(name=a+'.mdl',forward=bool(s)) for a,s in v],name=L(f'_("{n}_name")'),desc=L(f'_("{n}_desc")'),filterTags=['default']),com))
    for d in ('gpe_mr','gpe_mrv'):
        for c,s in (('left',1),('right',-1)):
            for x,m in (('av',1),('ar',-1)):
                T=list(range(0,OUVRE+1,200)); o=[]
                for t in T: a=min(t/400,1); b=max(0,min((t-400)/(OUVRE-400),1)); b=b*b*(3-2*b); o.append(tr(m*.83*b,s*.07*a,0))
                F=[0]+[AVERTIT+round(t*FERME/OUVRE) for t in T]; f=[o[-1]]+o[::-1]      # portes tenues ouvertes pendant le début du signal
                ecrire(f'content/vehicle/train/{d}/ani/open_{c}_{x}.ani',data(dict(times=T,transfs=o),com)); ecrire(f'content/vehicle/train/{d}/ani/close_{c}_{x}.ani',data(dict(times=F,transfs=f),com))
    vide=dict(fileName='')
    ecrire('mod.json',json.dumps(dict(modId='grand_paris_express',revision=1,cosmetic=False,visible=True,severityAdd='None',severityRemove='Warning',dependencies=None,incompatibilities=None,options=None,params=None,preRunScript=vide,runScript=vide,postRunScript=vide),indent=4))
    ecrire('_metadata/modinfo.json',json.dumps(dict(name='Grand Paris Express: MR3V, MR6V, MRV',summary='Configuration préliminaire, sans maillages.',description='Configuration préliminaire issue du dossier de référence. Sans maillages ni textures : ne pas publier.',authors=[dict(name='À COMPLÉTER',role='CREATOR')],tags=['Vehicle','Train'],url=''),indent=4,ensure_ascii=False))
    ecrire('strings.json',json.dumps({'fr':{k:v[0] for k,v in noms.items()},'en':{k:v[1] for k,v in noms.items()}},indent=4,ensure_ascii=False))
    return noms
def controle():
    import lupa, glob
    R=lupa.LuaRuntime(); n=0; msgs=[]; noms=json.load(open(os.path.join(D,'strings.json'),encoding='utf8'))['fr']; msh=set(); bilan={}
    for p in glob.glob(D+'/**/*',recursive=True):
        if not p.endswith(('.mdl','.lua','.ani')): continue
        R.execute('_=function(x) assert(type(x)=="string"); K=K or {}; K[x]=true; return x end'); R.execute(open(p,encoding='utf8').read()); d=R.globals().data(); n+=1
        if p.endswith('.mdl'):
            nm=[]; 
            def par(x):
                nm.append(x.name)
                if x.mesh: msh.add(os.path.relpath(p,D).replace('\\','/').rsplit('/',1)[0]+'/'+x.mesh)
                if x.animations:
                    for k in x.animations: 
                        i=x.animations[k].params.id
                        if not i.startswith('::') and not os.path.exists(os.path.join(os.path.dirname(p),i)): msgs.append(f'{p}: animation absente {i}')
                if x.children: [par(x.children[i]) for i in range(1,len(x.children)+1)]
            [par(d.lods[i].node) for i in (1,2,3)]; m=d.metadata
            for i in range(1,5):
                if m.railVehicle.config.axles[i] not in nm: msgs.append(f'{p}: essieu {i}')
            for i in range(1,len(m.lightSourceList.lights)+1):
                if m.lightSourceList.lights[i].meshId not in nm: msgs.append(f'{p}: meshId')
            tv=m.transportVehicle; e=m.extent; mo=m.landVehicle.engines; bilan[os.path.basename(p)[:-4]]=dict(L=e.bbMax[1]-e.bbMin[1],cap=tv.compartments[1].loadConfigs[1].cargoEntry.capacity,vide=m.landVehicle.weightEmpty,charge=m.landVehicle.weightMaxPayload,kW=mo[1].power if len(mo) else 0,kN=mo[1].tractiveEffort if len(mo) else 0)
    tot={}
    for k,v in RAMES.items(): tot[k.split('/')[1]]={c:round(sum(bilan[a][c] for a,_ in v),2) for c in ('L','cap','vide','charge','kW','kN')}
    man=[k for k in R.eval('K') if k not in noms]; msgs+=[f'texte absent {k}' for k in man]
    for f in ('mod.json','_metadata/modinfo.json'): json.load(open(os.path.join(D,f),encoding='utf8'))
    return n,sorted(msh),tot,msgs
if __name__=='__main__':
    genere(); n,msh,tot,msgs=controle(); print(n,'fichiers Lua lus ;',len(msh),'maillages attendus ; erreurs :',msgs); [print(k,v) for k,v in tot.items()]
    json.dump(dict(fichiers_lua=n,totaux=tot,erreurs=msgs,maillages_attendus=msh),open(os.path.join(G.RACINE,'controle','controle_config_tf3.json'),'w',encoding='utf8'),indent=1,ensure_ascii=False)
