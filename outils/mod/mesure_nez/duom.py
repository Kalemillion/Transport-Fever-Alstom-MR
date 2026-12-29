"""Rayon depuis un pixel affiché d'un duo (panneau photo) vers un plan y ou x."""
import numpy as np, json
from scipy.spatial.transform import Rotation as Ro
C=json.load(open('../entrees/cameras_MR.json',encoding='utf8'))['cameras']
def ray(p,u,v):
    c=C[p]; W,H=c['taille']; f=c['f_milliers_px']*1000; R=Ro.from_rotvec(c['rotvec']).as_matrix(); return -R.T@np.array(c['t']),np.array([(u-W/2)/f,(v-H/2)/f,1])@R
def duo(p,box,pts,ax,val,disp):
    W,H=C[p]['taille']; s=(box[2]-box[0])*W/1250; r=[]
    for x,y in pts: o,d=ray(p,box[0]*W+x*disp*s,box[1]*H+y*disp*s); q=o+d*(val-o[ax])/d[ax]; r.append([round(float(t),3) for t in q])
    return r
