"""Rendu du mod d'essai relu : blender -b -P rendu_mod.py -- SCENE.npz SORTIE [vues|courbe|pupitre]. Comme dans le jeu, l'arrière des faces est invisible."""
import bpy, sys, os, math, numpy as np
from mathutils import Vector
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
sc,out,quoi=sys.argv[sys.argv.index('--')+1:][:3]; Q=np.load(sc); bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; os.makedirs(out,exist_ok=True)
def mat(k):
    m=bpy.data.materials.new(f'm{k}'); m.use_nodes=True; T=m.node_tree; N=T.nodes; b=N['Principled BSDF']; a=N.new('ShaderNodeAttribute'); a.attribute_name='c'; T.links.new(a.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.4
    if k==2: T.links.new(a.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=1.5
    tr=N.new('ShaderNodeBsdfTransparent'); mx=N.new('ShaderNodeMixShader'); g=N.new('ShaderNodeNewGeometry'); f=mx.inputs[0]
    if k==1: mm=N.new('ShaderNodeMath'); mm.operation='MAXIMUM'; mm.inputs[1].default_value=.55; T.links.new(g.outputs['Backfacing'],mm.inputs[0]); T.links.new(mm.outputs[0],f)
    else: T.links.new(g.outputs['Backfacing'],f)
    if k==3:                                                          # tissu : dessin de la planche du mod
        i=N.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../maquettes/textures/tissu_idfm.png'))); i.name='tissu'; T.links.new(i.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.95
    if k==4:                                                          # marquages : image découpée
        i=N.new('ShaderNodeTexImage'); i.name='marques'; T.links.new(i.outputs[0],b.inputs['Base Color']); q=N.new('ShaderNodeMath'); q.operation='LESS_THAN'; q.inputs[1].default_value=.5; T.links.new(i.outputs[1],q.inputs[0]); o=N.new('ShaderNodeMath'); o.operation='MAXIMUM'; T.links.new(q.outputs[0],o.inputs[0]); T.links.new(g.outputs['Backfacing'],o.inputs[1]); T.links.new(o.outputs[0],f)
    T.links.new(b.outputs[0],mx.inputs[1]); T.links.new(tr.outputs[0],mx.inputs[2]); T.links.new(mx.outputs[0],N['Material Output'].inputs[0]); return m
MM=[mat(k) for k in range(5)]; lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def charge(n):
    i=MM[3].node_tree.nodes['tissu']; i.image=bpy.data.images.load(os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../maquettes/textures',('tissu_idfm_mrv' if n.startswith('mrv') else 'tissu_idfm')+'.png')),check_existing=True)
    MM[4].node_tree.nodes['marques'].image=bpy.data.images.load(os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../maquettes/textures',f"marques_{'mrv' if n.startswith('mrv') else 'mr'}.png")),check_existing=True)
    [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.get('rame')]; P,C,K=[Q[f'{n}_{x}'] for x in 'PCK']; m=bpy.data.meshes.new(n); m.from_pydata(P.reshape(-1,3).tolist(),[],np.arange(len(P)*3).reshape(-1,3).tolist()); [m.materials.append(x) for x in MM]; m.polygons.foreach_set('material_index',K.astype('i4'))
    m.polygons.foreach_set('use_smooth',np.ones(len(P),bool)); m.normals_split_custom_set(Q[n+'_N'].reshape(-1,3).tolist())
    q=Q[n+'_U'].reshape(-1,2)*(1,-1)+(0,1); m.uv_layers.new(name='tissu').data.foreach_set('uv',q.astype('f4').ravel())
    a=m.attributes.new('c','FLOAT_COLOR','FACE'); a.data.foreach_set('color',np.c_[lin(C),np.ones(len(C))].astype('f4').ravel()); o=bpy.data.objects.new(n,m); o['rame']=1; S.collection.objects.link(o)
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.82,.9,1); w.node_tree.nodes['Background'].inputs[1].default_value=.9
s=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN')); s.data.energy=3; s.rotation_euler=(math.radians(48),0,math.radians(35)); S.collection.objects.link(s); cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); S.collection.objects.link(cam); S.camera=cam; cam.data.clip_end=2000
S.render.engine='CYCLES'; S.cycles.samples=32
try: sys.path.insert(0,os.path.join(os.environ.get('TRAINS',os.path.expanduser('~/Code/Transport_Fever/Trains')),'outils')); from carte import carte; carte(S)
except Exception as x: print('CPU',x)
S.cycles.use_denoising=True; S.cycles.transparent_max_bounces=32; S.view_settings.view_transform='Standard'
def vue(n,loc,cible,lens=35,res=(1600,800),ortho=None):
    cam.location=loc; cam.rotation_euler=(Vector(cible)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); cam.data.lens=lens; cam.data.type='ORTHO' if ortho else 'PERSP'; cam.data.ortho_scale=ortho or 1; S.render.resolution_x,S.render.resolution_y=res; S.render.filepath=os.path.join(out,n+'.png'); bpy.ops.render.render(write_still=True)
for n in [n for n in ('mr6v','mrv') if n+'_ferme_P' in Q.files]:      # courbe de 55 m : jonctions de près, dehors, dessus et dedans
    if quoi=='courbe':
        charge(n+'_courbe'); L=(9,15) if n=='mr6v' else (7.5,15); a=(54-18 if n=='mr6v' else 23.5-15.94)/55; j=lambda r,z,da=0:((55+r)*math.sin(a+da),(55+r)*math.cos(a+da)-55,z)
        vue(n+'_courbe_dehors',j(9,3.2),j(0,2.1)); vue(n+'_courbe_dedans',j(-9,3.2),j(0,2.1)); vue(n+'_courbe_dessus',j(5,11),j(0,2.5)); vue(n+'_courbe_couloir',j(0,2.7,.075),j(0,2.2,-.05),lens=20)
if quoi=='courbe': sys.exit(0)
if quoi=='pupitre':                                               # tête de la MR6V : capot fermé, puis caméra passée dessous
    charge('mr6v_ferme'); vue('mr6v_capot',(50.6,0,2.72),(54,0,1.95),lens=20); vue('mr6v_sous_capot',(52.90,0,1.985),(53.25,0,1.975),lens=9); vue('mr6v_sous_capot_droite',(52.93,-.12,1.985),(53.12,-.42,1.93),lens=11); sys.exit(0)
for n,L in (('mr3v',54),('mr6v',108),('mrv',46.12)):
    if n+'_ferme_P' not in Q.files: continue
    d=L/2
    if n!='mr3v': charge(n+'_ferme'); vue(n+'_avant',(d+8,-7.5,2.8),(d-6,0,2)); vue(n+'_arriere',(-d-8,7.5,2.8),(-d+6,0,2)); vue(n+'_interieur',(d-4,.1,2.75),(d-14,-.1,2.1),lens=20,res=(1400,900)); vue(n+'_jonction',(d-(18 if n=='mr6v' else 16),-9,3.2),(d-(18 if n=='mr6v' else 16),0,2.1),lens=40)
    charge(n+'_ferme'); vue(n+'_profil',(0,-90,2.6),(0,0,2.6),ortho=L+3,res=(3000,int(3000*7.2/(L+3))))
    if n!='mr3v': charge(n+'_ouvert'); vue(n+'_portes',(d-3,-9,2.6),(d-9,0,2),lens=30); [(charge(f'{n}_{q}'),vue(f'{n}_{q}',(d+8,-7.5,2.8),(d-6,0,2))) for q in ('moyen','loin1','loin2')]; charge(n+'_ferme'); vue(n+'_toit',(d+4,-8,8.5),(d-14,0,2.5),lens=32); vue(n+'_bogie',(d-9,-5,1.1),(d-13,-1,.7),lens=35); vue(n+'_camera',(d-1.2,0,2.6),(d+10,0,2.4),lens=22,res=(1200,800)); vue(n+'_flanc',(d-1,-6.5,2.6),(d-3.2,0,2.2),lens=50); vue(n+'_face',(d+6,-1.2,2.3),(d,0,2.1),lens=45,res=(1400,1100))
