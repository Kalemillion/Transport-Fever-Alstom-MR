"""Orthophoto MRV (plan du flanc) à 60 px/m, repère X depuis le centre de rame, Z depuis le rail."""
exec(open('meas/mrv_side.py',encoding='utf8').read().split("for p in (4.90")[0])
import cv2
im=cv2.imread('off/5fe13334.jpg'); S=100;p=4.60;ppm=149.8
u=np.arange(600,7700.); Xu=g(u)*p
X=np.arange(-23.5,23.5,1/S); U=np.interp(X,Xu,u); Z=np.arange(4.6,-.3,-1/S); V=3030-Z*ppm
mu,mv=np.meshgrid(U,V); o=cv2.remap(im,mu.astype('f4'),mv.astype('f4'),cv2.INTER_AREA)
cv2.imwrite('meas/mrv_ortho_raw.png',o)
for x in range(-23,24): i=int((x+23.5)*S); cv2.line(o,(i,0),(i,o.shape[0]),(0,0,255) if x%5==0 else (0,200,255),1); cv2.putText(o,str(x),(i+3,14),0,.5,(0,0,255),1)
for z in np.arange(0,4.6,.5): y=int((4.6-z)*S); cv2.line(o,(0,y),(o.shape[1],y),(0,200,255),1); cv2.putText(o,f'{z:.1f}',(3,y-3),0,.45,(0,0,255),1)
for i in range(3): cv2.imwrite(f'meas/rv{i}.png',o[:,int(i*1567):int((i+1)*1567)])
