"""Copie d'envoi du dépôt : python copie_git.py DOSSIER
Copie dans DOSSIER les fichiers suivis par git ici. Les images PNG et JPG y deviennent des WebP (avec perte, qualité 80) et les liens des .md suivent ; les originaux restent ici.
Gardées telles quelles : maquettes/textures (lues par les scripts et Blender) et publication (images en ligne). Python avec pillow."""
import os,re,shutil,subprocess,sys,urllib.parse
from PIL import Image,ImageOps
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); X=('.png','.jpg','.jpeg')
S=[x for x in subprocess.run(['git','-C',R,'ls-files','-z'],capture_output=True,check=True).stdout.decode('utf8').split('\0') if x]; T=set(S)
def convertie(p): return p in T and p.lower().endswith(X) and not p.startswith(('maquettes/textures/','publication/'))
def copie(p): b,e=os.path.splitext(p); return b+('_jpg' if e.lower()!='.png' and b+'.png' in T else '')+'.webp'      # deux originaux de même nom : le JPG prend « _jpg »
def liens(t,md):
    def f(m):
        if re.match('[a-z]+:|#',m[2]): return m[0]
        c=os.path.normpath(os.path.join(os.path.dirname(md),urllib.parse.unquote(m[2]))).replace('\\','/')
        return m[1]+m[2][:m[2].rfind('/')+1]+os.path.basename(copie(c))+m[3] if convertie(c) else m[0]
    return re.sub(r'(\]\()([^)\s]+)(\))',f,t)
if __name__=='__main__':
    D=os.path.abspath(sys.argv[1]); n=v=w=0
    for p in S:
        a=os.path.join(R,p); q=os.path.join(D,copie(p) if convertie(p) else p); os.makedirs(os.path.dirname(q),exist_ok=True)
        if convertie(p):
            i=ImageOps.exif_transpose(Image.open(a)); i=i.convert('RGBA' if i.mode in('RGBA','LA','PA') or 'transparency' in i.info else 'RGB'); i.save(q,'WEBP',quality=80,method=6); n+=1; v+=os.path.getsize(a); w+=os.path.getsize(q)
        elif p.endswith('.md'): open(q,'w',encoding='utf8',newline='').write(liens(open(a,encoding='utf8',newline='').read(),p))
        else: shutil.copyfile(a,q)
    print(len(S),'fichiers ;',n,'images,',round(v/1e6,1),'Mo ->',round(w/1e6,1),'Mo')
