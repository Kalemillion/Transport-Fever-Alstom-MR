"""Rendus de MR_motrice_extremite.blend : vues de présentation et vues depuis les caméras des photos (comparaison).
blender --background maquettes/MR_motrice_extremite.blend --python rendu_mr_extremite.py -- SORTIE vue[,vue…] [largeur] [échantillons]
Vues : P005 P006 P008 P009 P010 (fond transparent), avant, trois_quarts, flanc, dessus, dessous, bogie, attelage."""
import bpy, sys, os, json, math, numpy as np
from mathutils import Vector, Matrix
H=os.path.dirname(os.path.abspath(__file__)); a=sys.argv[sys.argv.index('--')+1:]; out=a[0]; vues=a[1].split(','); larg=int(a[2]) if len(a)>2 else 1600; ech=int(a[3]) if len(a)>3 else 32
S=bpy.context.scene; S.render.engine='CYCLES'; S.cycles.samples=ech; S.cycles.use_denoising=True; S.view_settings.view_transform='Standard'; S.cycles.transparent_max_bounces=16
try:
    pr=bpy.context.preferences.addons['cycles'].preferences
    for t in ('HIP','OPTIX','CUDA','ONEAPI'):
        try: pr.compute_device_type=t; pr.get_devices()
        except Exception: continue
        d=[x for x in pr.devices if x.type==t]
        if d: [setattr(x,'use',x.type==t) for x in pr.devices]; S.cycles.device='GPU'; print('GPU',t); break
except Exception as e: print('CPU',e)
w=bpy.data.worlds.new('m'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.86,.90,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.55
def surf(loc,vers,ex,ey,E):
    l=bpy.data.lights.new('s','AREA'); l.shape='RECTANGLE'; l.size=ex; l.size_y=ey; l.energy=E; o=bpy.data.objects.new('s',l); o.location=loc; o.rotation_euler=(Vector(vers)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); S.collection.objects.link(o)
surf((0,-7,7),(0,0,2),18,3,380); surf((0,7,7),(0,0,2),18,3,380); surf((15,0,6),(8,0,2),6,3,200)
VO=[o for o in bpy.data.objects if o.type=='EMPTY' and o.parent is None]; GL=60 if not VO else 200     # rame assemblée : la voiture 1 est ramenée à l'origine des photos
if VO:
    dx=max(o.location.x for o in VO)
    for o in VO: o.location.x-=dx
    bpy.context.view_layer.update(); surf((-36,-9,8),(-36,0,2),70,4,1500); surf((-36,9,8),(-36,0,2),70,4,1500)
def sol(z=-.18):
    m=bpy.data.meshes.new('fond'); m.from_pydata([(-GL,-GL,z),(GL,-GL,z),(GL,GL,z),(-GL,GL,z)],[],[(0,1,2,3)]); k=bpy.data.materials.new('fond'); k.use_nodes=True; k.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.42,.43,.44,1); m.materials.append(k); o=bpy.data.objects.new('fond',m); S.collection.objects.link(o)
    for s in (1,-1):
        r=bpy.data.meshes.new('rail'); r.from_pydata([(x,s*(.7525+y),zz) for x in (-GL,GL) for y,zz in ((-.035,0),(.035,0),(.035,z),(-.035,z))],[],[(0,1,5,4),(1,2,6,5),(3,0,4,7)]); r.materials.append(bpy.data.materials['acier']); S.collection.objects.link(bpy.data.objects.new('rail',r))
