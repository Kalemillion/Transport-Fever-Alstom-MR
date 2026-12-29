# -*- coding: utf-8 -*-
"""Scène Blender de l'éclairage des salles MR3V, MR6V et MRV, en lux et en kelvins (charte IDFM, S034 p. 32 à 38 : 150 lux à 80 cm du sol, 4 500 K, seuils des portes 75 lux au sol).
Lancer par : bash lumiere.sh     (blender -b --factory-startup -P scene.py -- <scene.npz> <mr3v|mr6v|mrv> <sortie> [lux] [kelvins] [sans])
Même méthode que MI20 et MP14 (Trains/*/outils/lumiere) : 1 de luminance = 1 cd/m2 ; luxmètre = grilles de 5 cm invisibles pour la lumière, éclairement calculé par Cycles (direct et réfléchi).
De nuit, sans lumière extérieure, feux et rubans orange éteints, sans voyageurs, voie droite. Teintes : celles des textures du mod, pas des mesures du vrai train. Tous les appareils (bandeaux, spots, couronnes, seuils) ont la même luminance : hypothèse."""
import bpy, sys, os, json, math, pathlib, numpy as np
from mathutils import Vector, Matrix
A = sys.argv[sys.argv.index('--')+1:]; NPZ, T, OUT = A[:3]; LUX = float(A[3]) if len(A) > 3 else 150.; KELVIN = float(A[4]) if len(A) > 4 else 4500.; IMAGES = 'sans' not in A[5:]
OUT = os.path.abspath(OUT); os.makedirs(OUT, exist_ok=True); Y709 = np.array([.2126, .7152, .0722]); SOL = 1.10; sc = bpy.context.scene; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]
TEXT = pathlib.Path(__file__).resolve().parents[3]/'maquettes/textures'; sys.path.insert(0, os.path.join(os.environ.get('TRAINS', os.path.expanduser('~/Code/Transport_Fever/Trains')), 'outils')); from carte import carte; carte(sc)
def kelvin(T):
    """couleur linéaire (sRVB) du corps noir, luminance 1 : approximation de Kim et al."""
    x = (-.2661239e9/T**3-.2343589e6/T**2+.8776956e3/T+.179910) if T < 4000 else (-3.0258469e9/T**3+2.1070379e6/T**2+.2226347e3/T+.240390)
    y = (3.0817580*x**3-5.87338670*x**2+3.75112997*x-.37001483) if T > 4000 else (-.9549476*x**3-1.37418593*x**2+2.09137015*x-.16748867)
    c = np.array([[3.2406, -1.5372, -.4986], [-.9689, 1.8758, .0415], [.0557, -.2040, 1.0570]])@[x/y, 1, (1-x-y)/y]; return c/(c@Y709)


# --- la rame relue depuis les fichiers du mod (controle_mod.py) : une couleur par face, tissu par sa planche ; l'arrière des faces est invisible, comme dans le jeu
MR = T != 'mrv'; EXT = dict(E=(-9., 9.), R=(-9., 9.), M=(-9., 9.)) if MR else dict(E=(-7.555, 8.08), R=(-7.425, 7.425)); PORTES = (-6, 0, 6) if MR else (-4.6, 0, 4.6); LARG = 1.4 if MR else 1.25
RAME = dict(mr3v=[('E', 1), ('R', 1), ('E', 0)], mr6v=[('E', 1), ('R', 1), ('M', 1), ('M', 0), ('R', 0), ('E', 0)], mrv=[('E', 1), ('R', 1), ('E', 0)])[T]; M = []; x = sum(EXT[v][1]-EXT[v][0] for v, _ in RAME)/2
for v, f in RAME: a, b = EXT[v]; m = np.diag([1, 1, 1, 1.]) if f else np.diag([-1, -1, 1, 1.]); m[0, 3] = x-(b if f else -a); M.append(m); x -= b-a
NC = len(RAME)//2+(len(RAME) % 2)      # voitures mesurées : la première moitié, l'autre est la même retournée
def matiere(nom, genre):
    m = bpy.data.materials.new(nom); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; b.inputs['Roughness'].default_value = .42
    if genre == 'tissu': i = N.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(str(TEXT/('tissu_idfm.png' if MR else 'tissu_idfm_mrv.png'))); b.inputs['Roughness'].default_value = .95
    else: i = N.new('ShaderNodeAttribute'); i.attribute_name = 'c'
    L.new(i.outputs[0], b.inputs['Base Color']); g, t, mx = N.new('ShaderNodeNewGeometry'), N.new('ShaderNodeBsdfTransparent'), N.new('ShaderNodeMixShader'); f = g.outputs['Backfacing']
    if genre == 'verre': mm = N.new('ShaderNodeMath'); mm.operation = 'MAXIMUM'; mm.inputs[1].default_value = .55; L.new(f, mm.inputs[0]); f = mm.outputs[0]
    L.new(f, mx.inputs[0]); L.new(b.outputs[0], mx.inputs[1]); L.new(t.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], N['Material Output'].inputs[0]); return m
