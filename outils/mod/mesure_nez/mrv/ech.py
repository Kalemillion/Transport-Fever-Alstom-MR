import numpy as np, ba_mrv as B
from scipy.optimize import least_squares
# mêmes observations ; positions longitudinales du flanc libres (échelle fixée par la seule largeur officielle de 2,50 m et les hauteurs)
xs=sorted({o[2][0] for o in B.obs if o[1]==0}); n=len(xs); C=__import__('json').load(open('cams.json')); t0=np.r_[[v for p in B.PH for v in C[p]],[1.2,1.25,1.25,1.23,1.2],list(B.ZN.values())]
A0=[(7.485,.967,3.37),(7.476,1.009,3.304),(7.678,.966,1.904),(7.708,.93,1.941),(7.711,.94,1.846),(7.746,.899,1.89),(7.928,.654,1.591),(7.962,.504,1.591),(7.528,.836,3.304),(7.472,1.044,2.67),(7.724,.858,2.193),(8.043,.457,1.14)]
t0=np.r_[t0,np.ravel(A0)]; m=len(t0); obs0=list(B.obs)
def res(v,sz=.02):
    q=dict(zip(xs,v[m:])); B.obs[:]=[(o[0],0,(q[o[2][0]],o[2][1]),*o[3:]) if o[1]==0 else o for o in obs0]; r=B.res(v[:m]).copy(); return np.r_[r,(v[m+xs.index(0)])/.001,(q[5.525]-q[3.675]-1.85)/.03]
s=least_squares(res,np.r_[t0,xs],loss='soft_l1',f_scale=2,x_scale='jac',max_nfev=400); J=np.linalg.pinv(s.jac.T@s.jac); sd=np.sqrt(np.diag(J))*1.5
print('coût',s.cost.round(1)); [print(f'{a:7.3f} -> {b:7.3f} ± {c:.3f}') for a,b,c in zip(xs,s.x[m:],sd[m:])]; print('z',s.x[29:34].round(3),'y',s.x[24:29].round(3)); [print(f'{k:11s}',x.round(3)) for k,x in zip(B.NN,s.x[34:m].reshape(-1,3))]
