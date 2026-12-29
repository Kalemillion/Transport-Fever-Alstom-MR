"""Appelé par export_3d.py : monte les voitures et les rames, écrit alstom_mr.blend, les .glb et les aperçus."""
import bpy,json,math,os,re,sys
import numpy as np
from mathutils import Matrix,Vector
S=json.load(open(sys.argv[sys.argv.index('--')+1])); C,T,OUT=S['C'],S['T'],S['OUT']; bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.unit_settings.system='METRIC'
ims={}; mats={}; mails={}
def im(n,brut):
    if n not in ims: i=bpy.data.images.load(f'{T}/{n}'); i.pack(); i.name=n; i.filepath='//'+n; ims[n]=i; i.colorspace_settings.name='Non-Color' if brut else 'sRGB'
    return ims[n]
def occ():      # groupe où l'exportateur glTF lit l'occlusion
    g=bpy.data.node_groups.get('glTF Material Output') or bpy.data.node_groups.new('glTF Material Output','ShaderNodeTree')
    if not g.interface.items_tree: g.interface.new_socket('Occlusion',in_out='INPUT',socket_type='NodeSocketFloat'); g.nodes.new('NodeGroupInput')
    return g
def matiere(k):
    if k in mats: return mats[k]
    e=S['matieres'][k]; m=bpy.data.materials.new(k.replace('/','_')); m.use_nodes=True; N,L=m.node_tree.nodes,m.node_tree.links; b=N['Principled BSDF']; mats[k]=m; m.use_backface_culling=True
    if 'lumiere' in e: c=e['lumiere']; f=max(c); b.inputs['Base Color'].default_value=(0,0,0,1); b.inputs['Emission Color'].default_value=(*[x/f for x in c],1); b.inputs['Emission Strength'].default_value=f; return m
    def tx(n,brut,y): t=N.new('ShaderNodeTexImage'); t.image=im(n,brut); t.location=(-700,y); return t
    t=tx(e['couleur'],0,300); L.new(t.outputs['Color'],b.inputs['Base Color'])
    if e['alpha']=='decoupe': r=N.new('ShaderNodeMath'); r.operation='ROUND'; L.new(t.outputs['Alpha'],r.inputs[0]); L.new(r.outputs[0],b.inputs['Alpha'])
    elif e['alpha']: L.new(t.outputs['Alpha'],b.inputs['Alpha']); m.surface_render_method='BLENDED'
    o=tx(e['orm'],1,0); s=N.new('ShaderNodeSeparateColor'); s.location=(-400,0); L.new(o.outputs['Color'],s.inputs[0]); L.new(s.outputs['Green'],b.inputs['Roughness']); L.new(s.outputs['Blue'],b.inputs['Metallic']); g=N.new('ShaderNodeGroup'); g.node_tree=occ(); L.new(s.outputs['Red'],g.inputs[0])
    if e['relief']: n=tx(e['relief'],1,-300); q=N.new('ShaderNodeNormalMap'); L.new(n.outputs['Color'],q.inputs['Color']); L.new(q.outputs['Normal'],b.inputs['Normal'])
    return m
def maille(f,p,ma):
    k=(f,p,tuple(ma))
    if k in mails: return mails[k]
    t=open(f'{C}{f}/{p}').read(); b=open(f'{C}{f}/{p}.blob','rb').read(); sub,va=t.split('vertexAttr')
    def at(n,w): c,o=map(int,re.search(n+r' = \{\s*count = (\d+),\s*numComp = \d,\s*offset = (\d+)',va).groups()); return np.frombuffer(b,'<f4',c//4,o).reshape(-1,w)
    P,Q,U=at('position',3),at('normal',3),at('uv0',2); F,I=[],[]
    for s,(c,o) in enumerate(re.findall(r'position = \{\s*count = (\d+),\s*offset = (\d+)',sub)): x=np.frombuffer(b,'<u4',int(c)//4,int(o)).reshape(-1,3); F.append(x); I.append(np.full(len(x),s,np.int32))
    F,I=np.concatenate(F),np.concatenate(I); A=P[F]; bon=np.linalg.norm(np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]),axis=1)>1e-10; _,j=np.unique(np.sort(F,1),axis=0,return_index=True); u=np.zeros(len(F),bool); u[j]=1; F,I=F[bon&u],I[bon&u]      # triangles nuls ou en double : refusés par Blender
    if 'lumiere' in S['matieres'][ma[0]]: P=P+Q*.001      # le jeu décale ces surfaces à l'affichage ; ici, 1 mm devant leur support
    m=bpy.data.meshes.new(f'{f}_{os.path.basename(p)[:-4]}'); m.from_pydata(P.tolist(),[],F.tolist()); v=np.empty(len(m.loops),np.int32); m.loops.foreach_get('vertex_index',v); w=U[v].copy(); w[:,1]=1-w[:,1]; m.uv_layers.new(name='UVMap').data.foreach_set('uv',w.ravel())
    m.polygons.foreach_set('use_smooth',np.ones(len(m.polygons),bool)); m.polygons.foreach_set('material_index',I); m.normals_split_custom_set_from_vertices(Q.tolist()); [m.materials.append(matiere(x)) for x in ma]; mails[k]=m; return m