Q = np.load(NPZ); P, C, K, N, U = (Q[f'{T}_ferme_{c}'] for c in 'PCKNU'); lampes_ = (K == 2) & (abs(C-(1., .9, .767)) < .03).all(1); K = np.where(lampes_, 4, K); lin = np.where(C <= .04045, C/12.92, ((C+.055)/1.055)**2.4); noir = K == 2; lin[noir] *= .1; K = np.where(noir, 0, K)
me = bpy.data.meshes.new(T); me.from_pydata(P.reshape(-1, 3).tolist(), [], np.arange(len(P)*3).reshape(-1, 3).tolist()); [me.materials.append(matiere(n, g)) for n, g in (('surfaces', ''), ('vitres', 'verre'), ('inutile', ''), ('tissu', 'tissu'), ('lampes', ''))]
me.polygons.foreach_set('material_index', K.astype('i4')); me.polygons.foreach_set('use_smooth', np.ones(len(P), bool)); me.normals_split_custom_set(N.reshape(-1, 3).tolist()); me.uv_layers.new(name='tissu').data.foreach_set('uv', (U.reshape(-1, 2)*(1, -1)+(0, 1)).astype('f4').ravel())
a = me.attributes.new('c', 'FLOAT_COLOR', 'FACE'); a.data.foreach_set('color', np.c_[lin, np.ones(len(lin))].astype('f4').ravel()); OB = bpy.data.objects.new(T, me); sc.collection.objects.link(OB); print(f'LUX {T} : {len(P)} triangles, lampes {np.linalg.norm(np.cross(P[lampes_, 1]-P[lampes_, 0], P[lampes_, 2]-P[lampes_, 0]), axis=1).sum()/2:.2f} m2')
w = bpy.data.worlds.new('nuit'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0; sc.world = w; sc.render.film_transparent = False
def cycles(n):
    sc.render.engine = 'CYCLES'; c = sc.cycles; c.samples = n; c.use_adaptive_sampling = False; c.use_denoising = False; c.max_bounces = 24; c.diffuse_bounces = 16; c.transparent_max_bounces = 32; c.sample_clamp_indirect = c.sample_clamp_direct = 0
def lampe(nom, cd):
    m = bpy.data.materials.new(nom); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); e = N.new('ShaderNodeEmission'); e.name = 'cd_m2'; e.label = 'Force = cd/m2'; e.inputs[0].default_value = (*kelvin(KELVIN), 1); e.inputs[1].default_value = cd
    g, x, n, o = N.new('ShaderNodeNewGeometry'), N.new('ShaderNodeMixShader'), N.new('ShaderNodeBsdfTransparent'), N.new('ShaderNodeOutputMaterial'); L.new(g.outputs['Backfacing'], x.inputs[0]); L.new(e.outputs[0], x.inputs[1]); L.new(n.outputs[0], x.inputs[2]); L.new(x.outputs[0], o.inputs[0]); return m
