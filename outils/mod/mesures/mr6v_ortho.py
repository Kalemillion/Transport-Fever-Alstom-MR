exec(open('meas/mr6v_side.py',encoding='utf8').read())
import cv2,glob
np.save('meas/mr6v_cam.npy',s.x[:9])
f=[x for x in glob.glob('photos/*SMR*') if '(4)' in x][0]
im=cv2.imdecode(np.fromfile(f,np.uint8),1); print(im.shape)
S=110; x0,x1,z0,z1=-20.5,4.5,-1.6,3.2
W,H=int((x1-x0)*S),int((z1-z0)*S)
gx,gz=np.meshgrid(x0+(np.arange(W)+.5)/S, z1-(np.arange(H)+.5)/S)
q=proj(s.x,gx.ravel(),gz.ravel(),np.zeros(W*H)).reshape(H,W,2).astype(np.float32)
o=cv2.remap(im,q[...,0],q[...,1],cv2.INTER_AREA)
cv2.imwrite('meas/mr6v_ortho_raw.png',o)
for x in range(-20,5):
    cv2.line(o,(int((x-x0)*S),0),(int((x-x0)*S),H),(0,0,255) if x%5==0 else (0,200,255),1); cv2.putText(o,str(x),(int((x-x0)*S)+3,14),0,.45,(0,0,255),1)
for z in np.arange(-1.5,3.2,.5):
    y=int((z1-z)*S); cv2.line(o,(0,y),(W,y),(0,200,255),1); cv2.putText(o,f'{z:.1f}',(3,y-3),0,.45,(0,0,255),1)
cv2.imwrite('meas/mr6v_ortho.png',o)
cv2.imwrite('meas/o1.png',o[:, :W//2]); cv2.imwrite('meas/o2.png',o[:, W//2:])
