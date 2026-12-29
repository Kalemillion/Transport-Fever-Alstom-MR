import numpy as np, sys
from PIL import Image
from scipy.ndimage import gaussian_filter as gf, zoom
import json
S=__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/../'; C=json.load(open(S+'entrees/cameras_MR.json',encoding='utf8'))['cameras']
from scipy.spatial.transform import Rotation as Ro
import glob,os
def ph(p): return [f for f in glob.glob('ph/*') if p in f][0]
def pr(c,X): q=Ro.from_rotvec(c['rotvec']).as_matrix()@np.array(X)+c['t']; u,v=q[0]/q[2],q[1]/q[2]; f=c['f_milliers_px']*1000; return np.array([c['taille'][0]/2+f*u,c['taille'][1]/2+f*v]),q[2],f
def dist(c,X):
    q=Ro.from_rotvec(c['rotvec']).as_matrix()@np.array(X)+c['t']; u,v=q[0]/q[2],q[1]/q[2]; return c['f_milliers_px']*1000*c['k1']*(u*u+v*v)*np.array([u,v])
for p,sy in (('P005',1),('P008',-1)):
    c=C[p]; W,H=c['taille']; a=np.asarray(Image.open(ph(p)).convert('L').resize((4000,round(4000*H/W)),Image.LANCZOS),float); r=Image.open(f'm4/{p}.png'); bg=Image.new('RGBA',r.size,(120,120,120,255)); r=np.asarray(Image.alpha_composite(bg,r.convert('RGBA')).convert('L'),float); k=4000/W
    g=lambda i:np.hypot(gf(i,1.2,(0,1)),gf(i,1.2,(1,0)))
    A,R=g(a),g(r)
    for n,x0,x1 in (('v1 petite baie',-8.10,-7.42),('v1 porte 1',-6.95,-5.05),('v2 petite baie av',-10.60,-9.90),('v2 porte 3',-12.95,-11.05),('v2 baie 3.2-4.5',-14.85,-13.4),('v2 baie 1.5-2.8',-16.6,-15.15),('v2 porte 2',-18.95,-17.05),('v2 petite baie ar',-26.1,-25.4),('v3 petite baie av',-28.6,-27.9),('v3 porte 3',-30.95,-29.05)):
        q=[pr(c,(x,sy*1.36,z)) for x in (x0,x1) for z in (1.95,3.15)]; u=np.array([t[0] for t in q])*k; z=np.mean([t[1] for t in q]); f=q[0][2]*k; l,t=np.floor(u.min(0)).astype(int); rr,b=np.ceil(u.max(0)).astype(int); M=40
        if l<M or rr>4000-M or rr-l<12: print(p,n,'hors champ'); continue
        T=R[t:b,l:rr]; T=(T-T.mean())/T.std(); best=(-9,)
        for dy in range(-25,26):
            for dx in range(-M,M+1): w=A[t+dy:b+dy,l+dx:rr+dx]; s=((w-w.mean())/w.std()*T).mean(); best=max(best,(s,dx,dy))
        dd=dist(c,((x0+x1)/2,sy*1.36,2.55))*k; ex=(best[1]-dd[0])*(x1-x0)*1000/(rr-l); ez=(best[2]-dd[1])*z/f*1000; print(p,n,'distorsion px',dd.round(1),'ECART long. %.0f mm, vertical %.0f mm'%(ex,ez),'corr %.2f'%best[0],'dx,dy px',best[1:],'mm/px %.1f'%(z/f*1000),'vertical mm %.0f'%(best[2]*z/f*1000),'largeur px',rr-l,'long. mm %.0f'%(best[1]*(x1-x0)*1000/(rr-l)))
