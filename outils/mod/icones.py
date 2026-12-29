"""Icônes du mod, toutes faites par le Model Editor du jeu (bouton Screenshot), jamais par Blender : décision de l'utilisateur du 29/12/2026, sans dérogation.
python icones.py preparer DOSSIER   copie les deux mods dans DOSSIER/staging_area ; seule différence : feux rouges cachés, car l'éditeur montre les feux avant et arrière ensemble
   Ensuite, dans model_editor_settings_v13.lua (éditeur fermé, garder une copie et la remettre après) : userDataPath = "DOSSIER/", screenshotExtension = "TGA", useDefaultStageFile = true. Ouvrir chaque .mdl, bouton Screenshot.
python icones.py ramasser DOSSIER   range DOSSIER/screenshots/icons dans icones ; construire_mod.py les pose dans les mods"""
import os, sys, re, glob, shutil
RAC=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace('\\','/'); ICO=RAC+'/icones'
SUITES=('icon_small@2x','icon_small_cblend@2x','icon20@2x','icon20_cblend@2x','store')
def poser(n,D):
    """icônes du véhicule n dans le dossier D ; le groupe Metropolis MR montre la voiture d'extrémité"""
    src='mr_extremite' if n=='metropolis' else n
    for s in SUITES: shutil.copyfile(f'{ICO}/{src}_{s}.tga',f'{D}/{n}_{s}.tga')
if __name__=='__main__':
    quoi,D=sys.argv[1],os.path.abspath(sys.argv[2])
    if quoi=='preparer':
        for m in glob.glob(RAC+'/jeu/tf3/*'): shutil.copytree(m,f'{D}/staging_area/{os.path.basename(m)}',dirs_exist_ok=True)
        os.makedirs(D+'/screenshots',exist_ok=True)
        for p in glob.glob(D+'/staging_area/*/content/vehicle/train/*/*.mdl'):
            t=open(p,encoding='utf8').read(); t,k=re.subn(r'(name = "feux_rouges(?:_nuit)?",\s*transf = \{)[^}]*\}',r'\1 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, -500, 1, }',t); open(p,'w',encoding='utf8',newline='\n').write(t); print(os.path.basename(p),k,'feux rouges cachés')
    else:
        os.makedirs(ICO,exist_ok=True)
        for n in ('mr_extremite','mr_remorque','mr_motrice','mrv_extremite','mrv_remorque'):
            for s in SUITES: shutil.copyfile(f'{D}/screenshots/icons/{n}_{s}.tga',f'{ICO}/{n}_{s}.tga')
        print('icônes rangées dans',ICO)
