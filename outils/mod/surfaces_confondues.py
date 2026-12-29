"""Surfaces confondues du mod fini, qui scintilleraient en jeu. Recherche de Trains/Metros/MP14/outils/jeu/conflits.py, appliquée aux voitures GPE.
1. python surfaces_confondues.py lire MOD scene.json      (python avec lupa)
2. <Trains>/.venv-mailles python surfaces_confondues.py chercher MOD scene.json rapport.json"""
import sys, os, json, glob, pathlib
quoi,MOD,SCN=sys.argv[1:4]
if quoi=='lire':
    import lupa
    def lua(p):
        R=lupa.LuaRuntime(unpack_returned_tuples=True); R.execute('_=function(x) return x end'); R.execute(open(p,encoding='utf8').read())
        def py(x):
            if lupa.lua_type(x)!='table': return x
            k=list(x.keys()); return [py(x[i]) for i in range(1,len(k)+1)] if k and k[0]==1 else {a:py(x[a]) for a in k}
        return py(R.globals().data())
    def net(n):
        if n.get('skin'): n['mesh'],n['materials']=n['skin'],n['skinMaterials']
        n['name']=n.get('name') or os.path.basename(n.get('mesh') or '?'); n.setdefault('transf',[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1]); n['children']=[net(c) for c in (n.get('children') or [])]; return n
    S={}
    for p in glob.glob(MOD+'/content/vehicle/train/*/*.mdl'):
        if 'metropolis' in p: continue      # fiche de menu, copie de mr_extremite
        d,f=os.path.split(p); S[os.path.basename(d)+'/'+f[:-4]]=dict(lods=[[net(l['node'])] for l in lua(p)['lods']])
    json.dump(dict(voitures=S),open(SCN,'w')); print({k:len(v['lods']) for k,v in S.items()}); sys.exit()
sys.path.insert(0,os.path.join(os.environ.get('TRAINS',os.path.expanduser('~/Code/Transport_Fever/Trains')),'Metros/MP14/outils/jeu'))
import conflits as C, monde
SC=json.load(open(SCN)); R={}; graves=0
for v in SC['voitures']:
    m=C.Mod(MOD); m.D=pathlib.Path(MOD)/'content/vehicle/train'/v.split('/')[0]; R[v]=[]
    for l in range(3):
        W=monde.monte(m,SC,v,l,0,('feux_rouges','feux_blancs') if l else ('feux_rouges',)); q=C.surfaces(m,W,.012 if l<2 else .03); [x.update(niveau=l) for x in q]; R[v]+=q; g=[x for x in q if x['ecart_mm']<1.4 and x['aire_cm2']*x['contraste']>(2500,15000,60000)[l]]; graves+=len(g); print(v,'niveau',l,len(W.T),'triangles',len(q),'cas',len(g),'graves')
        for x in g[:14]: print('   ','/'.join(x['pieces']),x['centre'],x['taille'],'n',x['normale'],x['ecart_mm'],'mm',x['aire_cm2'],'cm2',x['couleurs'])
json.dump(R,open(sys.argv[4],'w'),indent=0); print('GRAVES',graves)
