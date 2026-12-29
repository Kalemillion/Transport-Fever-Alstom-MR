"""Lampes de salle du mod contre la scène en lux : python lampes_jeu.py SORTIE [dossier des mods]      (d'abord lumiere.sh ; SORTIE = maquettes/lumiere)
Formule de light_util.fs. Deux lectures : sans inclinaison (150 lux = 1,5, échelle de config_tf3.py) et avec l'inclinaison de la surface, comme le jeu (150 lux = 1,139, équivalence relevée sur le MI20, Trains/MI20/outils/lumiere).
Le jeu ajoute sa lumière ambiante et le reflet des lampes, non comptés. Toutes les lampes de salle sont allumées jour et nuit."""
import json, os, sys, numpy as np, lupa
ICI = os.path.dirname(os.path.abspath(__file__)); MODS = os.path.join(ICI, '../../../jeu/tf3')
def lua(p):
    R = lupa.LuaRuntime(unpack_returned_tuples=True); R.execute('_=function(x) return x end'); R.execute(open(p, encoding='utf8').read())
    def py(x):
        if lupa.lua_type(x) != 'table': return x
        k = list(x.keys()); return [py(x[i]) for i in range(1, len(k)+1)] if k and k[0] == 1 else {a: py(x[a]) for a in k} if k else []
    return py(R.globals().data())
Y709 = np.array([.2126, .7152, .0722])      # les lux comptent la luminance : à force égale, une lampe plus chaude éclaire moins
ss = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1)); cd = lambda d: np.cos(np.radians(d))
def contrib(l, T, P, n, lam=True):
    R, h = l['radius'], l['length']; ax, pe, o = T[0, :3], T[1, :3], T[3, :3]; c = (P-o)@ax; G = np.zeros(len(P)); m = 0
    for x in np.arange(-R/2, R/2-1e-9, .5):
        r = o+np.outer(np.clip(c+x, -h+R, h-R), ax)-P; d = np.linalg.norm(r, axis=1); r /= d[:, None]; a = (r*n).sum(1); a = np.abs(a) if l['backFaceLit'] else np.maximum(a, 0); G += (1-ss(R-4, R, d))*(1-ss(cd(l['angleMin']), cd(l['angleMax']), -(r@pe)))*(a if lam else 1); m += 1
    return G/m
def lampes(t, D, mods=MODS):
    f, C, I = ('mr', 'mr', 'mr') if t != 'mrv' else ('mrv', 'mrv', 'mrv'); nom = dict(E='extremite', R='remorque', M='motrice'); L = []
    for i, (v, M) in enumerate(D['voitures']):
        for l in lua(f'{mods}/kalemillion_alstom_{I}/content/vehicle/train/{C}/{f}_{nom[v]}.mdl')['metadata']['lightSourceList']['lights']:
            if l['type'] == 'CYLINDRICAL' and l['mask'] == 32 and l.get('fromTime') != 6: l['strength'] *= np.dot(l['color'], Y709)/np.dot((1, .93, .82), Y709); L.append((f'{v}{i+1}', l, np.array(l['transf'], float).reshape(4, 4)@np.array(M).T))
    return L
if __name__ == '__main__':
    O = sys.argv[1]; mods = sys.argv[2] if len(sys.argv) > 2 else MODS; B = {}
    for t in ('mr3v', 'mr6v', 'mrv'):
        if not os.path.exists(f'{O}/{t}/surfaces.json'): continue
        D = json.load(open(f'{O}/{t}/surfaces.json')); z, s = (np.array([p[i] for p in D['points']]) for i in (0, 1)); P, n = (np.array([p[i] for p in D['points']]) for i in (2, 3)); E = np.array([p[4] for p in D['points']]); L = lampes(t, D, mods)
        for nom, lam, ref in (('sans inclinaison, 1,5', False, 1.5), ('avec inclinaison, 1,139', True, 1.139)):
            G = sum(contrib(l, T, P, n, lam)*l['strength'] for _, l, T in L)*150/ref; H = s == '80 cm'; print(f'{t.upper()} : {len(L)} lampes, {nom} ; à 80 cm {G[H].mean():.0f} lux ({np.percentile(G[H], 1):.0f} à {np.percentile(G[H], 99):.0f}) ; scène / jeu'); B[f'{t} | {nom}'] = q = {}
            for a in dict.fromkeys(z): q[a] = {b: [round(float(X[(z == a) & (s == b)].mean()), 1) for X in (E, G)] for b in ('80 cm', 'sol', 'seuils', 'parois', 'plafond')}; print(f'  {a:4s}', ' | '.join(f'{b} {x:4.0f} / {y:4.0f}' for b, (x, y) in q[a].items()))
        Z = np.load(f'{O}/{t}/lux.npz'); print('  intercirculations, avec inclinaison :', end=' ')      # sur la grille du luxmètre
        for k in [k[:-4] for k in Z.files if k.endswith('_nom') and str(Z[k]).startswith('inter')]:
            nom = str(Z[k+'_nom']); e, li, (x0, x1, dy) = Z[k+'_lux'], Z[k+'_libre'], Z[k+'_cadre']; ny, nx = e.shape; i = int(nom.split('-')[0][-1])-1; j, q = np.nonzero(li); X = np.stack([x0+(q+.5)*(x1-x0)/nx, -dy+(j+.5)*2*dy/ny, np.full(len(q), 1.9), np.ones(len(q))], 1)@np.array(D['voitures'][i][1]).T
            g = sum(contrib(l, T, X[:, :3], np.array([[0, 0, 1.]]), True)*l['strength'] for _, l, T in L)*150/1.139; B[f'{t} | {nom}'] = [round(float(e[li].mean()), 1), round(float(g.mean()), 1)]; print(f'{nom[17:]} {e[li].mean():.0f} / {g.mean():.0f}', end=' ; ')
        print()
    json.dump(B, open(O+'/lampes_jeu.json', 'w', encoding='utf8'), indent=1, ensure_ascii=False)
