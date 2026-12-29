"""Jeu de sons des deux mods, écrit par construire_mod.py : ecrire(DOSSIER_DU_VEHICULE, IDENTIFIANT, CHEMIN, 'mr' ou 'mrv'). Boucles et courbes : sons (sons_mrv.py).
Les sons sont ceux de la MRV ; les MR3V et MR6V les reprennent par décision de l'utilisateur (28/12/2026), faute d'enregistrement exploitable."""
import os,json,glob,numpy as np
from config_tf3 import OUVRE,AVERTIT,FERME
from scipy.io import wavfile
from scipy.ndimage import minimum_filter1d,uniform_filter1d
S=os.path.normpath(os.path.dirname(os.path.abspath(__file__))+'/../../sons')
# vitesse du jeu -> vitesse suivie par les sons (km/h). Le jeu démarre plus fort que le vrai train (1,64 et 1,20 m/s² contre 0,99) : pente réduite d'autant jusqu'à 60 km/h, puis rattrapage quand la puissance limite l'accélération.
VITESSE=dict(mrv=[[0,0],[60,44],[100,100]],mr=[[0,0],[60,50],[110,110]])
FREIN=[[0,0],[110,55]]      # le jeu freine à 2,5 m/s² contre 0,8 : compromis entre la durée réelle (0,32) et la hauteur réelle (1)
# Volume jugé « largement trop faible » en jeu par l'utilisateur le 29/12/2026 (révisions 13 et 5 : +3 dB, portées 20 et 10 m, portes 10, joints 15). Les trains électriques du jeu : -14 à -15 dB, portée 25 m.
PORTEE=dict(motor=40,ebrake=40,friction=40,rolling=40,idle=20); PORTES,JOINTS=20,30; CRISSE=0; GAIN=10**(11/20); GAIN_EV=10**(8/20)      # boucles ; portes et joints
# crissement : seuils lus sur V011 (net à 0,96 et 1,2 m/s², faible à 0,5, absent à 0,57 et 0,80 m/s² à vitesse réduite) ; SERRE, sous 200 m de rayon, est une extrapolation, LARGE écarte les courbes de plus de 900 m : la ligne n'a pas de courbe plus serrée
# CRISSE : volume du crissement ; 0 = absent, l'utilisateur ayant retiré le son en jeu le 29/12/2026 (il valait 0,8)
PORTES_LECTURE=[[0,.25],[.25,.25],[16,16]]; PORTES_VOLUME=[[0,1],[1,1],[1.01,0]]      # selon la vitesse de simulation : muettes dès que le temps est accéléré (demande de l'utilisateur, 29/12/2026, révisions 19 et 11 ; avant : plus vite et moins fort)
# Traction au-dessus de 42 km/h : une seule prise réelle (motor_2, 48 à 54 km/h ; ebrake_3 au freinage), tenue jusqu'à la vitesse maximale, avec une hauteur plafonnée. Demande de l'utilisateur, 29/12/2026 :
# « le son généré est trop électrique, et plafonne-le, il atteint un aigu gênant au-delà de 70 ». Les boucles recomposées à partir des raies du moteur (révisions 15 à 19 : motor_3, motor_4, ebrake_4) sont abandonnées ; les prises à bord d'origine étaient presque tout du roulement.
TENUES=dict(motor_2=[[41.8,0],[42.3,1],[56,1],[64,.85],[110,.85]],ebrake_3=[[41.8,0],[42.3,1],[110,1]]); RETIREES=('motor_3','motor_4','ebrake_4'); PLAFOND=[[0,0],[50,50],[60,54],[110,56]]      # vitesse suivie par les sons -> vitesse qui règle la hauteur : au plus 10 % au-dessus de la prise
POINTE=7      # dB : hauteur laissée aux notes du moteur au-dessus du bruit de la même prise (16 dB à l'origine)
ROULE=[[0,1],[40,1],[60,.65],[80,.45],[110,.4]]; PUISSANCE=[[0,0],[.01,.5],[.03,.7],[.3,.9],[1,1]]      # roulement selon la vitesse ; traction selon la puissance, plus soutenue à vitesse stable
LATERAL=[[.45,0],[.95,.7],[1.3,1]]; LARGE=[[1/900,0],[1/500,1]]; SERRE=[[1/200,0],[1/80,1]]
def lire(f): r,x=wavfile.read(f); assert r==48000 and x.ndim==1 and x.dtype==np.int16,f; return x/32768.
def limite(x,c=.95):
    """crêtes ramenées sous c par une baisse douce de 10 ms, sans saturation ; calcul en boucle, pour que les sons répétés se raccordent"""
    n=480; g=minimum_filter1d(np.minimum(1,c/np.maximum(abs(x),1e-9)),2*n+1,mode='wrap'); return x*uniform_filter1d(g,2*n+1,mode='wrap')
