"""Équilibre traction / ambiance d'une rame, relu dans les fichiers du mod : python sons_bilan.py DOSSIER_SOUND mr|mrv [ecoute.wav]
ecoute.wav : la rame entière accélère de 0 à sa vitesse maximale puis roule stable, sans distance ni écho."""
import re,sys,numpy as np
from scipy.io import wavfile
RAME=dict(mr=(4,6,110),mrv=(2,3,100))      # MR6V et MRV : motrices, voitures, km/h
f=lambda c,x:np.interp(x,[a for a,_ in c],[b for _,b in c])
def lit(D,n='gpe_motrice'):
    t=open(f'{D}/{n}.snd.lua',encoding='utf8').read(); c=lambda s:[[float(a),float(b)] for a,b in re.findall(r'\{ (-?[\d.]+), (-?[\d.]+) \}',s)]; K={m[1]:c(m[2]) for m in re.finditer(r'^local ([A-Z]+) = (\{.*)$',t,re.M)}; L=[]
    for m in re.finditer(r'piste\(data, "gpe/(\w+)\.wav", [\d.]+, \{(.*)\}\)$',t,re.M): p=m[2]; r=re.search(r'reference = ([\d.]+)',p); L.append(dict(s=m[1],gain=c(re.search(r'gain = (\{(?: \{[^}]*\},?)+ \})',p)[1]),ref=float(r[1]) if r else None,plaf='plafond' in p,x=wavfile.read(f'{D}/gpe/{m[1]}.wav')[1]/32768.))
    return K,L
def ton(K,p,w):
    """lecture d'une piste à la vitesse suivie w, plafond compris"""
    return np.clip((f(K['PLAFOND'],w) if p['plaf'] else w)/p['ref'],.25,4) if p['ref'] else np.ones_like(np.asarray(w,float))
def ecarts(D,fam,V=(60,70,80,90,100)):
    """dB(A) de la traction au-dessus du reste, à pleine puissance puis à 3 % (vitesse stable)"""
    from sons_mod import dba
    K,L=lit(D); nm,nt,_=RAME[fam]; e={p['s']:10**(dba(p['x'])/10) for p in L}; o=[]
    for v in V:
        w=f(K['VITESSE'],v); s=lambda d:sum((f(p['gain'],w)**2)*e[p['s']] for p in L if p['s'].startswith(d)); a=nt*(s('run')+s('stand')); o.append((v,*[round(float(10*np.log10(nm*s('motor')*f(K['PUISSANCE'],q)**2/a)),1) for q in (1,.03)]))
    return o
def aigu(D,fam,V=(70,75,80,90,100,110)):
    """dB(A) de tout ce qui dépasse 1 950 Hz par rapport à la rame entière, à pleine puissance"""
    from sons_mod import pond
    K,L=lit(D); nm,nt,vm=RAME[fam]; o=[]
    for v in [v for v in V if v<=vm]:
        w=f(K['VITESSE'],v); h=T=0
        for p in L:
            g=f(p['gain'],w)
            if p['s'].startswith('ebrake') or not g: continue
            q=np.fft.rfftfreq(len(p['x']),1/48000)*float(ton(K,p,w)); P=abs(np.fft.rfft(p['x']))**2/len(p['x'])**2*g*g*(nm if p['s'][0]=='m' else nt)*pond(np.minimum(q,23999))**2; h+=P[q>1950].sum(); T+=P.sum()
        o.append((v,round(float(10*np.log10(h/T)),1)))
    return o
def notes(p):
    """(part de l'énergie A dans des notes, plus haute pointe en dB) d'une boucle : dit si un son est « électrique »"""
    from sons_mod import lire,pond; from scipy.ndimage import median_filter
    x=lire(p); n=16384; w=np.hanning(n); P=np.mean([abs(np.fft.rfft(x[i:i+n]*w))**2 for i in range(0,len(x)-n,n//2)],0); q=np.fft.rfftfreq(n,1/48000); a=pond(q)**2; m=median_filter(P,61)*1.44; r=P>4*m; k=(q>150)&(q<4000); return float(((P-m)*a)[r].sum()/(P*a).sum()),float(10*np.log10((P/np.maximum(m,1e-30))[k].max()))
def ecoute(D,fam,sortie):
    K,L=lit(D); nm,nt,vm=RAME[fam]; r=48000; t=np.arange(38*r)/r; v=np.minimum(vm,vm*(1-np.exp(-t/9))/(1-np.exp(-28/9))); pw=np.where(t<28,1,.03+.97*np.exp(-(t-28).clip(0)/.4)); w=f(K['VITESSE'],v); y=np.zeros(len(t))
    for p in L:
        if p['s'].startswith('ebrake'): continue
        x=p['x']; h=np.cumsum(ton(K,p,w)); n=nm if p['s'].startswith('motor') else nt
        for k in range(n): a=(h+k*len(x)/n*.97)%len(x); i=a.astype(int); y+=(x[i]*(1-(a-i))+x[(i+1)%len(x)]*(a-i))*f(p['gain'],w)*(f(K['PUISSANCE'],pw) if n==nm and p['s'].startswith('motor') else 1)
    return y
if __name__=='__main__':
    print('km/h, traction au-dessus de l’ambiance en dB(A) : pleine puissance, vitesse stable'); [print(*o) for o in ecarts(*sys.argv[1:3])]
    if len(sys.argv)>3: y=ecoute(*sys.argv[1:4]); wavfile.write(sys.argv[3],48000,(y/abs(y).max()*.9*32767).astype('<i2'))
