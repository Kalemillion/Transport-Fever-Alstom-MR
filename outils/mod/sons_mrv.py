"""Sons de la MRV tirés de V011 (« Cabride de la ligne 18 », GPEx-Explorer, tous droits réservés) : python sons_mrv.py VIDEO. Découpe, boucles et simulateur dans sons. N'écrit rien dans les mods.
33 Hz par km/h à 3 % près : 2 225 m de voie entre Polytechnique et Paris-Saclay (OpenStreetMap) donnent 33,5 ; la pointe à 3 337 Hz pour 100 km/h donne 33,4 ; les deux trajets réunis, 32,3."""
import sys,os,subprocess,json,shutil,numpy as np
from scipy.io import wavfile
H=os.path.dirname(os.path.abspath(__file__)); D=os.path.normpath(H+'/../../sons'); K=os.path.expanduser('~/.claude/skills/vehicle-soundset/scripts/'); HZ=33.
SRC=os.path.join(os.environ['SON_TEMP'],'v011.wav')      # l'enregistrement entier reste hors du projet
if not os.path.exists(SRC): subprocess.run(['ffmpeg','-v','error','-y','-i',sys.argv[1],'-vn','-ac','1','-ar','48000','-c:a','pcm_s16le',SRC],check=True)
py=lambda *a:subprocess.run([sys.executable,'-X','utf8',*map(str,a)],check=True)
for x in ('boucles','decoupes','reel'): shutil.rmtree(f'{D}/{x}',ignore_errors=True); os.makedirs(f'{D}/{x}')
r,x=wavfile.read(SRC); x=x/32768.; niveau=lambda t,d:20*np.log10(np.sqrt((x[int(t*r):int((t+d)*r)]**2).mean()))
# groupe : (emplacement, début, durée, bande suivie ou None = ton fixe, vitesse de référence, libellé)
G=dict(moteur=[('motor_0',639.6,3.4,None,None,'860 Hz fixe, départ de Christ de Saclay'),('motor_0',323.2,3.4,None,None,'860 Hz fixe, départ de Polytechnique'),
 ('motor_1',647.2,3.6,None,None,'1 190 Hz fixe, Christ de Saclay'),('motor_1',331.2,4,None,None,'1 190 Hz fixe, Polytechnique'),
 ('motor_2',653.5,3.5,'560-800',51,'48 à 54 km/h'),('motor_3',353.5,4.5,'1950-2450',66,'63 à 71 km/h'),('motor_4',365.5,4.5,'2600-2950',85,'82 à 87 km/h')],
frein=[('ebrake_4',396.5,3.5,'2550-3000',85,'freinage, 80 à 88 km/h'),('ebrake_3',671,3.4,'590-820',52,'freinage, vers 52 km/h'),('ebrake_1',677.6,3.7,None,None,'1 190 Hz fixe au freinage'),('ebrake_0',682,3.8,None,None,'860 Hz fixe au freinage')],
roulement=[('run_40',433.5,6,None,42,'42 km/h, viaduc'),('run_60',517.5,3.6,None,63,'63 km/h, viaduc'),('run_95',381,4.8,None,100,'100 km/h, viaduc'),('run_95',100,9,None,78,'78 km/h, tunnel')],
repos=[('standstill',623,3.6,None,None,'arrêt, Christ de Saclay')],crissement=[('friction',614.05,.85,None,None,'fin de freinage, Christ de Saclay'),('friction',30.15,.95,None,None,'fin de freinage, Massy')])
for g,L in G.items():
    ref=max(niveau(t,d) for _,t,d,*_ in L)
    for i,(s,t,d,b,v,l) in enumerate(L):
        a=[K+'loop.py',f'{SRC}@{t}+{d}',f'{D}/boucles/{s}_{i}.wav','--slot',s,'--label',l,'--rel',round(niveau(t,d)-ref,1)]
        if v: a+=['--ref',v]
        if b: a+=['--track',b]
        if g in('moteur','frein'): a+=['--rebuild','--noise','.5']
        py(*a)
CSV=os.path.join(os.environ['SON_TEMP'],'decoupes.csv')
C=[('doors_open',35.05,39.3),('doors_open',617.95,622.1),('doors_open',467.95,471.1),('doors_close',630.15,637.0),('doors_close',47.2,54.1),('doors_close',471.18,477.0),
 ('clack',521.36,521.58),('clack',526.9,527.05),('clack',532.33,532.47),('clack',645.25,645.4),
 ('depart',638,664),('arret',666,689.95),('trajet',317.3,476.9)]
