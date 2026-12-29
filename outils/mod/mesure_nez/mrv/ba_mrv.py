"""Ajustement de faisceau du nez MRV sur P015, P016, P018 (même rame, tête 04). Repère voiture : X vers le nez (0 = porte 2), Y + à gauche, Z 0 = rail."""
import numpy as np, json
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
W=dict(P015=(1366,2048),P016=(3000,2000),P018=(1920,1280)); ZN=dict(T=3.23,B=1.92,G=1.34,S=1.10,F=.94); CB=7.02
a=lambda u,v:(1060+u/2.9,680+v/2.9); b=lambda u,v:(1060+u/2.9,1130+v/2.9); c=lambda u,v:(380+u/2.7,900+v/2.7)
FL=[(CB,'T',*a(1768,38)),(CB,'B',*b(1712,178)),(CB,'G',*b(1738,828)),(CB,'S',*b(1750,1108)),(CB,'F',*b(1754,1292)),(5.525,'T',*a(934,285)),(5.525,'B',*b(872,200)),(5.525,'G',*b(887,755)),(5.525,'S',*b(896,990)),(4.6,'T',*a(500,403)),(4.6,'B',*b(436,212)),(4.6,'G',*b(445,714)),(4.6,'S',*b(452,925)),(3.675,'T',*a(138,503)),(3.675,'B',*b(69,222)),(3.675,'G',*b(78,688)),(3.675,'S',*b(83,883)),(.925,'T',*c(1230,92)),(.925,'B',*c(1166,860)),(.925,'G',*c(1168,1195)),(.925,'S',*c(1172,1345)),(0,'T',*c(1040,148)),(0,'B',*c(985,864)),(0,'G',*c(984,1180)),(0,'S',*c(987,1318)),(-.925,'T',*c(878,187)),(-4.6,'T',*c(374,330)),(-7.11,'T',*c(135,380)),(-7.11,'F',*c(80,1260))]
h8=lambda u,v:(690+u/3,330+v/3); b8=lambda u,v:(690+u/3,700+v/3); h6=lambda u,v:(1640+u/2.4,500+v/2.4); b6=lambda u,v:(1640+u/2.1,1060+v/2.1); h5=lambda u,v:(215+u/2.7,750+v/2.7); b5=lambda u,v:(215+u/2.7,1220+v/2.7); n_=None
NZ=dict( # nom : photo : (droite y<0, gauche y>0)
 haut_fin=dict(P018=(h8(201,338),h8(1576,331)),P016=(h6(513,338),n_),P015=(h5(272,303),h5(1637,348))),
 cote_haut=dict(P018=(h8(175,386),h8(1606,379)),P016=(h6(480,393),n_),P015=(h5(240,350),h5(1668,395))),
 cote_bas_e=dict(P018=(b8(168,265),b8(1593,268)),P016=(b6(572,287),n_),P015=(h5(250,1347),h5(1690,1357))),
 cote_bas_i=dict(P018=(b8(190,238),b8(1570,240)),P016=(b6(611,253),n_),P015=(h5(280,1317),h5(1668,1327))),
 barre_e=dict(P018=(b8(185,302),b8(1577,312)),P016=(b6(607,335),n_),P015=(b5(272,122),b5(1681,128))),
 barre_i=dict(P018=(b8(210,276),b8(1550,281)),P016=(b6(652,297),n_),P015=(b5(303,82),b5(1652,93))),
 feu_e=dict(P018=(b8(372,507),b8(1376,507)),P016=(b6(911,547),b6(1553,540)),P015=(b5(497,301),b5(1505,307))),
 feu_i=dict(P018=(b8(485,507),b8(1254,508)),P016=(b6(1013,547),b6(1512,540)),P015=(b5(611,301),b5(1396,305))),
 vitre_h=dict(P018=(h8(290,378),h8(1483,370)),P016=(h6(625,408),n_),P015=(h5(372,352),h5(1562,380))),
 vitre_m=dict(P018=(h8(143,825),h8(1637,830)),P016=(h6(460,965),n_),P015=(h5(205,795),h5(1697,845))),
 vitre_b=dict(P018=(h8(245,1162),h8(1520,1162)),P016=(h6(755,1400),n_),P015=(h5(340,1122),h5(1612,1140))),
 menton=dict(P018=(b8(512,858),b8(1225,862)),P016=(b6(1095,932),b6(1550,888)),P015=(b5(655,663),n_)))
PH=list(W); NN=list(NZ); lv=list(ZN)
def proj(c,X,wh):
    R=Ro.from_rotvec(c[:3]).as_matrix(); p=X@R.T+c[3:6]; u=p[:,0]/p[:,2]; v=p[:,1]/p[:,2]; r=u*u+v*v; d=1+c[7]*r; f=c[6]*1000; return np.stack([wh[0]/2+f*u*d,wh[1]/2+f*v*d],1)