blanc = bpy.data.materials.new('luxmetre_blanc'); blanc.use_fake_user = True; blanc.use_nodes = True; N = blanc.node_tree.nodes; N.clear(); d = N.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (1, 1, 1, 1); o = N.new('ShaderNodeOutputMaterial'); blanc.node_tree.links.new(d.outputs[0], o.inputs[0]); cible = N.new('ShaderNodeTexImage')
def carreaux(nom, C, nx, ny, coll):
    """un petit carré (coins C, 4 par point) = un pixel de l'image cuite, invisible pour la lumière"""
    me = bpy.data.meshes.new(nom); me.from_pydata([tuple(p) for p in C], [], [(4*i, 4*i+1, 4*i+2, 4*i+3) for i in range(len(C)//4)]); i = np.arange(len(C)//4); u, v = i % nx, i//nx
    me.uv_layers.new().data.foreach_set('uv', np.stack([np.stack([(u+a)/nx, (v+b)/ny], 1) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))], 1).ravel().astype('f4')); me.materials.append(blanc); ob = bpy.data.objects.new(nom, me); coll.objects.link(ob)
    for k in ('camera', 'diffuse', 'glossy', 'transmission', 'volume_scatter', 'shadow'): setattr(ob, 'visible_'+k, False)
    return ob
def mesure(ob, nx, ny, n):
    im = bpy.data.images.new('cuisson', nx, ny, float_buffer=True, is_data=True); cible.image = im; blanc.node_tree.nodes.active = cible; cycles(n); sc.render.bake.use_pass_color = False
    for q in bpy.context.selected_objects: q.select_set(False)
    ob.select_set(True); bpy.context.view_layer.objects.active = ob; bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=0, use_clear=True); a = np.array(im.pixels[:]).reshape(ny, nx, 4)[..., :3]@Y709*math.pi; cible.image = None; bpy.data.images.remove(im); return a
LM = bpy.data.collections.new('Luxmetres 80 cm'); sc.collection.children.link(LM)
def plan(nom, m, x0, x1, dy, z):
    nx, ny = round((x1-x0)/.05), round(2*dy/.05); X, Y = np.linspace(x0, x1, nx+1), np.linspace(-dy, dy, ny+1); C = np.array([(X[i+a], Y[j+b], z, 1) for j in range(ny) for i in range(nx) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))])@m.T; return carreaux(nom, C[:, :3], nx, ny, LM), nx, ny

# --- contrôle du luxmètre, la rame cachée : disque de rayon 1 m, 1000 cd/m2, à 2 m : 628,3 lux
rame = [o for o in sc.collection.objects if o.type == 'MESH']
for o in rame: o.hide_render = True
me = bpy.data.meshes.new('disque'); q = 2*np.pi*np.arange(256)/256; me.from_pydata([(math.cos(a), -math.sin(a), 2) for a in q], [], [list(range(256))]); me.materials.append(lampe('essai', 1000)); dq = bpy.data.objects.new('disque', me); sc.collection.objects.link(dq); g = plan('essai', np.eye(4), -.05, .05, .05, 0); essai = float(mesure(*g, 4096).mean()); vrai = math.pi*200
print(f'LUXMETRE essai {essai:.1f} lux, calcul {vrai:.1f}'); assert abs(essai/vrai-1) < .02, 'luxmètre faux'
bpy.data.objects.remove(dq); bpy.data.objects.remove(g[0])
for o in rame: o.hide_render = False

led = lampe('LAMPE salle', 1000)
OB.data.materials[4] = led
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
DY = 1.15 if MR else 1.0; Z = [(i, f'{RAME[i][0]}{i+1}, salle', EXT[RAME[i][0]][0]+1.05, (7.0 if MR else 6.0) if RAME[i][0] == 'E' else EXT[RAME[i][0]][1]-1.05, DY) for i in range(NC)]+[(i, f'intercirculation {RAME[i][0]}{i+1}-{RAME[i+1][0]}{i+2}', EXT[RAME[i][0]][0]-.45, EXT[RAME[i][0]][0]+.45, .55) for i in range(min(NC, len(RAME)-1))]; G = []
for i, nom, x0, x1, dy in Z:
    ob, nx, ny = plan('lux '+nom, M[i], x0, x1, dy, SOL+.8); ob.hide_render = True; L = np.ones((ny, nx), bool)
    for j in range(ny):
        for k in range(nx): L[j, k] = not sc.ray_cast(dg, Vector((M[i]@[x0+(k+.5)*.05*(x1-x0)/(nx*.05), -dy+(j+.5)*2*dy/ny, SOL+.8, 1])[:3])+Vector((0, 0, .001)), (0, 0, 1), distance=.4)[0]
    G.append([i, nom, x0, x1, dy, ob, nx, ny, L])
