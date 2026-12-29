"""MR6V : pose de la photo Commons SMR (3) à partir des cotes de flanc, puis lecture des roues dans le plan du rail proche."""
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
# (X,Z,u,v) en px affichés (image 2000x1500)
P=np.array([(-5.06,2.157,858,318),(-5.06,0,878,862),(-6,2.157,995,405),(-6,0,1021,880),(-6.94,2.157,1108,468),(-6.94,0,1137,895),
(-11.06,2.157,1404,643),(-11.06,0,1437,938),(-12,2.157,1447,670),(-12,0,1480,945),(-12.94,2.157,1490,694),(-12.94,0,1520,950),
(-14.525,2.157,1548,718),(-4.0,.828,650,577)],float)
def proj(t,X,Y,Z):
    R=Ro.from_rotvec(t[1:4]).as_matrix(); p=np.stack([X,Y,Z],1)@R.T+t[4:7]
    u=p[:,0]/p[:,2]; v=p[:,1]/p[:,2]; d=1+t[7]*(u*u+v*v); f=t[0]*1000
    return np.stack([1000+f*u*d,750+f*v*d],1)
def depth(t): return (np.stack([P[:,0],0*P[:,0],P[:,1]],1)@Ro.from_rotvec(t[1:4]).as_matrix().T+t[4:7])[:,2]
def res(t): return np.concatenate([np.minimum(depth(t)-.5,0)*1e4,(proj(t,P[:,0],0*P[:,0],P[:,1])-P[:,2:]).ravel(),[t[7]*20]])
best=None
for f in (1.3,1.5,1.8):
  for yaw in (-1.2,-.9,-.6,.6,.9,1.2):
    for pit in (-.2,0,.2):
      B=np.array([[-1,0,0],[0,0,-1],[0,-1,0]])  # flanc vu : X vers la gauche ; Y profondeur => signe ci-dessous
      B=np.array([[-1,0,0],[0,0,-1],[0,1,0]])   # repère indirect évité : on prend Y=-profondeur
      B=np.array([[-1,0,0],[0,0,-1],[0,-1,0]])
      R0=Ro.from_euler('xy',[pit,yaw]).as_matrix()@B
      C=np.array([-1,5,-.8]); t0=np.concatenate([[f],Ro.from_matrix(R0).as_rotvec(),-R0@C,[0]])
      s=least_squares(res,t0,loss='soft_l1',max_nfev=3000)
      if best is None or s.cost<best.cost: best=s
t=best.x; e=proj(t,P[:,0],0*P[:,0],P[:,1])-P[:,2:]
R=Ro.from_rotvec(t[1:4]).as_matrix(); C=-R.T@t[4:7]
print('rms',np.sqrt((e**2).sum(1).mean()),'f',t[0]*1000,'k',t[7],'cam',C); print(np.round(e,1))
def ray(u,v):
    from scipy.optimize import brentq
    f=t[0]*1000; a=np.array([(u-1000)/f,(v-750)/f]); q=a.copy()
    for _ in range(20): q=a/(1+t[7]*(q@q))
    return R.T@np.array([q[0],q[1],1])
def at_y(u,v,Y): d=ray(u,v); k=(Y-C[1])/d[1]; return C+k*d
o=lambda x,y:((2100+x/1.5)/2,(1850+y/1.5)/2)
Yw=-0.615; Yf=-(1.4+.785)
for n,p in dict(ax1_proche=(880,572),ax2_proche=(1235,527),ax1_loin=(315,585),ax2_loin=(722,550),car2_ax=(1632,487),haut_roue1=(880,185)).items():
    print(n,np.round(at_y(*o(*p),Yf if 'loin' in n else Yw),3))
