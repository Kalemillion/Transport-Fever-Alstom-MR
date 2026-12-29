"""MR6V : étalonnage caméra (pose+focale+k1) sur photo Commons 'SMR de Champigny (4)' ; flanc supposé plan.
Échelle : entraxe D1-D3 = 12,00 m (SGP 2020 : entraxe constant ≈ 6 m). X vers l'avant, Z vers le haut."""
import numpy as np
from scipy.optimize import least_squares
Q={1:(0,1450,1.85),2:(950,1300,1.8),3:(1950,1250,1.85),4:(2750,1120,1.6)}
def px(q,x,y): ox,oy,s=Q[q]; return (x/s+ox,y/s+oy)
P=[ # (X, Z, q, x, y)
('D1a','T',4,95,298),('D1a','B',4,122,788),('D1a','G',4,133,993),('D1a','S',4,145,1102),
('D1c','T',4,463,262),('D1c','B',4,497,757),('D1c','G',4,513,975),
('D1b','T',4,860,218),('D1b','B',4,907,735),('D1b','G',4,930,957),('D1b','S',4,940,1073),
('CAB','T',4,1237,178),('CAB','S',4,1335,1060),
('D2a','T',2,1197,243),('D2a','B',2,1183,705),('D2a','G',2,1182,897),('D2a','S',2,1182,1000),
('D2c','T',2,1487,214),('D2c','B',2,1479,690),('D2c','S',2,1481,987),
('D2b','T',2,1789,180),('D2b','B',2,1785,667),('D2b','S',2,1792,977),
('D3a','T',1,1382,140),('D3a','B',1,1338,553),('D3a','G',1,1333,723),('D3a','S',1,1330,818),
('D3c','T',1,1604,119),('D3c','B',1,1568,541),('D3c','S',1,1557,808),
('D3b','T',1,1836,95),('D3b','B',1,1800,523),('D3b','S',1,1793,800),
('D4a','T',1,152,268),('D4a','B',1,100,640),('D4a','S',1,86,875),
('D4c','T',1,323,257),('D4c','B',1,275,628),('D4c','S',1,258,866),
('D4b','T',1,500,238),('D4b','B',1,453,612),('D4b','S',1,437,857),
('E1','T',1,1023,172),('E1','B',1,973,578),('E1','S',1,963,840),
('E2','T',1,828,200),('E2','B',1,772,597),('E2','S',1,765,855),
('w0a','wt',1,1118,225),('w0a','wb',1,1085,535),('w0b','wt',1,1250,215),('w0b','wb',1,1215,527),
('w1a','wt',2,203,405),('w1a','wb',2,178,735),('w1b','wt',2,543,373),('w1b','wb',2,520,713),
('w2a','wt',2,663,360),('w2a','wb',2,645,703),('w2b','wt',2,1036,325),('w2b','wb',2,1018,677),
('w3a','wt',3,172,330),('w3a','wb',3,175,718),('w3b','wt',3,650,285),('w3b','wb',3,655,688),
('w4a','wt',3,823,268),('w4a','wb',3,835,673),('w4b','wt',3,1362,210),('w4b','wb',3,1378,637),
('g1a','gt',4,147,370),('g1a','gb',4,170,738),('g1b','gt',4,435,343),('g1b','gb',4,460,716)]
xs=sorted({p[0] for p in P}); zs=sorted({p[1] for p in P}); O=np.array([px(*p[2:]) for p in P])
ix=[xs.index(p[0]) for p in P]; iz=[zs.index(p[1]) for p in P]; top=np.array([1.0 if p[1]=='T' else 0 for p in P])
X0=dict(D1c=0,D2c=-6,D3c=-12,D4c=-18,CAB=2,E1=-14.5,E2=-15.5,w0a=-14.2,w0b=-13.6,w1a=-10.4,w1b=-9.2,w2a=-8.7,w2b=-7.4,w3a=-4.6,w3b=-3.3,w4a=-2.8,w4b=-1.5,g1a=-.8,g1b=-.1)
for d in '1234':
    X0[f'D{d}a']=X0[f'D{d}c']-1; X0[f'D{d}b']=X0[f'D{d}c']+1
Z0=dict(S=0,G=.45,B=1.0,wb=1.1,gb=1.15,gt=2.1,wt=2.15,T=2.35)
from scipy.spatial.transform import Rotation as Ro
def proj(t,X,Z,Y):
    f,k=t[0]*1000,t[1]; R=Ro.from_rotvec(t[2:5]).as_matrix(); p=np.stack([X,Y,Z],1)@R.T+t[5:8]
    u=p[:,0]/p[:,2]; v=p[:,1]/p[:,2]; r=u*u+v*v; d=1+k*r
    return np.stack([2000+f*u*d,1500+f*v*d],1)
nx,nz=len(xs),len(zs)
def unpack(t): return t[9:9+nx],t[9+nx:]
def res(t):
    X,Z=unpack(t); r=(proj(t,X[ix],Z[iz],t[8]*top)-O).ravel()
    return np.concatenate([r,[ (X[xs.index('D1c')])*1e4,(X[xs.index('D3c')]+12)*1e4,Z[zs.index('S')]*1e4, t[1]*20/0.05*0.05, t[8]/0.04]])
best=None
for f0 in (2.6,3.0,3.6):
  for yaw in (-0.3,-0.6,-0.9):
    # caméra : axe x image ~ +X, y image ~ -Z, profondeur ~ +Y(loin)
    B=np.array([[1,0,0],[0,0,-1],[0,1,0]]); R0=Ro.from_euler('y',yaw).as_matrix()@B
    C=np.array([-1.5,-12,-1.0]); t0=np.concatenate([[f0,0],Ro.from_matrix(R0).as_rotvec(),-R0@C,[0],[X0[k] for k in xs],[Z0[k] for k in zs]])
    s=least_squares(res,t0,loss='soft_l1',f_scale=2,max_nfev=4000)
    if best is None or s.cost<best.cost: best=s
s=best; X,Z=unpack(s.x); r=(proj(s.x,X[ix],Z[iz],s.x[8]*top)-O)
print('rms px',np.sqrt((r**2).sum(1).mean()),'f(px)',s.x[0]*1000,'k1',s.x[1],'dy haut',s.x[8])
R=Ro.from_rotvec(s.x[2:5]).as_matrix(); print('caméra (X,Y,Z)',-R.T@s.x[5:8])
J=s.jac; cov=np.linalg.pinv(J.T@J)*2.0; sd=np.sqrt(np.diag(cov))
XX={k:v for k,v in zip(xs,X)}; ZZ={k:v for k,v in zip(zs,Z)}
for i,k in enumerate(xs): print(f'{k:4s}{X[i]:9.3f} ±{sd[9+i]:.3f}')
for i,k in enumerate(zs): print(f'Z {k:3s}{Z[i]:8.3f} ±{sd[9+nx+i]:.3f}')
print('2 vantaux',[round(XX[f'D{d}b']-XX[f'D{d}a'],3) for d in '1234'],'interc.',round(XX['E1']-XX['E2'],3),'D1->cab',round(XX['CAB'],3))
