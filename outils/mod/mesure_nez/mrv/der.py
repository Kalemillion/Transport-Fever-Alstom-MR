import numpy as np
from surf_mrv import *
from ba_mrv import *
from traces import MAIN
from surf_mrv import rayon, proj
np.set_printoptions(suppress=True,precision=3,linewidth=200)
def plan(p,uv,n,d): o,r=rayon(p,uv); n=np.array(n,float); return o+r*((d-o@n)/(r@n))[:,None]
print('joint x=7.035 (y,z)'); print(plan('P016',MAIN['joint']['P016'],(1,0,0),7.035)[:,1:].tolist())
o,r=rayon('P018',MAIN['levre']['P018']); n=np.cross(r[1],r[4]); n/=np.linalg.norm(n); print('lèvre'); print(plan('P016',MAIN['levre']['P016'],n,o@n)); print('P018 -> z=',[plan('P018',MAIN['levre']['P018'],(1,0,0),x)[:,1:].round(3).tolist() for x in (8.1,8.5)])
def tri(*ob):
    A=np.zeros((3,3)); b=np.zeros(3)
    for p,uv in ob: o,d=rayon(p,[uv]); d=d[0]/np.linalg.norm(d); M=np.eye(3)-np.outer(d,d); A+=M; b+=M@o
    X=np.linalg.solve(A,b); return X.round(3),[float(np.hypot(*(proj(p,X[None])[0]-uv)).round(1)) for p,uv in ob]
print('pointe g.',tri(('P016',b6(1753,863)),('P018',b8(1735,862)))); print('pointe g. haute',tri(('P016',b6(1583,738)),('P018',b8(1735,600))))
print('essuie',tri(('P018',b8(483,222)),('P016',b6(990,250)),('P015',h5(607,1290))))
# absorbeurs, attelage, coffret
for n,q in dict(att_vis_haut=(('P018',b8(823,1126)),('P016',b6(1754,1190)),('P015',b5(1049,887))),att_point=(('P018',b8(847,1364)),('P016',b6(1779,1433)),('P015',b5(1072,1133))),att_cote_d=(('P018',b8(642,1200)),('P016',b6(1650,1255)),('P015',b5(862,942))),elec_hd=(('P018',b8(684,1428)),('P016',b6(1622,1495))),elec_hg=(('P018',b8(1030,1420)),('P016',b6(1833,1490))),elec_bd=(('P018',b8(684,1540)),('P016',b6(1626,1612))),
  abs_d_hi=(('P018',b8(365,985)),('P015',b5(553,775))),abs_d_he=(('P016',b6(925,1097)),('P018',b8(90,985)),('P015',b5(230,762))),abs_d_he_b=(('P016',b6(930,1335)),('P018',b8(95,1180)),('P015',b5(232,1003))),abs_nerv_hi=(('P016',b6(1172,1097)),('P018',b8(345,985)),),abs_nerv_bi=(('P016',b6(1175,1290)),('P018',b8(350,1160)),),noir_coin=(('P016',b6(1145,995)),('P018',b8(515,890))),cof_hd=(('P018',b8(650,952)),('P015',b5(782,760)),('P016',b6(1150,1015))),cof_bg=(('P018',b8(988,1028)),('P015',b5(1125,836)),('P016',b6(1355,1072))),grille_hg=(('P018',b8(1215,900)),('P016',b6(1450,935))),grille_bd=(('P018',b8(1040,1003)),('P016',b6(1345,1010)),)).items(): print(n,tri(*q))
print('aile (sur peau: x inconnu) à y=-1.25'); print(plan('P016',MAIN['aile']['P016'],(0,1,0),-1.24)); print('aile bas'); print(plan('P016',MAIN['aile_bas']['P016'],(0,1,0),-1.24))
print('silhouettes P018 sur x=7.2'); print(plan('P018',MAIN['sil']['P018'],(1,0,0),7.1)[:,1:].tolist()); print('P015'); print(plan('P015',MAIN['sil']['P015'],(1,0,0),7.1)[:,1:].tolist())