with open(CSV,'w',encoding='utf8') as f: f.write('slot,file,start,end,fade_in,fade_out\n'); [f.write(f'{s},{SRC},{a},{b},{.01 if s=="clack" else .03},{.05 if s=="clack" else .12}\n') for s,a,b in C]
py(K+'cut.py',CSV,f'{D}/decoupes'); [shutil.move(f'{D}/decoupes/{s}',f'{D}/reel/{s}') for s in('depart','arret','trajet')]
T=lambda s,n,g,**k:dict(slot=s,name=n,gain=g,**k)
P=dict(name='MRV, ligne 18',key='mrv',top_kmh=100,limits_kmh=[100,60,40],stops_m=[2225,2400,900],accel=.99,brake=.8,full_force_kmh=37,
 game=dict(mass_t=78,force_kn=128,power_kw=1300,brake=2.5,top_kmh=100),slow=dict(from_kmh=40,to_kmh=60,accel=.2),
 clack=dict(spacing_m=100,axles=[[0,1],[2.28,1],[10,.5],[12.28,.5]],gain=.6,pitch=1),roles=dict(doors_close='doors_close',doors_open='doors_open'),
 groups=[
 dict(id='motor',name='Traction',hint='puissance',by='power',mul=[[0,0],[.03,.5],[.3,.8],[1,1]],tracks=[
  T('motor_0','0 à 27 km/h, 860 Hz fixe',[[0,.6],[2,1],[26.7,1],[27.2,0]],fixed=True),T('motor_1','27 à 42 km/h, 1 190 Hz fixe',[[26.7,0],[27.2,1],[41.8,1],[42.3,0]],fixed=True),
  T('motor_2','42 à 58 km/h',[[41.8,0],[42.3,1],[54,1],[58,.7],[62,0]]),T('motor_3','58 à 76 km/h',[[54,0],[58,.7],[62,1],[72,1],[76,.7],[80,0]]),T('motor_4','plus de 76 km/h',[[72,0],[76,.7],[80,1],[100,1]])]),
 dict(id='ebrake',name='Freinage électrique',hint='effort de freinage',by='brake',mul=[[0,0],[.1,0],[.3,.7],[.8,1]],tracks=[
  T('ebrake_4','plus de 68 km/h',[[64,0],[68,.7],[72,1],[100,1]]),T('ebrake_3','42 à 68 km/h',[[41.8,0],[42.3,1],[64,1],[68,.7],[72,0]]),
  T('ebrake_1','27 à 42 km/h, 1 190 Hz fixe',[[26.7,0],[27.2,1],[41.8,1],[42.3,0]],fixed=True),T('ebrake_0','moins de 27 km/h, 860 Hz fixe',[[2,0],[5,.8],[26.7,1],[27.2,0]],fixed=True)]),
 dict(id='friction',name='Fin de freinage',hint='juste avant l’arrêt',fn='brake',max_gain=.8,tracks=[dict(slot='friction',name='Grincement bref')]),
 dict(id='rolling',name='Roulement',hint='vitesse',ref=20,tracks=[
  T('run_40','jusqu’à 52 km/h',[[0,0],[4,.1],[20,.35],[42,.7],[48,.6],[56,0]]),T('run_60','52 à 80 km/h',[[48,0],[56,.75],[63,.8],[74,.7],[84,0]]),T('run_95','plus de 80 km/h',[[74,0],[84,.8],[100,1]])]),
 dict(id='idle',name='Auxiliaires',hint='toujours',ref=10,tracks=[T('standstill','Ventilation et convertisseur',[[0,.5],[10,.4],[40,.2],[100,.15]],fixed=True)])],
 events=[dict(slot='doors_open',name='Ouverture des portes et signal',volume=.7,ref=15),dict(slot='doors_close',name='Signal et fermeture des portes',volume=.7,ref=15),dict(slot='clack',name='Joints du viaduc',volume=.5,ref=15)],
 compare=[dict(slot='depart',name='Vrai départ, Christ de Saclay'),dict(slot='arret',name='Vrai freinage'),dict(slot='trajet',name='Vrai trajet Polytechnique – Paris-Saclay')],
 sounds=[dict(catalog='boucles/loops.json')]+[dict(slot=s,files=f'{d}/{s}/*.wav') for d,s in (('decoupes','doors_open'),('decoupes','doors_close'),('decoupes','clack'),('reel','depart'),('reel','arret'),('reel','trajet'))])
json.dump(P,open(f'{D}/soundset.json','w',encoding='utf8'),indent=1,ensure_ascii=False)
py(K+'build_sim.py',f'{D}/soundset.json')      # contrôle : check_sim.py du même outil, avec un navigateur de type Chrome