V=json.load(open(os.path.join(H,'entrees','cameras_MRV.json'),encoding='utf8')); C={**json.load(open(os.path.join(H,'entrees','cameras_MR.json'),encoding='utf8'))['cameras'],**V['cameras']}
if vues[0] in V['cameras']:                                 # photo MRV : hauteurs du dossier ramenées à celles du calage (4 cm au plus), le temps du rendu
    for o in [o for o in bpy.data.objects if o.type=='MESH' and 'essieu' not in o.name]:
        z0=o.matrix_world.translation.z
        for v in o.data.vertices: z=v.co.z+z0; v.co.z=(float(np.interp(z,V['niveaux'][1],V['niveaux'][0])) if .825<z<3.845 else z-.025 if z<=.825 and z>.6 else z+.055 if z>=3.845 else z)-z0
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); S.collection.objects.link(cam); S.camera=cam; cam.data.clip_end=400
LIB=dict(rame=((24,-13,3.2),(-8,0,1.6),50),rame_toit=((6,-15,13),(-16,0,2.6),38),rame_flanc=((-18,-46,2.2),(-18,0,2.2),30),raccord=((-3.8,5.2,1.9),(-9.1,1.1,2.0),40),raccord_d=((-6.2,-6.4,1.5),(-9.2,-1,2.0),40),raccord23=((-21.5,6.2,3.6),(-27.4,.8,2.6),34),remorque=((-13,-15,2.4),(-18,0,1.9),30),remorque_g=((-12,15,1.2),(-18,0,1.6),30),motrice=((-30,15,1.2),(-36,0,1.6),30),toit_r=((-11,9,8.5),(-18,0,3.4),32),toit_m=((-29,9,8.5),(-36,0,3.4),32),porte=((3.4,-6.2,1.7),(5.7,-1.2,2.0),52),avant=((17,-0.6,1.9),(8,0,1.9),60),trois_quarts=((18,-7.5,2.1),(3.6,0,1.85),44),flanc=((.4,-24,1.9),(.4,0,1.95),46),dessus=((14,-9,9.5),(1.5,0,2.9),42),dessous=((4.0,-7,.25),(1.0,-1,.55),34),bogie=((8.6,-5,.6),(6.3,-1,.55),50),attelage=((12.2,-1.6,.75),(9.0,0,.85),60),face=((14.4,-2.9,2.0),(8.4,0,1.9),58),carenage=((11.6,-2.6,1.25),(8.5,-.75,1.05),70),nez_flanc=((10.4,-6,2.2),(8.0,-1,2.1),50),arriere=((-15,-6,3.2),(-6,0,2.2),45))
if 'envers' in a:                                           # faces vues à l'envers en rouge : le jeu ne les dessine pas
    k=bpy.data.materials.new('envers'); k.use_nodes=True; t=k.node_tree; t.nodes.clear(); g_=t.nodes.new('ShaderNodeNewGeometry'); mx=t.nodes.new('ShaderNodeMixRGB'); mx.inputs[1].default_value=(.35,.4,.45,1); mx.inputs[2].default_value=(1,0,0,1); em=t.nodes.new('ShaderNodeEmission'); so=t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(g_.outputs['Backfacing'],mx.inputs[0]); t.links.new(mx.outputs[0],em.inputs[0]); t.links.new(em.outputs[0],so.inputs[0])
    for m in bpy.data.meshes:
        for i in range(len(m.materials)): m.materials[i]=None if m.materials[i].name=='verre' else k
    for o in bpy.data.objects:
        if o.name.endswith(('baies','pare_brise')): o.hide_render=True
if 'ouvertes' in a:                                         # portes ouvertes : 58 mm vers l'extérieur puis coulissement, comme dans le mod d'essai
    for o in bpy.data.objects:
        if o.name.startswith('porte'): o.location.x+=.80*(1 if o.name.endswith('av') else -1); o.location.y+=.058*(1 if '_g_' in o.name else -1)
fond=False
for v in vues:
    if v in C:
        c=C[v]; W,Hh=c['taille']; R=np.array(Matrix.Rotation(np.linalg.norm(c['rotvec']),3,Vector(c['rotvec']))); T=np.array(c['t']); pos=-R.T@T; M=(R.T@np.diag([1,-1,-1])); cam.matrix_world=Matrix.Translation(Vector(pos))@Matrix(M.tolist()).to_4x4()
        cam.data.sensor_fit='HORIZONTAL'; cam.data.sensor_width=36; cam.data.lens=c['f_milliers_px']*1000/W*36; S.render.resolution_x=larg; S.render.resolution_y=round(larg*Hh/W); S.render.film_transparent=True
    else:
        if not fond: sol(); fond=True
        p,q,f=LIB[v]; cam.location=p; cam.rotation_mode='XYZ'; cam.rotation_euler=(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler(); cam.data.lens=f; S.render.resolution_x=larg; S.render.resolution_y=round(larg*.5625); S.render.film_transparent=False
    S.render.resolution_percentage=100; S.render.filepath=os.path.join(out,v+'.png'); bpy.ops.render.render(write_still=True); print('RENDU',v)
