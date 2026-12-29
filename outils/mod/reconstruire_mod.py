"""Refait le mod kalemillion_alstom_mr (MR3V, MR6V, MRV) à partir des modèles Blender détaillés, puis le contrôle.
python reconstruire_mod.py TEMP            (TEMP : dossier temporaire ; Python avec lupa et Pillow)
Variables facultatives : BLENDER ; PY_MAILLES = Python avec numpy, scipy, pillow, embreex (défaut : celui du dossier Trains).
Remplace le dossier de jeu/tf3. N'installe rien dans le jeu."""
import subprocess, sys, os, glob
H=os.path.dirname(os.path.abspath(__file__)); R=os.path.dirname(os.path.dirname(H)); T=os.path.abspath(sys.argv[1]).replace('\\','/'); os.makedirs(T,exist_ok=True); TR=os.environ.get('TRAINS',os.path.expanduser('~/Code/Transport_Fever/Trains'))
B=os.environ.get('BLENDER','C:/Program Files/Blender Foundation/Blender 5.3/blender.exe'); PM=os.environ.get('PY_MAILLES',TR+'/.venv-mailles/Scripts/python.exe'); MODS=R.replace('\\','/')+'/jeu/tf3/'; IDS=dict(mr='kalemillion_alstom_mr')
E={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','PYTHONUTF8':'1'}; E.pop('MOD_SORTIE',None)
def go(*a,**k): print('>',os.path.basename(a[0]),*[str(x)[-60:] for x in a[1:]],flush=True); subprocess.run(a,cwd=H,check=True,env={**E,**k},stdout=None if a[0]!=B else subprocess.DEVNULL)
bl=lambda s,*a: go(B,'-b','--factory-startup','--python-exit-code','1','-P',s,'--',*a)
if '--suite' not in sys.argv:      # --suite : mailles déjà dans TEMP, reprendre à l'assemblage
    for f in ('MR6V','MRV'): bl('blender_maquettes.py',f,'essai',T+'/ess')                     # volumes simplifiés : niveaux éloignés, soufflets, portes
    for f in ('mr','mrv'): bl('export_detail.py',f.upper(),T+'/ess'); go(PM,'alleger_rames.py',T+'/ess',f)
go(PM,'construire_mod.py',T+'/ess')      # si la caisse a changé d'aspect, refaire ensuite les icônes au Model Editor : icones.py
for f,d in IDS.items():
    go(sys.executable,'controle_mod.py',MODS+d,T+f'/scene_{f}.npz')
    go(sys.executable,'surfaces_confondues.py','lire',MODS+d,T+f'/scn_{f}.json'); go(PM,'surfaces_confondues.py','chercher',MODS+d,T+f'/scn_{f}.json',T+f'/surfaces_confondues_{f}.json')
