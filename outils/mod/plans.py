"""Génère les plans SVG (unité interne : cm réel ; impression à l'échelle 1:50) et leurs aperçus PNG."""
import os, sys, html
import geometrie as G, formes as F, donnees as D
O=os.path.join(G.RACINE,'plans'); ECH=50
BL,BC,GR,TO='#5B95DB','#F4F4F2','#A3A5A9','#E4E6E8'   # couleurs de travail, non officielles
CO=dict(bleu='#2F7EC4',rouge='#C8202F',vert='#8DC63F')
ST=dict(ok='stroke="#111" stroke-width="1.6"',est='stroke="#1d5fc4" stroke-width="1.6" stroke-dasharray="9 5"',hyp='stroke="#c4301d" stroke-width="1.6" stroke-dasharray="2 5"',fin='stroke="#555" stroke-width="0.8"')
class P:
    def __init__(s,w,h,titre,sous=''):
        s.w,s.h=w,h; s.o=[]; s.t(40,48,titre,30,b=1); s.t(40,80,sous,17,'#444')
    def a(s,x): s.o.append(x)
    def r(s,x,y,w,h,f='none',st='ok',rx=0): s.a(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{f}" {ST.get(st,st)}/>')
    def p(s,pts,f='none',st='ok',c=1): s.a(f'<path d="M'+' L'.join(f'{x:.1f} {y:.1f}' for x,y in pts)+(' Z' if c else '')+f'" fill="{f}" {ST.get(st,st)} stroke-linejoin="round"/>')
    def l(s,a,b,c,d,st='ok'): s.a(f'<line x1="{a:.1f}" y1="{b:.1f}" x2="{c:.1f}" y2="{d:.1f}" {ST.get(st,st)}/>')
    def c(s,x,y,r,f='none',st='ok'): s.a(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{f}" {ST.get(st,st)}/>')
    def t(s,x,y,m,z=15,col='#111',an='start',b=0,rot=0):
        s.a(f'<text x="{x:.1f}" y="{y:.1f}" font-family="Arial, Helvetica, sans-serif" font-size="{z}" fill="{col}" text-anchor="{an}"{" font-weight=\"bold\"" if b else ""}{f" transform=\"rotate({rot} {x:.1f} {y:.1f})\"" if rot else ""}>{html.escape(str(m))}</text>')
    def cote(s,x1,x2,y,m,st='ok',z=14):
        col={'ok':'#111','est':'#1d5fc4','hyp':'#c4301d'}[st]; k=f'stroke="{col}" stroke-width="1"'
        s.l(x1,y,x2,y,k); [s.l(x,y-7,x,y+7,k) for x in (x1,x2)]; s.t((x1+x2)/2,y-6,m,z,col,'middle')
    def coteV(s,y1,y2,x,m,st='ok',z=14):
        col={'ok':'#111','est':'#1d5fc4','hyp':'#c4301d'}[st]; k=f'stroke="{col}" stroke-width="1"'
        s.l(x,y1,x,y2,k); [s.l(x-7,y,x+7,y,k) for y in (y1,y2)]; s.t(x-6,(y1+y2)/2,m,z,col,'middle',rot=-90)
    def legende(s,y=None):
        y=y or s.h-26; x=40
        for st,m in (('ok','confirmé, recoupé ou mesuré'),('est','estimé'),('hyp','hypothétique')): s.l(x,y-5,x+60,y-5,st); s.t(x+70,y,m,14); x+=90+len(m)*8
        s.l(x+20,y-5,x+220,y-5,'stroke="#111" stroke-width="4"'); s.t(x+230,y,'2 m',14); s.t(s.w-40,y,'Dossier GPE – TF3, 26/12/2026. Reconstruction, pas un plan constructeur. Échelle 1:50',13,'#666','end')
    def save(s,n):
        f=os.path.join(O,'svg',n+'.svg')
        open(f,'w',encoding='utf8').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{s.w*10/ECH:.1f}mm" height="{s.h*10/ECH:.1f}mm" viewBox="0 0 {s.w:.0f} {s.h:.0f}"><rect width="100%" height="100%" fill="#fff"/>'+'\n'.join(s.o)+'</svg>')
        import re, resvg_py; z=min(3000/s.w,2.2); x=re.sub(r'width="[\d.]+mm" height="[\d.]+mm"',f'width="{int(s.w*z)}" height="{int(s.h*z)}"',open(f,encoding='utf8').read(),count=1)
        with open(os.path.join(O,'png',n+'.png'),'wb') as h: h.write(bytes(resvg_py.svg_to_bytes(svg_string=x)))
        print(n,int(s.w),int(s.h))
def flanc(d,X,Y,g,s=1,detail=1):
    """Vue latérale d'une voiture : X, Y = origine (centre voiture, rail) ; s = sens du nez à l'écran."""
    x=lambda u:X+s*u*100; y=lambda z:Y-z*100; z=g['z']; f=g['famille']
    rc=lambda a,b,z1,z2,fi,st='ok',rx=0: d.r(min(x(a),x(b)),y(z2),abs(b-a)*100,(z2-z1)*100,fi,st,rx)
    ar,av=g['arr'],g['av']
    for a,b in g['caissons']: rc(a,b,0.38,z['bas_caisse']-.02,'#4a4d52','est')
    bogies(d,x,y,g)
    rc(ar,av,z['bas_caisse'],z['gris'],GR); rc(ar,av,z['gris'],z['bleu'],BC); rc(ar,av,z['bleu'],z['bleu_haut'],BL); rc(ar,av,z['bleu_haut'],z['toit'],TO,'est')
    if g['nez']:
        N=F.NEZ[f]; d.p([(x(av),y(z['bas_caisse']))]+[(x(a),y(b)) for a,b in N]+[(x(av),y(N[-1][1]))],BC,'est')
        zb=z['bleu']; d.p([(x(av),y(zb)),(x(F.interp(N,1.55)-.12),y(1.55)),(x(F.interp(N,2.4)-.1),y(2.4)),(x(F.interp(N,3.3)-.08),y(3.3)),(x(av),y(z['bleu_haut']))],BL,'est')
        A=F.ANNEAU_EXT[f]; d.p([(x(F.x_face(f,0,b)+.0),y(b)) for a,b in A]+[(x(F.x_face(f,a,b)),y(b)) for a,b in reversed(A)],'#1b1d20','est')
        rc(av,g['attelage'],0.62,0.92,'#33363a','est'); rc(av+.1,g['nez']-.1,0.80,0.97,'#6b6e73','est')
    # toiture
    a,b=g['cvc']; rc(a,b,z['toit'],z['cvc'],'#8a8f95','est',4)
    for q in g['toit_divers']: rc(*q['x'],z['toit'],z['toit']+q['z'],'#3c3f44','est')
    for p in g['portes']:
        L=g['vantaux']/2; rc(p-L,p+L,g['plancher'],z['porte_haut'],'none'); d.l(x(p),y(g['plancher']),x(p),y(z['porte_haut']))
        for m in (-1,1): q=g['vitre_porte']; rc(p+m*q[0],p+m*q[1],z['vitre_bas'],z['vitre_haut'],'#26343f','ok',7) if m>0 else rc(p-q[1],p-q[0],z['vitre_bas'],z['vitre_haut'],'#26343f','ok',7)
    for a,b in g['vitres']+([g['cabine_vitre']] if g['cabine_vitre'] else []): rc(a,b,z['vitre_bas'],z['vitre_haut'],'#26343f','ok',8)
    if g['logo']: a,w,zz=g['logo']; rc(a-w/2,a+w/2,zz,zz+w,'#eef4fb','est',6)
def bogies(d,x,y,g):
    r=g['roue']/2; e=g['empattement']/2
    for b in g['bogies']:
        for m in (-1,1): d.c(x(b+m*e),y(r),r*100,'#55585c','est'); d.c(x(b+m*e),y(r),9,'#999','fin')
        if g['famille']=='MR6':
            d.p([(x(b-e-.35),y(.56)),(x(b-e+.35),y(.62)),(x(b-.5),y(.42)),(x(b+.5),y(.42)),(x(b+e-.35),y(.62)),(x(b+e+.35),y(.56)),(x(b+e+.3),y(.36)),(x(b+.6),y(.28)),(x(b-.6),y(.28)),(x(b-e-.3),y(.36))],'#777b80','est')
            d.r(min(x(b-.28),x(b+.28)),y(.88),56,40,'#2b2d30','est',8); d.r(min(x(b-.55),x(b+.55)),y(.16),110,9,'#c98a2b','est')
        else: d.r(min(x(b-.45),x(b+.45)),y(.62),90,42,'#d5d8da','hyp',4)
def dessus(d,X,Y,g,s=1,dessous=0,panto=0):
    x=lambda u:X+s*u*100; h=g['largeur']/2; f=g['famille']
    rc=lambda a,b,w,fi,st='ok',rx=0,yo=0: d.r(min(x(a),x(b)),Y-(w/2+yo)*100,abs(b-a)*100,w*100,fi,st,rx)
    rc(g['arr'],g['av'],2*h,TO if not dessous else '#d6d8da')
    if g['nez']:
        n=g['nez']; q=[(g['av'],h)]+[(n-F.RETRAIT[f]*(k/8)**2-(.0 if k<8 else .05),h*k/8) for k in range(8,-1,-1)]
        d.p([(x(a),Y-b*100) for a,b in q]+[(x(a),Y+b*100) for a,b in reversed(q)],TO if not dessous else '#d6d8da','est')
        rc(n-.1,g['attelage'],.42,'#33363a','est')
    if not dessous:
        a,b=g['cvc']; rc(a,b,1.9,'#a3a8ad','est',5); [rc(a+(b-a)*k/6+.08,a+(b-a)*(k+1)/6-.08,1.3,'#7d838a','hyp',3) for k in range(6)]
        for q in g['toit_divers']: rc(*q['x'],q['y'],'#4a4d52','est')
        if panto: pantographe_dessus(d,lambda u:x(u*g['panto_sens']),Y)
    else:
        for b in g['bogies']:
            e=g['empattement']/2; r=g['roue']/2
            rc(b-e-.3,b+e+.3,(1.05 if f=='MRV' else 2.1),'#8b9096','est',6)
            for m in (-1,1):
                rc(b+m*e-.07,b+m*e+.07,1.7,'#666','est')
                for k in (-1,1): rc(b+m*e-r,b+m*e+r,.13,'#333','est',0,k*.7525-0)
            if f=='MRV':
                for k in (-1,1): rc(b-.22,b+.22,.16,'#d49a2a','hyp',0,k*1.22)
        for a,b in g['caissons']: rc(a,b,1.9,'#55595e','est')
def pantographe_dessus(d,x,Y):
    d.r(min(x(-6.8),x(-6.0)),Y-50,80,100,'#777','est'); d.l(x(-8.35),Y,x(-5.8),Y,'est'); d.r(x(-5.8)-10,Y-80,20,160,'#444','est')
def pantographe(d,x,y,zt):
    d.r(min(x(-6.8),x(-6.0)),y(zt+.12),80,12,'#444','est'); d.p([(x(-6.45),y(zt+.12)),(x(-7.85),y(5.04)),(x(-5.55),y(6.16))],'none','est',0); d.l(x(-5.8),y(6.18),x(-5.3),y(6.18),'est')
def soufflet(d,X,Y,g,vue='c'):
    w=g['intercirc']*100; z=g['z']
    if vue=='c':
        d.r(X-w/2,Y-(z['toit']-.08)*100,w,(z['toit']-.08-1.0)*100,'#1b1b1c','ok'); [d.l(X-w/2+w*k/7,Y-(z['toit']-.12)*100,X-w/2+w*k/7,Y-104,'stroke="#555" stroke-width="1"') for k in range(1,7)]
    else: h=g['largeur']/2-.12; d.r(X-w/2,Y-h*100,w,2*h*100,'#1b1b1c','est')
def planche_rame(n):
    q=G.rame(n); L=G.longueur(n)*100; W=L+300; cx=W/2; d=P(W,2510,f'{n} : rame complète, cinq vues',f'Ligne(s) {G.RAMES[n]["lignes"]} – longueur de nez à nez {G.longueur(n):.1f} m'.replace('.',','))
    rows=dict(d=760,g=1470,t=1770,b=2130)
    for v,Y in rows.items():
        m=-1 if v=='g' else 1
        for i,c in enumerate(q):
            X=cx+m*c['x']*100; s=c['sens']*m; g=c['geo']
            if i: Xs=cx+m*(q[i-1]['x']+c['x'])/2*100; soufflet(d,Xs,Y,g,'c' if v in 'dg' else 't')
            if v in 'dg':
                if c['panto']: pantographe(d,lambda u:X+s*g['panto_sens']*u*100,lambda z:Y-z*100,g['z']['toit'])
                flanc(d,X,Y,g,s)
            else: dessus(d,X,Y,g,s,v=='b',c['panto'])
            if v=='d': d.t(X,Y+45,c['role']+(' · motrice' if c['motrice'] else ' · remorque'),19,an='middle',b=1)
        if v in 'dg': d.l(60,Y,W-60,Y,'stroke="#777" stroke-width="3"')
        d.t(40,{'d':130,'g':905,'t':1600,'b':1960}[v],{'d':'Côté droit','g':'Côté gauche (symétrie supposée, non vérifiée)','t':'Dessus (équipements estimés)','b':'Dessous simplifié : bogies et coffres documentés seulement'}[v],19,b=1)
    for a,b in zip(q,q[1:]): d.cote(cx+b['x']*100,cx+a['x']*100,rows['d']+85,f"{a['x']-b['x']:.2f} m".replace('.',','),'ok',17)
    d.cote(cx-L/2,cx+L/2,2350,f"{L/100:.1f} m (hors attelages)".replace('.',','),'ok',20); d.legende(); d.save(f'rame_{n}')
def planche_voiture(f,t):
    g=G.voiture(f,t); a=g['arr']; b=g['nez'] or g['av']; W=(b-a)*100+420; X=230-a*100; Y=740
    nom={('MR6','E'):'MR3V / MR6V, voiture d’extrémité',('MR6','I'):'MR3V / MR6V, voiture intermédiaire',('MRV','E'):'MRV, voiture d’extrémité',('MRV','I'):'MRV, voiture intermédiaire'}[f,t]
    d=P(W,1680,nom,'Flanc droit et dessus. Origine X = centre de la porte 2.'); x=lambda u:X+u*100; y=lambda z:Y-z*100; k=lambda v:f'{v:.2f}'.replace('.',',').replace('-','−')
    if f=='MR6': pantographe(d,lambda u:x(u*g['panto_sens']),y,g['z']['toit'])
    flanc(d,X,Y,g); d.l(60,Y,W-40,Y,'stroke="#777" stroke-width="3"')
    for i,(p,q) in enumerate(zip(g['portes'],g['portes'][1:])): d.cote(x(p),x(q),Y+50,k(q-p))
    p=g['portes'][0]; L=g['vantaux']/2; d.cote(x(p-L),x(p+L),Y+90,'vantaux '+k(g['vantaux'])); d.cote(x(a),x(g['av']),Y+130,'caisse '+k(g['av']-a))
    if g['nez']: d.cote(x(a),x(g['nez']),Y+170,'avec nez '+k(g['nez']-a)); 
    for bo in g['bogies']: d.cote(x(bo-g['empattement']/2),x(bo+g['empattement']/2),Y+210,'empattement '+k(g['empattement']),'ok' ); d.t(x(bo),Y+240,'X = '+k(bo),14,an='middle')
    for u,w in g['vitres']+([g['cabine_vitre']] if g['cabine_vitre'] else []): d.cote(x(u),x(w),y(g['z']['vitre_haut'])+30,k(w-u),z=13) if 0 else d.t(x((u+w)/2),y(2.5),k(w-u),15,'#fff','middle')
    zs=[(0,'rail'),(g['plancher'],'seuil'),(g['z']['gris'],'gris'),(g['z']['bleu'],'blanc / bleu'),(g['z']['vitre_bas'],'bas baies'),(g['z']['vitre_haut'],'haut baies'),(g['z']['bleu_haut'],'haut bleu'),(g['z']['cvc'],'CVC')]
    last=9999
    for z,m in zs:
        yy=min(y(z)+5,last-17); last=yy; d.l(x(a)-60,y(z),x(a)-6,y(z),'fin'); d.t(x(a)-66,yy,f'{m} {k(z)}',13,an='end')
    dessus(d,X,1290,g,1,0,f=='MR6'); d.coteV(1290-g['largeur']*50,1290+g['largeur']*50,x(a)-40,k(g['largeur'])+' m')
    d.t(40,1080,'Vue de dessus',18,b=1); d.t(40,1540,'Toiture : positions estimées sur photo. Pantographe : un par motrice, mesuré sur P008 en position d’atelier.' if f=='MR6' else 'Toiture : positions estimées sur la vue latérale. Aucun pantographe : captage par troisième rail.',15,'#444')
    d.legende(); d.save(f'voiture_{f}_{"extremite" if t=="E" else "intermediaire"}')
def face(d,X,Y,f,arr=0):
    x=lambda u:X+u*100; y=lambda z:Y-z*100; pl=lambda L,fi,st='est': d.p([(x(a),y(b)) for a,b in F.ferme(L,F.RAYON[f])],fi,st)
    for m in (-1,1):
        d.r(x(m*.7175)-7,y(.86),14,86,'#555','est'); d.r(x(m*.92)-24,y(.98),48,34,'#3a3d41','est',4); [d.l(x(m*.92)-20,y(.92-.07*k),x(m*.92)+20,y(.92-.07*k),'stroke="#999" stroke-width="1"') for k in range(4)]
    d.r(x(-.27),y(.93),54,40,'#444','est',8); d.c(x(-.13),y(.73),12,'#777','est'); d.c(x(.13),y(.73),12,'#111','est')
    pl(F.FACE[f],BC)
    h=F.SECTION[f][1][0]
    if f=='MR6': d.p([(x(a),y(b)) for a,b in F.ferme([(0,3.52),(1.12,3.42),(1.345,3.257),(1.40,2.5),(1.40,1.93),(1.2,1.50),(.8,1.30),(0,1.24)],.3)],BL,'est')
    else: d.p([(x(a),y(b)) for a,b in F.ferme([(0,3.62),(.80,3.58),(1.12,3.34),(1.20,2.58),(1.23,1.92),(1.0,1.42),(.75,1.24),(0,1.18)],.12)],BL,'est')
    A=F.ANNEAU_EXT[f]; col='#ff4a26' if arr else '#ffffff'; pl(A,'#15171a')
    e=F.EP_ANNEAU[f]; zc=2.45; xs=lambda L,q:[(a*(1-q/1.25),zc+(b-zc)*(1-q/1.0)) for a,b in L]
    p1=F.ferme(xs(A,.02),F.RAYON[f]); p2=F.ferme(xs(A,.02+e),F.RAYON[f]); s='M'+' L'.join(f'{x(a):.1f} {y(b):.1f}' for a,b in p1)+' Z M'+' L'.join(f'{x(a):.1f} {y(b):.1f}' for a,b in p2)+' Z'
    d.a(f'<path d="{s}" fill="{col}" fill-rule="evenodd" stroke="#888" stroke-width="0.8"/>')
    if f=='MRV': pl(F.BARRE_MRV,col); [d.c(x(m*q),y(1.52),3.2,'#fff' if arr else '#ffe9a0','fin') for m in (-1,1) for q in (.60,.68)]
    pl(F.VITRE[f],'#7d97a5'); zw=1.92 if f=='MR6' else 1.90
    d.p([(x(-.55),y(zw)),(x(-.15),y(zw+.28)),(x(.75),y(zw+.26))],'none','stroke="#000" stroke-width="4"',0)
    d.r(x(-.32),y(zw-.0),64,18,'none','hyp'); d.t(x(0),y(zw-.13),'marquage',12,'#ddd','middle'); d.r(x(.38),y(zw+.02),32,20,'#5b6670','est',3)
def coupe(d,X,Y,f,porte):
    g=G.voiture(f,'I'); x=lambda u:X+u*100; y=lambda z:Y-z*100; S=F.SECTION[f]
    d.p([(x(a),y(b)) for a,b in F.ferme(list(reversed(S)))],'#dfe3e7','hyp'); e=.10
    I=[(0,3.40),(S[4][0]-.22,3.40),(S[3][0]-e,3.10),(S[2][0]-e,2.5),(S[1][0]-e,1.3),(S[1][0]-e,g['plancher'])]; d.p([(x(a),y(b)) for a,b in F.ferme(I)],'#fff','hyp')
    d.l(x(-S[1][0]+e),y(g['plancher']),x(S[1][0]-e),y(g['plancher']))
    if porte: [d.r(x(m*(S[1][0]-.03))-4,y(g['z']['porte_haut']),8,(g['z']['porte_haut']-g['plancher'])*100,BL) for m in (-1,1)]
    else:
        for m in (-1,1): d.r(x(m*(S[1][0]-.03))-3,y(g['z']['vitre_haut']),6,(g['z']['vitre_haut']-g['z']['vitre_bas'])*100,'#26343f')
        for u,k in ((S[1][0]-.40,'bleu'),(S[1][0]-.92,'bleu'),(-S[1][0]+.40,'rouge' if f=='MR6' else 'vert')): d.r(x(u)-24,y(g['plancher']+.45),48,8,CO[k],'hyp',3); d.r(x(u)-22,y(g['plancher']+.95),44,48,CO[k],'hyp',5) if u>0 else d.r(x(u)-24,y(g['plancher']+.95),9,48,CO[k],'hyp',3)
    d.r(x(-.95),y(g['z']['cvc']),190,(g['z']['cvc']-g['z']['toit'])*100,'#8a8f95','est'); r=g['roue']
    for m in (-1,1):
        d.r(x(m*.7525)-6.5,y(r),13,r*100,'#444','est'); c=1.0 if f=='MR6' else .52; d.r(x(m*c)-9,y(.62),18,26,'#8b9096','est')
        if f=='MRV': d.r(x(m*1.18)-14,y(.36),28,8,'#d49a2a','hyp')
    d.r(x(-.7),y(r/2+.05),140,10,'#777','est'); [d.r(x(m*.7525)-4,Y,8,14,'#888','fin') for m in (-1,1)]
def planche_faces(f):
    n='MR3V / MR6V' if f=='MR6' else 'MRV'; W=2000; Y=640; d=P(W,900,f'{n} : faces et coupes transversales','Contours de face relevés sur photo ; galbe de section hypothétique, largeur et hauteurs de bandes mesurées.'); g=G.voiture(f,'I')
    for X,m in ((280,'Avant (feux blancs)'),(720,'Arrière (feux rouges)'),(1180,'Coupe au droit d’une porte'),(1640,'Coupe au droit d’une baie')):
        d.t(X,150,m,18,an='middle',b=1); d.l(X-200,Y,X+200,Y,'stroke="#777" stroke-width="3"')
    face(d,280,Y,f); face(d,720,Y,f,1); coupe(d,1180,Y,f,1); coupe(d,1640,Y,f,0); k=lambda v:f'{v:.2f}'.replace('.',',')
    for X in (280,1180): d.cote(X-g['largeur']*50,X+g['largeur']*50,Y+50,k(g['largeur'])+' m')
    d.coteV(Y-g['plancher']*100,Y,980,k(g['plancher'])); d.coteV(Y-g['z']['cvc']*100,Y,940,k(g['z']['cvc'])); d.cote(1180-71.75,1180+71.75,Y+90,'voie 1,435 m'); d.cote(1640-82.5,1640+82.5,Y+50,'(sièges : position hypothétique)','hyp'); 
    d.legende(); d.save(f'faces_coupes_{"MR3V_MR6V" if f=="MR6" else "MRV"}')
def planche_interieur():
    ty=[('MR6','E'),('MR6','I'),('MRV','E'),('MRV','I')]; W=2150; d=P(W,2020,'Implantation intérieure des quatre types de voiture','MR : extrémité et remorque d’après P002, P003, P004 et V005 ; la motrice intermédiaire est supposée identique à la remorque. MRV : hypothèse de travail.')
    for i,(f,t) in enumerate(ty):
        g=G.voiture(f,t); Y=330+i*430; X=1010; x=lambda u:X+u*100; h=g['largeur']/2; d.t(40,Y-190,{'MR6':'MR3V / MR6V','MRV':'MRV'}[f]+(', extrémité' if t=='E' else ', intermédiaire'),20,b=1)
        a,b=g['arr'],g['av']; d.r(x(a),Y-h*100,(b-a)*100,2*h*100,'#eceef0')
        if g['nez']: q=[(g['nez']-F.RETRAIT[f]*(k/8)**2,h*k/8) for k in range(8,-1,-1)]; d.p([(x(b),Y-h*100)]+[(x(u),Y-w*100) for u,w in q]+[(x(u),Y+w*100) for u,w in reversed(q)]+[(x(b),Y+h*100)],'#eceef0','est'); d.r(x(g['nez']-1.0),Y-h*70,60,h*140,'#c9cdd2','est'); d.t(x(g['nez']-.7),Y+5,'pupitre',13,an='middle',rot=90)
        for p in g['portes']:
            for m in (-1,1): d.r(x(p-g['passage']/2),Y+m*h*100-5,g['passage']*100,10,BL)
        S=F.sieges(f,t)
        for sx,sy,o,c,ty_ in S: w,hh=(50,49) if o in(0,180) else (49,50); d.r(x(sx)-w/2,Y-sy*100-hh/2,w,hh,CO[c],'hyp' if f=='MRV' else 'est',8)
        if f=='MR6': [d.c(x(p),Y,6,'#fff','est') for p in g['portes']]
        for s_ in ((-1,) if t=='E' else (-1,1)): d.r(x(a)-g['intercirc']*50 if s_<0 else x(b),Y-65,g['intercirc']*50,130,'#d0d4d8','est')
        cnt={c:sum(1 for q in S if q[3]==c) for c in CO}; d.t(400,Y-190,f'{len(S)} sièges dessinés',15,'#c4301d'); d.t(560,Y-190,', '.join(f'{v} {k}s' if v>1 else f'{v} {k}' for k,v in cnt.items() if v),14,'#444')
    d.t(40,1960,'Zones pour fauteuils roulants : deux par rame selon S001, emplacement inconnu, non dessinées. Barres centrales des MR : une par plateforme (P002).',15,'#444'); d.legende(); d.save('interieurs')
def planche_compo():
    W=11200/2; d=P(W,1560,'Compositions comparées, même échelle','M : motrice, R : remorque. Numérotation relevée sur les rames (M3001-1, R3001-2, M3001-3 ; M4004-1) et sur S012 et S013 pour les MR6V.')
    W0=W; Y=560
    for n in ('MR3V','MR6V','MRV'):
        e=.5; q=G.rame(n); L=G.longueur(n); d.a(f'<g transform="translate({W0/2:.1f} {Y}) scale({e})">')
        for i,c in enumerate(q):
            if i: soufflet(d,(q[i-1]['x']+c['x'])*50,0,c['geo'])
            if c['panto']: pantographe(d,lambda u:c['x']*100+c['sens']*c['geo']['panto_sens']*u*100,lambda z:-z*100,c['geo']['z']['toit'])
            flanc(d,c['x']*100,0,c['geo'],c['sens'])
        d.a('</g>'); d.t(60,Y-325,f'{n}, {L:.0f} m',32,b=1)
        for c in q: d.t(W0/2+c['x']*50,Y+40,c['role'],20,an='middle')
        Y+=400
    d.legende(); d.save('compositions')
def planche_bogies():
    d=P(1500,1330,'Bogies','Architecture confirmée par image ; empattement et diamètre mesurés ; formes simplifiées estimées.')
    for i,(f,t,m) in enumerate((('MR6','I','MR3V / MR6V : châssis extérieur, suspension et patin sur rail visibles (V005 à 157 s, P007)'),('MRV','E','MRV : Flexx Eco, châssis entre les roues, coffrets clairs entre les roues (P017)'))):
        g=dict(G.voiture(f,t)); g['bogies']=[0]; Y=560+i*560; e=2; d.t(40,Y-300,m,18,b=1); d.a(f'<g transform="translate(430 {Y}) scale({e})">'); bogies(d,lambda u:u*100,lambda z:-z*100,g); d.a('</g>'); d.l(60,Y,820,Y,'stroke="#777" stroke-width="4"')
        b=g['empattement']*100; d.cote(430-b,430+b,Y+45,f"{g['empattement']:.2f} m".replace('.',','),'ok',17); d.cote(430-b-g['roue']*100,430-b+g['roue']*100,Y+90,f"Ø {g['roue']:.2f} m".replace('.',','),'est',17)
        d.a(f'<g transform="translate(1200 {Y}) scale({1.25})">'); coupe(d,0,0,f,1); d.a('</g>')
    d.legende(); d.save('bogies')
def planche_toitures():
    d=P(2150,1680,'Toitures','Longueurs estimées sur vues latérales ; largeurs supposées ; aucune vue orthogonale disponible (N04).')
    for i,(f,t) in enumerate((('MR6','E'),('MR6','I'),('MRV','E'),('MRV','I'))):
        g=G.voiture(f,t); Y=300+i*355; dessus(d,1010,Y,g,1,0,f=='MR6'); x=lambda u:1010+u*100; d.t(40,Y-150,{'MR6':'MR3V / MR6V','MRV':'MRV'}[f]+(', extrémité' if t=='E' else ', intermédiaire'+(' (motrice MR6V)' if f=='MR6' else '')),18,b=1)
        a,b=g['cvc']; d.cote(x(a),x(b),Y+165,f'CVC {b-a:.2f} m'.replace('.',','),'est')
        for q in g['toit_divers']: a,b=q['x']; d.cote(x(a),x(b),Y+(165 if b-a>1 else 190),f'{b-a:.2f}'.replace('.',','),'est')
    d.legende(); d.save('toitures')
def planche_livrees():
    d=P(2300,1500,'Livrées','Teintes prélevées sur photo puis normalisées : estimations, pas des références officielles. Logos non reproduits (marques protégées).')
    for i,f in enumerate(('MR6','MRV')):
        Y=600+i*560; flanc(d,1080,Y,G.voiture(f,'E')); d.t(40,Y-440,'MR3V / MR6V' if f=='MR6' else 'MRV',20,b=1); d.l(60,Y,2240,Y,'stroke="#777" stroke-width="3"')
    import json; co=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'entrees','couleurs.json')))
    for j,(k,v) in enumerate(co.items()): X=60+j*270; d.r(X,1270,90,90,v['hex']); d.t(X+100,1300,k.replace('_',' '),16,b=1); d.t(X+100,1324,v['hex'],15); d.t(X+100,1348,'±%d'%max(v['dispersion']),14,'#666')
    d.legende(); d.save('livrees')
if __name__=='__main__':
    for n in G.RAMES: planche_rame(n)
    for f in ('MR6','MRV'):
        for t in 'EI': planche_voiture(f,t)
        planche_faces(f)
    planche_interieur(); planche_compo(); planche_bogies(); planche_toitures(); planche_livrees()
