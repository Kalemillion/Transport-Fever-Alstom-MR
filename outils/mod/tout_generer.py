"""Régénère base, plans, configuration et documents, puis audite. --blender refait aussi les maquettes (long)."""
import subprocess, sys, os, shutil
H=os.path.dirname(os.path.abspath(__file__)); py=lambda *a: subprocess.run([sys.executable,'-X','utf8',*a],cwd=H,check=True)
for s in ('geometrie.py','construire_base.py','plans.py','config_tf3.py'): print('==',s); py(s)
if '--blender' in sys.argv:
    b=shutil.which('blender') or 'C:/Program Files/Blender Foundation/Blender 5.3/blender.exe'
    for a in (['MR6V','rendu','fbx','calage'],['MRV','rendu','fbx'],['MR3V','rendu','fbx']): subprocess.run([b,'--background','--factory-startup','--python-exit-code','1','--python','blender_maquettes.py','--',*a],cwd=H,check=True)
    py('superposition.py')
for s in ('documents.py','audit.py'): print('==',s); py(s)
