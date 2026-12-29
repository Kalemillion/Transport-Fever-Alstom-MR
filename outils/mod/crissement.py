"""Crissement en courbe de la MRV, tiré de V011 : SON_TEMP=... python crissement.py (après sons_mrv.py). Écrit sons/crissement.
Mesuré : dans les courbes de 250 à 450 m de rayon, et nulle part en ligne droite, les roues sonnent sur des paires de raies fixes (4,69/4,77, 5,77/5,88 et 6,80/6,91 kHz à 63 km/h) dont l'écart se resserre avec la vitesse : modes de roue en rotation.
Fait ici : chaque raie est isolée de l'enregistrement (±8 Hz, dérive suivie), ses battements réels gardés, ses creux adoucis, puis les six sont remontées ensemble et bouclées. Choisi, pas mesuré : le niveau général (à bord, le vrai est presque couvert par le roulement) et le léger souffle de frottement."""
import os,sys,numpy as np
from scipy.io import wavfile
from scipy import signal as s
D=os.path.normpath(os.path.dirname(os.path.abspath(__file__))+'/../../sons'); O=D+'/crissement'; os.makedirs(O,exist_ok=True)
r,x=wavfile.read(os.path.join(os.environ['SON_TEMP'],'v011.wav')); assert r==48000; x=x/32768.
T0,DUR,FD=583.3,7.0,.8      # une seule courbe (R 300 à 330 m), 63 à 57 km/h ; FD : fondu de la boucle
RAIES=[(4691,4706),(4774,4777),(5770,5777),(5878,5876),(6799,6800),(6912,6905)]      # Hz au début et à la fin de l'extrait
m=int(.5*r); n=int(DUR*r); y=x[int(T0*r)-m:int(T0*r)+n+m]; t=np.arange(len(y))/r-.5; sos=s.butter(3,8,fs=r,output='sos'); out=np.zeros(n); bil=[]
def bande(f0,f1):
    f=np.interp(t,[0,DUR],[f0,f1]); p=np.exp(-2j*np.pi*np.cumsum(f)/r); return s.sosfiltfilt(sos,(y*p).real)+1j*s.sosfiltfilt(sos,(y*p).imag)
for a,b in RAIES:
    z=bande(a,b)[m:m+n]*2; bruit=np.sqrt(np.mean([np.mean(abs(bande(a+d,b+d)[m:m+n]*2)**2) for d in(-60,-40,40,60)])); e=np.sqrt(np.mean(abs(z)**2)); net=np.sqrt(max(e**2-bruit**2,(.3*e)**2)); bil.append((a,20*np.log10(e/bruit),20*np.log10(net)))
    out+=(z/abs(z)*(abs(z)/e)**.5*net*np.exp(2j*np.pi*a*np.arange(n)/r)).real
rng=np.random.default_rng(18); env=np.sqrt(s.sosfiltfilt(s.butter(2,6,fs=r,output='sos'),out**2).clip(1e-14)); fr=s.sosfilt(s.butter(2,(3500,9000),btype='band',fs=r,output='sos'),rng.standard_normal(n)); out+=fr/fr.std()*env*10**(-15/20)
k=int(FD*r); g=np.linspace(0,np.pi/2,k); b=np.r_[out[k:-k],out[-k:]*np.cos(g)+out[:k]*np.sin(g)]; b*=10**(-26/20)/b.std(); assert abs(b).max()<1
ec=lambda f,v:wavfile.write(f'{O}/{f}',r,(v*32767).round().astype('<i2')); ec('crissement.wav',b)
for q in bil: print('%5d Hz : %.1f dB au-dessus du bruit voisin, niveau réel à bord %.1f dB'%q)
ro=x[int(582.5*r):int(592*r)]; print('roulement à bord %.1f dB ; boucle %.2f s, RMS %.1f, crête %.2f, saut au raccord %.4f (écart type entre échantillons %.4f)'%(20*np.log10(ro.std()),len(b)/r,20*np.log10(b.std()),abs(b).max(),abs(b[0]-b[-1]),np.diff(b).std()))
# à écouter : 1 le vrai passage, 2 le même filtré et remonté, 3 roulement de la maquette + crissement entrant puis sortant
ec('ecoute_1_vrai_passage.wav',ro*.5/abs(ro).max()); fi=s.sosfilt(s.butter(4,(4500,7100),btype='band',fs=r,output='sos'),ro); ec('ecoute_2_vrai_passage_aigus_remontes.wav',fi*.5/abs(fi).max())
_,u=wavfile.read(D+'/boucles/run_60_1.wav'); u=u/32768.*10**(-.4/20)*.8; N=12*r; mix=np.resize(u,N)+np.resize(b,N)*np.interp(np.arange(N)/r,[2.5,3.5,8.5,9.5],[0,1,1,0]); ec('ecoute_3_dans_le_mod.wav',mix*min(1,.9/abs(mix).max()))