obs=[(1,0,(x,lv.index(n)),-1,u,v) for x,n,u,v in FL]+[(i,1,j,s,*q) for i,p in enumerate(PH) for j,n in enumerate(NN) for s,q in zip((-1,1),NZ[n][p]) if q]
nc=24; ny=5; I=np.array([o[0] for o in obs]); UV=np.array([o[4:6] for o in obs]); ech=np.array([max(W[PH[i]])/3000 for i in I])
def X3(t):
    yl,zl,A=t[nc:nc+5],t[nc+5:nc+10],t[nc+10:].reshape(-1,3); return np.array([(j[0],s*yl[j[1]],zl[j[1]]) if ty==0 else A[j]*[1,s,1] for i,ty,j,s,*_ in obs])
def res(t,brut=0):
    X=X3(t); r=np.zeros((len(obs),2))
    for i,p in enumerate(PH): m=I==i; r[m]=proj(t[8*i:8*i+8],X[m],W[p])-UV[m]
    if brut: return r
    yl,zl=t[nc:nc+5],t[nc+5:nc+10]; return np.r_[(r/ech[:,None]/1.5).ravel(),(yl[1]-1.25)/.002,(yl-[1.2,1.25,1.25,1.23,1.2])/.05,(zl-list(ZN.values()))/.02,[t[8*i+7]/.05 for i in range(3)]]
def cam0(C,cible,f): C=np.array(C,float); z=np.array(cible)-C; z/=np.linalg.norm(z); x=np.cross(z,[0,0,1]); x/=np.linalg.norm(x); R=np.stack([x,np.cross(z,x),z]); return [*Ro.from_matrix(R).as_rotvec(),*(-R@C),f,0]
if __name__=='__main__':
    n0=dict(haut_fin=(7.7,.9,3.4),cote_haut=(7.7,.97,3.3),cote_bas_e=(7.8,.95,1.9),cote_bas_i=(7.8,.92,1.92),barre_e=(7.8,.93,1.85),barre_i=(7.8,.9,1.87),feu_e=(7.9,.7,1.55),feu_i=(7.9,.5,1.55),vitre_h=(7.7,.85,3.2),vitre_m=(7.6,1.05,2.8),vitre_b=(7.8,.9,2.2),menton=(8.3,.5,1.1)); best=None; rng=np.random.default_rng(1)
    C0=dict(P015=(13,.5,1.2),P016=(11.5,-4.5,1.6),P018=(14,-.2,1.6)); f0=dict(P015=1.6,P016=2.2,P018=1.9)
    for it in range(14):
        t=[]
        for p in PH: k=np.exp(rng.normal(0,.3*(it>0))); C=np.array(C0[p]); C=np.array([7,0,1.6])+(C-[7,0,1.6])*k+rng.normal(0,.3*(it>0),3); t+=cam0(C,(7,-.0 if p!='P016' else -1.2,1.9),f0[p]*k)
        t=np.array(t+[1.2,1.25,1.25,1.23,1.2]+list(ZN.values())+[v for n in NN for v in n0[n]]); s=least_squares(res,t,loss='soft_l1',f_scale=2,x_scale='jac',max_nfev=500); print(it,round(s.cost,1),end=' | ')
        if best is None or s.cost<best.cost: best=s
    s=best; t=s.x; r=res(t,1); e=np.hypot(*r.T)/ech; sd=np.sqrt(np.diag(np.linalg.pinv(s.jac.T@s.jac)))*1.5
    for i,p in enumerate(PH): q=t[8*i:8*i+8]; R=Ro.from_rotvec(q[:3]).as_matrix(); print('\n',p,'C',(-R.T@q[3:6]).round(2),'f',q[6].round(3),'k1',q[7].round(3),'rms px/3000',np.sqrt((e[I==i]**2).mean()).round(2),end='')
    print('\ny',dict(zip(lv,t[nc:nc+5].round(3))),'z',t[nc+5:nc+10].round(3)); [print(f'{n:11s}',x.round(3),'±',d.round(3)) for n,x,d in zip(NN,t[nc+10:].reshape(-1,3),sd[nc+10:].reshape(-1,3))]
    print([(PH[o[0]],NN[o[2]] if o[1] else (o[2][0],lv[o[2][1]]),o[3],x.round(1)) for o,x in sorted(zip(obs,e),key=lambda q:-q[1])[:14]]); json.dump({p:t[8*i:8*i+8].tolist() for i,p in enumerate(PH)},open('cams.json','w'))
