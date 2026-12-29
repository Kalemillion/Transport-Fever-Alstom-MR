"""Rendus de l'intérieur MR ou MRV : depuis les caméras calées sur les photos, et vues libres.
blender -b maquettes/MR_motrice_extremite.blend -P rendu_mr_interieur.py -- SORTIE vue[,vue…] [largeur] [échantillons]"""
import bpy, sys, os, json, math, numpy as np
from mathutils import Vector, Matrix
H=os.path.dirname(os.path.abspath(__file__)); a=sys.argv[sys.argv.index('--')+1:]; out=a[0]; vues=a[1].split(','); larg=int(a[2]) if len(a)>2 else 1500; ech=int(a[3]) if len(a)>3 else 48
S=bpy.context.scene; S.render.engine='CYCLES'; S.cycles.samples=ech; S.cycles.use_denoising=True; S.view_settings.view_transform='Standard'; S.view_settings.exposure=-.35; S.cycles.max_bounces=8
try:
    pr=bpy.context.preferences.addons['cycles'].preferences
    for t in ('HIP','OPTIX','CUDA','ONEAPI'):
        try: pr.compute_device_type=t; pr.get_devices()
        except Exception: continue
        d=[x for x in pr.devices if x.type==t]
        if d: [setattr(x,'use',x.type==t) for x in pr.devices]; S.cycles.device='GPU'; break
except Exception as e: print('CPU',e)
w=bpy.data.worlds.new('m'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.62,.68,1); w.node_tree.nodes['Background'].inputs[1].default_value=.6
bpy.data.materials['led_int'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=9
if 'envers' in a:                                           # faces vues à l'envers en rouge : le jeu ne les dessine pas
    k=bpy.data.materials.new('envers'); k.use_nodes=True; t=k.node_tree; t.nodes.clear(); g_=t.nodes.new('ShaderNodeNewGeometry'); mx=t.nodes.new('ShaderNodeMixRGB'); mx.inputs[2].default_value=(1,0,0,1); em=t.nodes.new('ShaderNodeEmission'); so=t.nodes.new('ShaderNodeOutputMaterial'); ly=t.nodes.new('ShaderNodeLayerWeight'); t.links.new(ly.outputs['Facing'],mx.inputs[1]); t.links.new(g_.outputs['Backfacing'],mx.inputs[0]); t.links.new(mx.outputs[0],em.inputs[0]); t.links.new(em.outputs[0],so.inputs[0])
    for m in bpy.data.meshes:
        for i in range(len(m.materials)): m.materials[i]=k
    for o in bpy.data.objects:
        if o.name.endswith(('baies','pare_brise')): o.hide_render=True
MRV='MRV' in bpy.data.filepath; C=json.load(open(os.path.join(H,'entrees',f'cameras_MR{"V"*MRV}_interieur.json'),encoding='utf8'))['cameras']; cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); S.collection.objects.link(cam); S.camera=cam; cam.data.clip_start=.02
LIB=dict(tete=((4.9,.3,2.6),(8,-.25,1.8),17),hors_tete=((6.2,0,2.6),(8.2,0,2.0),16),fauteuil=((1.3,-.5,2.6),(3.0,.9,1.7),20),appuis=((-1.3,-.3,2.6),(-2.7,.9,1.9),20),doubles=((-.2,.75,2.6),(-2.6,-.7,1.7),20),avant=((4.9,0,2.55),(9,0,1.9),17),pupitre=((7.15,0,2.75),(8.4,0,1.75),18),arriere=((-4.6,.1,2.6),(-9,0,2.0),18),longue=((7.4,0,2.6),(-6,0,2.0),20),travee=((1.0,-.2,2.5),(4.0,.5,1.6),20),travee2=((-1.0,.2,2.5),(-4.0,-.6,1.6),20),plafond=((-1.6,0,1.7),(1.5,.2,3.4),18),bout=((6.0,0,2.6),(9,.1,2.0),18))
for v in vues:
    if v in C:
        c=C[v]; f=c['focale_px']; x,y,z=c['position']; q=[math.radians(t) for t in c['lacet_tangage_roulis_deg']]; ca,sa,cb,sb,cc,sc=[g(t) for t in q for g in (math.cos,math.sin)]
        F=np.array([ca*cb,sa*cb,sb]); r=np.array([sa,-ca,0]); u=np.cross(r,F); r,u=cc*r+sc*u,-sc*r+cc*u; sg=c.get('sens',-1); D=np.diag([sg,sg,1]); M=np.c_[D@r,D@u,-D@F]; cam.matrix_world=Matrix.Translation(Vector((sg*x+c.get('decalage_x',0),sg*y,z)))@Matrix(M.tolist()).to_4x4(); W,Hh=c['taille']; cam.data.sensor_fit='HORIZONTAL'; cam.data.sensor_width=36; cam.data.lens=f/W*36; S.render.resolution_x=larg; S.render.resolution_y=round(larg*Hh/W)
    else: p,q,l=LIB[v]; cam.location=p; cam.rotation_mode='XYZ'; cam.rotation_euler=(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler(); cam.data.lens=l; S.render.resolution_x=larg; S.render.resolution_y=round(larg*.6)
    cam.data.clip_start=.25 if v=='P004' else .02      # P004 : appareil appuyé contre le pilier
    S.render.filepath=os.path.join(out,v+'.png'); bpy.ops.render.render(write_still=True); print('RENDU',v)