def poser(f,x): x=limite(x); wavfile.write(f,48000,(x*32767).round().astype('<i2'))
def pond(q): q2=q**2; return 12194**2*q2**2/((q2+20.6**2)*np.sqrt((q2+107.7**2)*(q2+737.9**2))*(q2+12194**2)+1e-9)*1.2589      # pondération A : ce que l'oreille entend
def dba(x): F=np.fft.rfft(x)*pond(np.fft.rfftfreq(len(x),1/48000)); return 10*np.log10(2*(abs(F)**2).sum()/len(x)**2+1e-15)
def adoucit(x,n=16384):
    """notes du moteur ramenées à POINTE dB au-dessus du bruit voisin, puis niveau rendu ; rien n'est ajouté à la prise ; calcul sur la boucle entière, qui se raccorde donc toujours"""
    from scipy.ndimage import median_filter
    w=np.hanning(n); y=np.r_[x,x[:n]]; P=np.mean([abs(np.fft.rfft(y[i:i+n]*w))**2 for i in range(0,len(x),n//4)],0); m=median_filter(P,61)*1.44; g=np.minimum(1,np.sqrt(10**(POINTE/10)*m/np.maximum(P,1e-30)))
    z=np.fft.irfft(np.fft.rfft(x)*np.interp(np.fft.rfftfreq(len(x),1/48000),np.fft.rfftfreq(n,1/48000),g),len(x)); return z*10**((dba(x)-dba(z))/20)
def fois(c,m):
    """produit de deux courbes, exact à leurs points"""
    X=sorted({p[0] for p in c}|{p[0] for p in m if c[0][0]<p[0]<c[-1][0]}|({110} if c[-1][1] else set())); f=lambda k,x:np.interp(x,[a for a,_ in k],[b for _,b in k]); return [[x,f(c,x)*f(m,x)] for x in X]
def sans_ton(x,t0):
    """signal de fermeture (1 905 Hz et ses harmoniques) retiré net à partir de t0 (s) : reste le claquement des vantaux"""
    n=int(t0*48000); q=x[n:]; m=len(q); F=np.fft.rfft(np.r_[q,np.zeros(m)]); f=np.fft.rfftfreq(2*m,1/48000); F[np.any([abs(f-1905*k)<70 for k in range(1,9)],0)]=0; q=np.fft.irfft(F)[:m]; return np.r_[x[:n],q]
def num(v): return ('%.4f'%v).rstrip('0').rstrip('.') or '0'
lua=lambda c:'{ '+', '.join('{ %s, %s }'%(num(a),num(b)) for a,b in c)+' }'
SCRIPT='''-- Sons qui suivent la vitesse, et la puissance ou le freinage. Écrit par sons_mod.py.
local function courbe(points, x)
	if x <= points[1][1] then return points[1][2] end
	for i = 2, #points do
		local a, b = points[i - 1], points[i]
		if x <= b[1] then return a[2] + (b[2] - a[2]) * (x - a[1]) / (b[1] - a[1]) end
	end
	return points[#points][2]
end

-- toujours le même nombre entre 0 et 1 pour les mêmes valeurs
local function hasard(n, graine)
	local x = math.sin(n * 127.1 + graine * 311.7) * 43758.5453
	return x - math.floor(x)
end

function data()
	return {
		piste = function(result, p, info)
			local v = courbe(p.vitesse, (info.vehicle.speed or 0.0) * 3.6)
			local gain = p.volume * courbe(p.gain, v)
			if p.puissance then gain = gain * courbe(p.puissance, info.vehicle.power01 or 0.0) end
			if p.frein then gain = gain * courbe(p.frein, info.railVehicle and info.railVehicle.brakeDecelSmoothed or 0.0) end
			result.gain = gain
			if p.plafond then v = courbe(p.plafond, v) end
			result.pitch = p.reference and math.max(0.25, math.min(4.0, v / p.reference)) or 1.0
		end,
		-- Crissement en courbe : accélération latérale v²/R (m/s²) ou courbe très serrée (1/R), le plus fort des deux.
		-- Chaque voiture crisse par épisodes, sur 7 tronçons de 40 m sur 10 en moyenne, avec une hauteur un peu différente.
		crissement = function(result, p, info)
			local v = info.vehicle.speed or 0.0
			local c = math.abs(info.railVehicle and info.railVehicle.curvature or 0.0)
			local force = math.max(courbe(p.lateral, v * v * c) * courbe(p.large, c), courbe(p.serre, c)) * courbe(p.vitesse, v * 3.6)
			result.gain = 0.0
			result.pitch = 1.0
			if force <= 0.0 then return end
			local voiture = info.vehicle.positionInCarriageList or 0
			local roues = info.landVehicle and info.landVehicle.wheelAnimationInfo
			local d = (roues and roues.totalDist or 0.0) / 40.0
			local n = math.floor(d)
			local avant = hasard(n - 1, voiture) < 0.7 and 1.0 or 0.0
			local ici = hasard(n, voiture) < 0.7 and 1.0 or 0.0
			local f = math.min((d - n) * 4.0, 1.0)      -- passage d'un tronçon au suivant en 10 m
			result.gain = p.volume * force * (avant * (1.0 - f) + ici * f)
			result.pitch = 0.985 + 0.03 * hasard(voiture, 3)
		end,
	}
end
'''
def ecrire(D,ident,chemin,fam):
    P=json.load(open(f'{S}/soundset.json',encoding='utf8')); C=json.load(open(f'{S}/boucles/loops.json',encoding='utf8')); O=f'{D}/sound'; os.makedirs(f'{O}/gpe',exist_ok=True); L={}
    for g in P['groups']:
        for t in g['tracks']:
            s=t['slot']
            if s in RETIREES: continue
            t=dict(t,gain=TENUES.get(s,t.get('gain'))); c=next(x for x in C if x['slot']==s)      # première prise de chaque emplacement, comme au premier affichage du simulateur
            x=lire(f"{S}/boucles/{c['file']}")*GAIN*10**(c['rel']/20); poser(f'{O}/gpe/{s}.wav',adoucit(x) if s in TENUES else x); r=PORTEE[g['id']]
            if g['id']=='friction': L.setdefault('frein',[]).append(f'\tsoundsetutil.addTrackBrake(data, "gpe/{s}.wav", {r}.0, {num(g["max_gain"])})'); continue
            k=[f'vitesse = {"FREIN" if g["id"]=="ebrake" else "VITESSE"}','volume = 1',f'gain = {lua(fois(t["gain"],ROULE) if g["id"]=="rolling" else t["gain"])}']
            if c['ref'] and not t.get('fixed'): k.append(f'reference = {num(c["ref"])}')
            if s in TENUES: k.append('plafond = PLAFOND')
            if g.get('by'): k.append({'power':'puissance','brake':'frein'}[g['by']]+' = '+{'power':'PUISSANCE','brake':'EFFORT'}[g['by']])
            L.setdefault(g['id'],[]).append(f'\tpiste(data, "gpe/{s}.wav", {r}.0, {{ {", ".join(k)} }})')
    V={e['slot']:e['volume'] for e in P['events']}; un=lambda s:sorted(glob.glob(f'{S}/decoupes/{s}/*.wav'))
    # Portes : le jeu lance le son et l'animation au même instant et ne coupe jamais un son lancé ; durées à vitesse normale, PORTES_LECTURE fait le reste ; chaque fichier dure donc ce que dure le mouvement (demande de l'utilisateur, 29/12/2026).
    # Ouverture : moteur à 0,12 s de la prise, signal 0,45 s plus tard, quand les vantaux glissent ; coupé net portes ouvertes. Fermeture : vantaux joints à 6,05 s de la prise ; signal AVERTIT avant le mouvement, plus rien ensuite que le claquement.
    fondu=lambda x,a,b:x*np.minimum(1,np.minimum(np.arange(len(x))/(a*48),np.arange(len(x))[::-1]/(b*48)))
    x=lire([f for f in un('doors_open') if '_618s' in f][0]); poser(f'{O}/gpe/ouverture.wav',fondu(x[int(.12*48000):int(.12*48000)+OUVRE*48],10,15)*V['doors_open']*GAIN_EV)
    x=lire([f for f in un('doors_close') if '_630s' in f][0]); d=(AVERTIT+FERME)/1000; x=x[int((6.05-d)*48000):int(6.30*48000)]; poser(f'{O}/gpe/fermeture.wav',fondu(sans_ton(x,d),10,120)*V['doors_close']*GAIN_EV)
    J=un('clack'); [poser(f'{O}/gpe/joint_{i}.wav',lire(f)*V['clack']*GAIN_EV) for i,f in enumerate(J,1)]
    mul={g['id']:g['mul'] for g in P['groups'] if 'mul' in g}; CRISSE and poser(f'{O}/gpe/crissement.wav',lire(f'{S}/crissement/crissement.wav'))
    tete=f'''local soundsetutil = require "::/scripts/soundsetutil.lua"

-- vitesse du jeu -> vitesse suivie par les sons, km/h
local VITESSE = {lua(VITESSE[fam])}
-- portes : lues à la vitesse de la simulation (x2 : deux fois plus vite), donc toujours aussi longues que le mouvement ; muettes en accéléré
local PORTES_LECTURE = {lua(PORTES_LECTURE)}
local PORTES_VOLUME = {lua(PORTES_VOLUME)}
'''
    fn=f'''
local function piste(data, name, refDist, params, fonction)
	data.tracks[#data.tracks + 1] = {{ name = name, attrs = {{ refDist = refDist }} }}
	local f = data.updateScript.params.updateFunctions
	f[#f + 1] = {{ type = "Custom", params = {{ customUpdateScript = "{ident}::{chemin}/sound/gpe.script@" .. (fonction or "piste"), customParams = params }} }}
end

function data()
	local data = soundsetutil.makeSoundSet()
'''
    commun=L['rolling']+L['idle']+L['frein']+([f'\tpiste(data, "gpe/crissement.wav", 20.0, {{ volume = {num(CRISSE)}, lateral = {lua(LATERAL)}, large = {lua(LARGE)}, serre = {lua(SERRE)}, vitesse = {{ {{ 3, 0 }}, {{ 10, 1 }} }} }}, "crissement")'] if CRISSE else [])+['\tsoundsetutil.addEventClacks(data, { '+', '.join(f'"gpe/joint_{i+1}.wav"' for i in range(len(J)))+f' }}, {JOINTS}.0, 10.0 * 1000.0)',
     f'\tsoundsetutil.addEventParam01(data, "openDoors", {{ "gpe/ouverture.wav" }}, {PORTES}.0, PORTES_VOLUME, PORTES_LECTURE, {{ "railVehicle", "gameSpeedUp" }})',f'\tsoundsetutil.addEventParam01(data, "closeDoors", {{ "gpe/fermeture.wav" }}, {PORTES}.0, PORTES_VOLUME, PORTES_LECTURE, {{ "railVehicle", "gameSpeedUp" }})']
    fin='\treturn data\nend\n'; mot=tete+f'local FREIN = {lua(FREIN)}\n-- hauteur du moteur : ne monte presque plus au-delà de 60 km/h\nlocal PLAFOND = {lua(PLAFOND)}\n-- volume selon la puissance (0 à 1), puis selon le freinage (m/s²)\nlocal PUISSANCE = {lua(PUISSANCE)}\nlocal EFFORT = {lua(mul["ebrake"])}\n'+fn
    ec=lambda n,s:open(f'{O}/{n}','w',encoding='utf8',newline='\n').write(s)
    ec('gpe_motrice.snd.lua',mot+'\n'.join(L['motor']+L['ebrake']+commun)+'\n'+fin); ec('gpe_remorque.snd.lua',tete+fn+'\n'.join(commun)+'\n'+fin); ec('gpe.script.lua',SCRIPT)