def tout(n):
    r = []
    for g in G: g[5].hide_render = False; r.append(mesure(g[5], g[6], g[7], n)); g[5].hide_render = True
    return r
E = tout(1024)
for e, g in zip(E, G): g[8][e < .2*np.median(e[g[8]])] = False
F = LUX/np.concatenate([e[g[8]] for e, g in zip(E, G) if 'salle' in g[1]]).mean()*1000; led.node_tree.nodes['cd_m2'].inputs[1].default_value = F; E = tout(4096)
B = dict(rame=T, consigne_lux=LUX, kelvins=KELVIN, luxmetre_essai=[essai, vrai], lampes_cd_m2=F, zones={})
for e, g in zip(E, G):
    q = e[g[8]]; B['zones'][g[1]] = dict(moyenne=float(q.mean()), min=float(q.min()), p5=float(np.percentile(q, 5)), max=float(q.max()), points=int(q.size), part_sous_150=float((q < 150).mean())); print(f"LUX {g[1]:26s} moyenne {q.mean():6.1f}  min {q.min():6.1f}  5% {np.percentile(q, 5):6.1f}  max {q.max():6.1f}")
print(f'REGLAGE lampes {F:.0f} cd/m2'); np.savez_compressed(OUT+'/lux.npz', **{f'{i}_{n}': a for i, (e, g) in enumerate(zip(E, G)) for n, a in (('lux', e), ('libre', g[8]), ('cadre', np.array(g[2:5])), ('nom', np.array(g[1])))}); json.dump(B, open(OUT+'/bilan.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)

# --- points de comparaison pour lampes_jeu.py : 80 cm, sol, parois et plafond ; parois et plafond trouvés par un rayon tiré du milieu de la salle
P = []
for i in range(NC):
    v = RAME[i][0]; z = f'{v}{i+1}'; m = Matrix(M[i].tolist()); r = m.to_3x3()
    for x in np.arange(EXT[v][0]+1.05, (7.0 if MR else 6.0) if v == 'E' else EXT[v][1]-1.05, .15):
        for s, y, h, n in [('80 cm', y, SOL+.8, (0, 0, 1)) for y in (-.95, -.6, -.2, .2, .6, .95)]+[('sol', y, SOL+.02, (0, 0, 1)) for y in (-.2, 0, .2)]:
            p = m@Vector((x, y, h))
            if s == 'sol' or not sc.ray_cast(dg, p+Vector((0, 0, .001)), (0, 0, 1), distance=.4)[0]: P.append((z, s, p, Vector(n), x, y))
        for s, y, h, u, lo in [('parois', 0, SOL+a, (0, k, 0), .8) for k in (-1, 1) for a in (.95, 1.35)]+[('plafond', y, 2.75, (0, 0, 1), .1) for y in (-1.05, -.3, 0, .3, 1.05)]:
            u = r@Vector(u); q = m@Vector((x, y, h)); t, p, _, k, *_ = sc.ray_cast(dg, q, u)
            if t and lo < (p-q).length < 1.45 and OB.data.polygons[k].material_index in (0, 3): P.append((z, s, p-.02*u, -u, x, y))
    for d in PORTES:
        for y in (-1, 1):
            for x in np.arange(d-.7, d+.71, .1): P.append((z, 'seuils', m@Vector((x, y*(LARG-.30), SOL+.02)), Vector((0, 0, 1)), x, y*(LARG-.30)))
C = []
for _, _, p, n, *_ in P: a = Vector((1, 0, 0)); b = n.cross(a); C += [p+.015*(u*a+v*b) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
H = -(-len(P)//64); ob = carreaux('points', C, 64, H, LM); L = mesure(ob, 64, H, 4096).ravel(); bpy.data.objects.remove(ob)
json.dump(dict(voitures=[(v, m.tolist()) for (v, _), m in zip(RAME, M)], points=[(z, s, list(p), list(n), float(l), x, y) for (z, s, p, n, x, y), l in zip(P, L)]), open(OUT+'/surfaces.json', 'w')); print('SURFACES', len(P))

# --- cartes dans la scène, vues, sauvegarde
for e, g in zip(E, G):
    c = [(0, (0, 0, .15)), (100, (.02, .15, .8)), (150, (.03, .55, .12)), (200, (.9, .75, .03)), (300, (.8, .03, .02))]; im = bpy.data.images.new('carte '+g[1], g[6], g[7], float_buffer=True); a = np.ones((*e.shape, 4), 'f4'); a[..., :3] = np.stack([np.interp(e, [t for t, _ in c], [b[i] for _, b in c]) for i in range(3)], -1); a[~g[8], :3] = .02; im.pixels.foreach_set(a.ravel()); im.pack()
    m = bpy.data.materials.new('carte '+g[1]); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); i_, e_, o_ = N.new('ShaderNodeTexImage'), N.new('ShaderNodeEmission'), N.new('ShaderNodeOutputMaterial'); i_.image = im; i_.interpolation = 'Closest'; e_.inputs[1].default_value = 40; L.new(i_.outputs[0], e_.inputs[0]); L.new(e_.outputs[0], o_.inputs[0]); g[5].data.materials[0] = m; g[5].visible_camera = True; g[5].hide_set(True)
XE = 5.6 if MR else 4.9; VUES = dict(intermediaire_debout=(1, (-6.6 if MR else -5.4, 0, SOL+1.6), (3, 0, SOL+1.05), 20), tete_debout=(0, (XE, .1, SOL+1.6), (-5, 0, SOL+1.05), 20), vers_avant=(0, (-1.2, 0, SOL+1.6), (7, 0, SOL+1.0), 20), rame=(1, (6.6 if MR else 5.4, 0, SOL+1.6), (-6, 0, SOL+1.2), 28))
sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.view_settings.exposure = -6; sc.view_settings.gamma = 1; sc.view_settings.white_balance_whitepoint = kelvin(KELVIN).tolist(); cycles(256); sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1600, 1000, 100; CC = bpy.data.collections.new('Vues'); sc.collection.children.link(CC)
for n, (i, p, c, f) in VUES.items():
    k = bpy.data.cameras.new(n); k.lens = f; k.clip_start = .03; o = bpy.data.objects.new(n, k); CC.objects.link(o); m = Matrix(M[i].tolist()); p, c = m@Vector(p), m@Vector(c); o.location = p; o.rotation_euler = (c-p).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o
    if IMAGES:
        for s, wb in (('ecran', False), ('oeil_habitue', True)):
            sc.view_settings.use_white_balance = wb; sc.render.filepath = f'{OUT}/{n}_{s}.png'
            if not wb: bpy.ops.render.render(write_still=True)
            else: bpy.data.images['Render Result'].save_render(sc.render.filepath, scene=sc)
        print('VUE', n, flush=True)
sc.view_settings.use_white_balance = False; sc.camera = bpy.data.objects['intermediaire_debout']; sc.cycles.preview_samples = 128; sc.cycles.use_preview_denoising = True
bpy.data.texts.new('LISEZMOI').write(f"""{T.upper()}, éclairage de la salle : {LUX:.0f} lux en moyenne à 80 cm du sol, {KELVIN:.0f} K. 1 unité de luminance = 1 cd/m2.
Régler : matériau « LAMPE salle », noeud cd_m2 (les lux suivent en proportion). Regarder : pavé numérique 0, puis affichage « Rendu ». Autres vues : collection « Vues ».
Oeil habitué à la lumière du train : Propriétés du rendu, Gestion des couleurs, Balance des blancs. Carte des lux : collection « Luxmetres 80 cm » (bleu < 100, vert 150, jaune 200, rouge 300 ; noir = siège ou cloison).
Refaire : bash outils/mod/lumiere/lumiere.sh 150 4500
""")
blanc.use_fake_user = False; bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=OUT+f'/{T}_lumiere.blend', compress=True); print('SCENE_OK')