def voiture(n,col,M,sans):
    d=S['modeles'][n]; r=bpy.data.objects.new(col.name,None); col.objects.link(r); r.matrix_world=M; tri=0
    for p in d['pieces']:
        if p['nom'] in sans: continue
        o=bpy.data.objects.new(p['nom'],maille(d['famille'],p['maille'],p['matieres'])); col.objects.link(o); o.parent=r; o.matrix_local=Matrix(p['m']); tri+=len(o.data.polygons)
    return tri
cols={}; bilan={}
def neuve(n,pere): c=bpy.data.collections.new(n); pere.children.link(c); return c
for n in S['modeles']: cols[n]=neuve(n,sc.collection); bilan[n]=dict(triangles=voiture(n,cols[n],Matrix(),('feux_rouges',)),longueur=round(S['modeles'][n]['bouts'][1]-S['modeles'][n]['bouts'][0],3))
for r,vs in S['rames'].items():
    cols[r]=neuve(r,sc.collection); x=0; tri=0
    for i,(v,av) in enumerate(vs):
        a,b=S['modeles'][v]['bouts']; M=Matrix.Translation((x-b if av else x+a,0,0))@(Matrix() if av else Matrix.Rotation(math.pi,4,'Z')); x-=b-a
        tri+=voiture(v,neuve(f'{r}_{i+1}_{v}',cols[r]),M,('feux_rouges',) if i==0 else ('feux_blancs',) if i==len(vs)-1 else ())      # tête : blancs ; queue : rouges
    bilan[r]=dict(triangles=tri,longueur=round(-x,3),voitures=len(vs))
def seule(n):
    for k,c in cols.items(): c.hide_viewport=c.hide_render=k!=n
def tous(c): return list(c.objects)+[o for e in c.children for o in tous(e)]
for n in cols:
    seule(n); vl=bpy.context.view_layer; vl.active_layer_collection=vl.layer_collection.children[n]
    bpy.ops.export_scene.gltf(filepath=f'{OUT}/{n}.glb',export_format='GLB',use_active_collection=True,use_active_collection_with_nested=True,export_apply=False,export_animations=False,export_lights=False,export_cameras=False)
    bilan[n]['mailles']=len({o.data.name for o in tous(cols[n]) if o.data})
seule('MR6V'); bpy.context.preferences.filepaths.save_version=0; bpy.ops.wm.save_as_mainfile(filepath=OUT+'/alstom_mr.blend',compress=True)
# aperçus
sc.render.engine='BLENDER_EEVEE'; sc.render.resolution_x,sc.render.resolution_y=1600,700; sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=88; sc.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('ciel'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.62,.68,.75,1); w.node_tree.nodes['Background'].inputs[1].default_value=.8
s=bpy.data.objects.new('soleil',bpy.data.lights.new('soleil','SUN')); s.data.energy=2.5; s.rotation_euler=(math.radians(50),0,math.radians(120)); sc.collection.objects.link(s)
ca=bpy.data.objects.new('camera',bpy.data.cameras.new('camera')); sc.collection.objects.link(ca); sc.camera=ca
def vise(a,b,f): ca.location=a; ca.rotation_euler=(Vector(b)-Vector(a)).to_track_quat('-Z','Y').to_euler(); ca.data.lens=f
for r in S['rames']: seule(r); vise((10,-9,3.2),(-9,0,1.9),38); sc.render.filepath=f'{OUT}/apercu_{r}.jpg'; bpy.ops.render.render(write_still=True)
seule('MR6V'); vise((-11.5,.15,2.55),(-30,0,2.0),20); ca.data.clip_start=.05; sc.render.filepath=f'{OUT}/apercu_interieur_MR6V.jpg'; bpy.ops.render.render(write_still=True)
json.dump(bilan,open(OUT+'/bilan.json','w',encoding='utf8'),indent=1); print('BILAN',json.dumps(bilan))
