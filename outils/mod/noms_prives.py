"""Efface des fichiers Blender le dossier personnel de Windows, que Blender y écrit seul : python noms_prives.py FICHIER.blend [...]
Remplacement à longueur égale, le reste du fichier ne bouge pas. Python avec zstandard. Sans argument : cherche seulement, dans tout le dépôt (code 1 si trouvé)."""
import os,re,sys
U=os.path.basename(os.path.expanduser('~')).encode(); RX=re.compile(rb'(?i)[a-z]:[\\/]+users[\\/]+'+re.escape(U)+rb'[^\x00"\']{0,240}')
def lit(p):
    b=open(p,'rb').read()
    if b[:4]!=b'\x28\xb5\x2f\xfd': return b,False
    import zstandard; return zstandard.ZstdDecompressor().stream_reader(b,read_across_frames=True).read(),True
def nettoie(p):
    b,z=lit(p); n,k=RX.subn(lambda m:b'\0'*len(m[0]),b); assert len(n)==len(b)
    if k:
        if z: import zstandard; n=zstandard.ZstdCompressor(level=9).compress(n)
        open(p,'wb').write(n)
    print(os.path.basename(p),k,'chemin(s) effacé(s)')
if __name__=='__main__':
    if sys.argv[1:]: [nettoie(p) for p in sys.argv[1:]]; sys.exit()
    R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); t=[]
    for d,ds,fs in os.walk(R):
        ds[:]=[x for x in ds if x not in('.git','__pycache__')]; t+=[os.path.relpath(os.path.join(d,f),R) for f in fs if not f.endswith('.zip') and re.search(rb'(?i)users[\\/]+'+re.escape(U),lit(os.path.join(d,f))[0])]
    print(len(t),'fichier(s) avec un dossier personnel',t); sys.exit(bool(t))
