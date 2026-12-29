"""Contours de la tête MRV. Bord du masque, filet et barre : suivis automatiquement le long de rayons ; le reste : relevé à la main."""
import numpy as np, sys
from PIL import Image, ImageDraw
from ba_mrv import h8,b8,h6,b6,h5,b5
E=__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/../../../../references/photos/mrv/exterieur/'
CEN=dict(P015=(568,1105),P016=(2090,960),P018=(985,640))
def rayons(p,n=120):
    im=np.asarray(Image.open(E+p+'.jpg').convert('RGB'),float); k=3 if p=='P016' else 1.4; im=np.asarray(Image.open(E+p+'.jpg').convert('RGB').resize([round(v) for v in Image.open(E+p+'.jpg').size]),float); c=np.array(CEN[p],float); R=dict(ext=[],led_e=[],led_i=[])
    for a in np.linspace(0,2*np.pi,n,endpoint=False):
        d=np.array([np.cos(a),np.sin(a)]); t=np.arange(150 if p!='P016' else 200,520 if p!='P016' else 640,.5); q=c+d*t[:,None]; q=q[(q>3).all(1)&(q[:,0]<im.shape[1]-4)&(q[:,1]<im.shape[0]-4)]; x,y=q[:,0],q[:,1]; i,j=x.astype(int),y.astype(int); f,g=(x-i)[:,None],(y-j)[:,None]
        s=im[j,i]*(1-f)*(1-g)+im[j,i+1]*f*(1-g)+im[j+1,i]*(1-f)*g+im[j+1,i+1]*f*g; w=5; s=np.stack([np.convolve(s[:,z],np.ones(w)/w,'same') for z in range(3)],1); L=s.mean(1); bl=(s[:,2]-s[:,0]>38)&(s[:,2]>75)
        # bleu continu après noir : le premier passage noir (≥ 5 px) -> bleu (≥ 9 px)
        best=None
        for m in range(14,len(L)-24):
            if bl[m:m+20].all() and (L[m-14:m-4]<62).mean()>.75: best=m; break
        if best is None: continue
        R['ext'].append((*q[best],a))
        br=(s[:,0]>150); lo=max(0,best-(120 if p!='P016' else 170)); ii=[m for m in range(lo,best) if br[m]]
        if ii:
            fin=ii[-1]; deb=fin
            while deb>lo and br[deb-1]: deb-=1
            if 4<fin-deb<130: R['led_e'].append((*q[fin],a)); R['led_i'].append((*q[deb],a))
    return R
M=lambda f,P:[f(*q) for q in P]
MAIN=dict(
 bleu_bas=dict(P018=M(b8,[(60,440),(120,530),(185,600),(270,665),(370,703),(480,712),(700,713),(930,714),(1200,712),(1370,706),(1450,690),(1540,640),(1630,560),(1700,440)]),P016=M(b6,[(36,277),(130,277),(170,290),(230,330),(340,400),(450,480),(560,560),(660,635),(760,700),(860,750),(940,768),(1100,768),(1280,760),(1440,752),(1580,738)])),
 bleu_haut=dict(P018=M(h8,[(95,330),(130,280),(170,230),(210,195),(300,165),(430,148),(630,133),(930,127),(1200,135),(1400,148),(1530,165),(1600,200),(1650,250),(1690,320)]),P016=M(h6,[(90,345),(250,320),(330,275),(400,210),(450,160),(510,138),(600,135),(700,140),(865,155),(1105,210),(1285,265),(1400,310),(1500,365)])),
 aile=dict(P016=M(b6,[(58,757),(130,770),(232,815),(340,875),(493,950),(600,1003)])),aile_bas=dict(P016=M(b6,[(65,1097),(150,1112),(232,1118),(300,1105),(450,1050),(590,1000)])),
 levre=dict(P016=M(b6,[(650,965),(780,945),(950,935),(1095,932),(1550,888),(1753,863)]),P018=M(b8,[(30,860),(300,858),(512,858),(1225,862),(1450,863),(1735,862)])),
 joint=dict(P016=M(h6,[(200,105),(150,200),(100,310),(80,370),(78,470),(72,600),(62,900),(55,1000),(45,1250),(38,1430)])+M(b6,[(36,277),(40,430),(46,600),(52,750),(62,900),(65,1095)])),
 sil=dict(P018=M(h8,[(180,170),(240,110),(330,65),(450,42),(630,33),(800,30),(1000,30),(1200,35),(1400,50),(1500,68),(1560,100),(1620,170),(1690,290)]),P016=M(h6,[(215,75),(300,38),(400,25),(500,25),(600,30),(750,55),(1000,110),(1200,165),(1350,230),(1450,300),(1530,390)]),P015=M(h5,[(250,145),(300,90),(370,58),(500,40),(700,30),(850,32),(1040,38),(1270,60),(1450,85),(1540,110)])),
 vit=dict(P018=M(h8,[(290,378),(600,368),(930,356),(1200,362),(1483,370),(1530,450),(1590,610),(1637,790),(1634,850),(1580,1010),(1520,1162),(900,1162),(245,1162),(190,1010),(143,870),(143,810),(190,620),(240,470)]),P016=M(h6,[(625,408),(700,412),(900,435),(1105,465),(1300,510),(460,965),(500,820),(560,600),(755,1400),(600,1180)])))
if __name__=='__main__':
    import json; T={}
    for p in CEN: R=rayons(p); T[p]=R; print(p,{k:len(v) for k,v in R.items()})
    json.dump(T,open('traces.json','w'))
    for p,(b,k) in dict(P018=((690,330,1290,1100),2),P016=((1640,480,2500,1600),1.4),P015=((215,750,905,1500),2)).items():
        im=Image.open(E+p+'.jpg').convert('RGB').crop(b); im=im.resize((int(im.width*k),int(im.height*k)),3); d=ImageDraw.Draw(im)
        for n,co in (('ext','yellow'),('led_e','lime'),('led_i','magenta')):
            for x,y,a in T[p][n]: u,v=(x-b[0])*k,(y-b[1])*k; d.ellipse([u-3,v-3,u+3,v+3],outline=co)
        for n,co in zip(MAIN,('white','orange','red','red','cyan','black','red','lime')):
            for x,y in MAIN[n].get(p,[]): u,v=(x-b[0])*k,(y-b[1])*k; d.line([u-5,v,u+5,v],fill=co); d.line([u,v-5,u,v+5],fill=co)
        im.save(f'tr_{p}.jpg',quality=90)
