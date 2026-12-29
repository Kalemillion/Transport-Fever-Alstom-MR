"""Modèle 3D des trois rames, pour d'autres logiciels, à partir du mod construit (jeu/tf3) : python export_3d.py [SORTIE]
Écrit dans modele_3d : un .glb par rame et par voiture, un fichier Blender, des aperçus. Python avec lupa, numpy et pillow ; BLENDER : chemin de Blender 5.3.
Niveau le plus fin, portes fermées, soufflets droits. Laissés de côté : animations, usure, recoloration, sons, niveaux éloignés."""
import glob,io,json,os,subprocess,sys,hashlib
import numpy as np
from PIL import Image
from lupa import LuaRuntime,lua_type
H=os.path.dirname(os.path.abspath(__file__)); R=os.path.dirname(os.path.dirname(H)); C=R+'/jeu/tf3/kalemillion_alstom_mr/content/vehicle/train/'; OUT=os.path.abspath(sys.argv[1] if len(sys.argv)>1 else R+'/modele_3d'); T=OUT+'/_temp'
B=os.environ.get('BLENDER','C:/Program Files/Blender Foundation/Blender 5.3/blender.exe'); VOIT=dict(mr=('mr_extremite','mr_motrice','mr_remorque'),mrv=('mrv_extremite','mrv_remorque')); RAMES=dict(MR3V='mr/mr3v',MR6V='mr/mr6v',MRV='mrv/mrv')
def lua(p):
    L=LuaRuntime(); L.execute('function _(s) return s end'); L.execute(open(p,encoding='utf8').read())
    def c(v):
        if lua_type(v)!='table': return v
        k=list(v.keys()); return [c(v[i]) for i in k] if k and all(isinstance(i,int) for i in k) else {str(i):c(v[i]) for i in k}
    return c(L.globals().data())
def pieces(n,M,o):
    W=M@np.array(n['transf'],float).reshape(4,4).T if 'transf' in n else M; m=n.get('mesh') or n.get('skin')
    if m and not n['name'].endswith('_nuit'): o.append(dict(nom=n['name'],maille=m,matieres=n.get('materials') or n['skinMaterials'],m=W.tolist()))      # les matières « nuit » doublent celles de jour
    for e in n.get('children',[]): pieces(e,W,o)
    return o
os.makedirs(T,exist_ok=True); vues={}
def image(f,p,genre):      # .dds du jeu -> .png pour glTF ; textures identiques des deux familles : une seule
    a=np.asarray(Image.open(f'{C}{f}/mat/{p}').convert('RGBA'))
    if genre=='orm': a=np.stack([a[...,2],255-a[...,1],a[...,0]],-1)      # jeu : métal, brillance, occlusion ; glTF : occlusion, rugosité, métal
    elif genre=='relief': x,y=a[...,0]/127.5-1,1-a[...,1]/127.5; a=(np.stack([x,y,np.sqrt(np.clip(1-x*x-y*y,0,1))],-1)*127.5+127.5).round().clip(0,255).astype('uint8')
    elif (a[...,3]==255).all(): a=a[...,:3]
    if (a==a[:1,:1]).all(): a=a[:4,:4]      # texture unie
    k=hashlib.md5(a.tobytes()+str(a.shape).encode()).hexdigest()
    if k not in vues: n=os.path.basename(p)[:-4]+f'_{genre}'; n+='' if not any(x.startswith(n+'.') for x in vues.values()) else '_'+f; n+='.jpg' if a.size>3e6 and a.shape[-1]==3 and genre=='couleur' else '.png'; vues[k]=n; Image.fromarray(np.ascontiguousarray(a)).save(f'{T}/{n}',quality=93)      # le tissu, grande image : JPEG, sinon 17 Mo par fichier
    return vues[k]
mat={}; mod={}
for f,vs in VOIT.items():
    for v in vs:
        d=lua(f'{C}{f}/{v}.mdl'); x=d['collider']['transf'][12]; h=d['collider']['params']['halfExtents'][0]; mod[v]=dict(famille=f,pieces=pieces(d['lods'][0]['node'],np.eye(4),[]),bouts=[x-h,x+h])      # la boîte du jeu, bout à bout dans la rame
        for p in mod[v]['pieces']:
            p['matieres']=[f'{f}/{m[4:-4]}' for m in p['matieres']]
            for m in p['matieres']:
                if m in mat: continue
                g=lua(f'{C}{m.replace("/","/mat/",1)}.mtl'); P=g['params']; s={k:w['fileName'] for q in P.values() for k,w in (q.get('fragmentSamplers') or {}).items()}
                if g['type']=='EMISSIVE': mat[m]=dict(lumiere=P['emissive_scale']['fragmentProperties'][0]['emissiveScale']); continue
                c=s.get('albedoTex') or s['albedoOpacityTex']; mat[m]=dict(couleur=image(f,c,'couleur'),orm=image(f,s['metalGlossAoTex'],'orm'),relief=image(f,s['normalTex'],'relief') if 'relief' in s.get('normalTex','') else None,alpha=None if 'albedoTex' in s else 'melange' if m.endswith('verre') else 'decoupe')
ra={r:[(v['name'][:-4],v['forward']) for v in lua(C+p+'.mu.lua')['vehicles']] for r,p in RAMES.items()}
json.dump(dict(C=C,T=T,OUT=OUT,modeles=mod,matieres=mat,rames=ra),open(T+'/scene.json','w'))
subprocess.run([B,'-b','--factory-startup','--python-exit-code','1','-P',H+'/export_3d_blender.py','--',T+'/scene.json'],check=True)
from noms_prives import nettoie; nettoie(OUT+'/alstom_mr.blend')
for f in glob.glob(T+'/*'): os.remove(f)
os.rmdir(T)
