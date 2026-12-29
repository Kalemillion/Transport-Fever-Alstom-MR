"""Construit SQLite, CSV et XLSX à partir de donnees.py, medias.py, geometrie.py et entrees/*.json."""
import csv, json, os, re, sqlite3, sys, collections
from PIL import Image
import donnees as D, geometrie as G, medias as M
R=G.RACINE; HERE=os.path.dirname(os.path.abspath(__file__)); J=lambda n: json.load(open(os.path.join(HERE,'entrees',n),encoding='utf8'))
AUJ='2026-12-26'; T=collections.OrderedDict()
pages={os.path.splitext(os.path.basename(p['file'] or ''))[0]:p for p in J('pages.json')}
FI=dict(A='Documentation technique primaire, officielle',B='Publication institutionnelle ou industrielle',C='Publication spécialisée ou de presse',D='Observation directe : photo, vidéo, mesure',E='Contribution communautaire non vérifiée',F='Hypothèse ou déduction')   # classes du § 6
CLASSE={**dict.fromkeys('S001 S005 S006 S007 T001 T003'.split(),'A'),**dict.fromkeys('S002 S003 S033 S034 S035 S036 S008 S009 S010 S014 S015 S019 S020 S022 S023 S024 S025 S026 S030 S031'.split(),'B'),**dict.fromkeys('S016 S017 S018 S021 S027 S029 T002'.split(),'C'),**dict.fromkeys('M01 M02 M03 M04 M05 M06 M07 M08'.split(),'D'),**dict.fromkeys('S011 S012 S013 S028 S032'.split(),'E')}
src=[]
for i,k,ti,au,da,ty,tr,fi,dr,no in D.SOURCES:
    fi=CLASSE[i]
    p=pages.get(k,{}); u=p.get('url') or (no if no.startswith('http') else '')
    arch=u if 'web.archive.org' in u else ''; orig=re.sub(r'^https://web\.archive\.org/web/\d+id_/','',u)
    src.append(dict(Source_ID=i,Titre=ti,Auteur=au,URL=orig or no,URL_archive=arch,Date_publication=da or p.get('published','') or '',Date_consultation=AUJ,Type_media=ty,Langue='en' if i in('S011','S013','S018') or i.startswith('T') else 'fr',Rames=tr,Fiabilite=fi,Signification_fiabilite=FI[fi],Droits=dr,Accessible='oui',SHA256=p.get('sha256','') or '',Note='' if no==orig else no))
T['sources']=src; url={s['Source_ID']:s for s in src}
ph=[]; com={c['title'][5:].rsplit('.',1)[0]:c for c in J('commons.json')}
for i,ti,tr,v,vue,vis,mas,dim,cou,tex in M.PHOTOS:
    c=com[ti]; ph.append(dict(Photo_ID=i,Titre=ti,Rame=tr,Voiture=v,Vue=vue,Visible=vis,Masque=mas,Largeur_px=c['w'],Hauteur_px=c['h'],Pertinence_dimensions=dim,Pertinence_couleur=cou,Pertinence_texture=tex,Auteur=c['author'],Licence=c['licence'],URL_licence=c['lic_url'],URL=c['page'],Date_prise_de_vue=c['date'][:10],Redistribuable='oui, selon la licence',Examinee='oui' if vue!='Non examinée' else 'non'))
off={os.path.splitext(os.path.basename(o['file']))[0]:o for o in J('images_officielles.json')}
for i,k,tr,v,vue,au,dim,no in M.OFFICIELLES:
    o=off[k]; s=o['size'] or ['','']; ph.append(dict(Photo_ID=i,Titre=no,Rame=tr,Voiture=v,Vue=vue,Visible='',Masque='',Largeur_px=s[0],Hauteur_px=s[1],Pertinence_dimensions=dim,Pertinence_couleur=None,Pertinence_texture=None,Auteur=au,Licence='Tous droits réservés',URL_licence='',URL=o['page'],Date_prise_de_vue='',Redistribuable='NON, référence de travail',Examinee='oui'))
T['photos']=ph
vi=[]; vus=set(); n=100
mv=J('videos.json'); mv=mv if isinstance(mv,list) else list(mv.values())
for v in mv:
    k=v['id']; a=D.NOTES_VIDEO.get(k)
    if not a: n+=1
    vi.append(dict(Video_ID=a[0] if a else f'V{n}',YouTube_ID=k,Titre=v['title'],Chaine=v['channel'],Date=v.get('date') or '',Duree_s=v.get('dur'),Definition=v.get('res'),Images_s=v.get('fps'),Rame=a[1] if a else 'à vérifier',Analyse=a[2] if a else 'NON VUE : métadonnées seulement',Minutages=a[3] if a else '',Licence=v.get('licence') or 'Licence YouTube standard',URL='https://www.youtube.com/watch?v='+k,Telechargee='non')); vus.add(k)
for k,a in D.NOTES_VIDEO.items():
    if k not in vus: vi.append(dict(Video_ID=a[0],YouTube_ID=k,Titre='',Chaine='',Date='',Duree_s=None,Definition=None,Images_s=None,Rame=a[1],Analyse=a[2],Minutages=a[3],Licence='Licence YouTube standard',URL='https://www.youtube.com/watch?v='+k,Telechargee='non'))
vi.sort(key=lambda x:x['Video_ID']); T['videos']=vi
vid={v['Video_ID']:v for v in vi}; pid={p['Photo_ID']:p for p in ph}
def lien(s):
    a=re.split('[+ ,;]',s)[0]
    if a in url: return a,url[a]['URL'],url[a]['Date_publication']
    if a in vid: return a,vid[a]['URL'],vid[a]['Date']
    if a in pid: return a,pid[a]['URL'],pid[a]['Date_prise_de_vue']
    return s,'',''
do=[]; TR=dict(MR3V='A',MR6V='B',MRV='C'); cnt=collections.Counter()
def add(r,ver,car,comp,cat,par,ori,val,un,mi,ma,s,pg,st,cf,me,im,pr,no=''):
    cnt[r]+=1; _,u,dt=lien(s)
    do.append(dict(Data_ID=f'{r}-{cnt[r]:03d}',Train_Type=r,Train_Version=ver,Car_Type=car,Component_ID=comp,Category=cat,Parameter=par,Original_Value=ori,Normalized_Value=val,Unit=un,Minimum_Estimated_Value=mi,Maximum_Estimated_Value=ma,Source_ID=s,Source_URL=u,Page_Or_Timestamp=pg.strip(' ;'),Publication_Date=dt,Observation_Date=AUJ,Verification_Status=st,Confidence_Score=cf,Measurement_Method=me,Modeling_Impact=im,Priority=pr,Notes=no,Last_Update=AUJ))
for p in D.PARAMS: add(*p)
LIB=dict(entraxe_portes='Entraxe des portes dans une voiture',entraxe_interc='Entraxe des portes à travers l’intercirculation',pas_voiture='Pas de voiture (origine à origine)',largeur='Largeur de caisse',hauteur_max='Hauteur maximale au-dessus du rail',plancher='Hauteur du seuil au-dessus du rail',caisse_interm='Longueur de caisse, voiture intermédiaire',intercirc='Longueur d’intercirculation',joint_cabine='Joint du carénage de nez (X local)',nez='Pointe du nez (X local)',attelage='Bout d’attelage (X local)',porte_vantaux='Largeur visible des deux vantaux',porte_passage='Passage libre de porte',porte_passage_h='Hauteur libre de porte',z_bas_caisse='Bas de caisse (Z)',z_gris='Limite gris / blanc (Z)',z_bleu='Limite blanc / bleu (Z)',z_vitre_bas='Bas des baies (Z)',z_vitre_haut='Haut des baies (Z)',z_porte_haut='Haut des portes (Z)',z_bleu_haut='Haut du bandeau bleu (Z)',z_epaule='Épaule de toiture (Z)',z_toit='Dessus de toiture nue (Z)',z_nez='Sommet du nez (Z)',z_cvc='Dessus de climatisation (Z)',empattement='Empattement de bogie',bogie='Centre de bogie (X local, ±)',panto_pied='Pied du pantographe (X local)',panto_genou='Articulation du pantographe levé (X local)',panto_tete='Archet du pantographe levé (X local)',bogie_interm='Centre de bogie, voiture 2 (X local, ±)',bogie_ext_avant='Centre de bogie avant, extrémité (X local)',bogie_ext_arr='Centre de bogie arrière, extrémité (X local)',roue='Diamètre de roue',interieur_h='Hauteur intérieure sous plafond')
dim=[]
for fam,G_,rs in (('MR6',G.MR6,('MR3V','MR6V')),('MRV',G.MRV,('MRV',))):
    for k,x in G_.items():
        xs=[(k,x)] if isinstance(x,dict) else [(k+f'_{i+1}',y) for i,y in enumerate(x)] if isinstance(x,list) and isinstance(x[0],dict) else []
        for kk,y in xs:
            nom=LIB.get(kk) or f'Petite baie d’about, bord {kk[-1]} (X local, ±)'
            y0=y
            for r in rs:
                y=y0   # MR3V : rien n'a été mesuré sur elle, les mesures MR6V y sont transposées donc estimées
                if r=='MR3V' and 'M0' in y['src']: y={**y,'statut':'HYPOTHÉTIQUE' if y['statut']=='HYPOTHÉTIQUE' else 'ESTIMÉE','conf':max(1,y['conf']-8),'methode':'Transposé de la MR6V. '+y['methode']}
                add(r,'Série','Voiture','DIM','Géométrie',nom,f"{y['v']} m".replace('.',','),y['v'],'m',y['min'],y['max'],y['src'],'',y['statut'],y['conf'],y['methode'],'Géométrie 1:1',1)
                dim.append(dict(Data_ID=do[-1]['Data_ID'],Rame=r,Cle=kk,Cote=nom,Valeur_m=y['v'],Min_m=y['min'],Max_m=y['max'],Statut=y['statut'],Confiance=y['conf'],Methode=y['methode'],Source_ID=y['src']))
T['donnees']=do; T['dimensions']=dim
T['performances']=[{k:d[k] for k in ('Data_ID','Train_Type','Parameter','Original_Value','Normalized_Value','Unit','Minimum_Estimated_Value','Maximum_Estimated_Value','Verification_Status','Confidence_Score','Source_ID','Page_Or_Timestamp','Notes')} for d in do if d['Category'] in('Performances','Masse','Capacité','Énergie','Freinage')]
z=lambda cols,rows:[dict(zip(cols,r)) for r in rows]
T['audio']=z(('Audio_ID','Son','Rame','Mesure','Reference','Statut','Confiance','Usage'),D.SONS)
for a in T['audio']: a.update(Ecoute='non : analyse spectrale seulement',Enregistrement_conserve='non',Droits='YouTube standard : ne pas réutiliser le son')
T['composants']=z(('Component_ID','Nom','Collection_Blender','MR3V','MR6V','MRV','Mutualisation','Priorite','Detail'),D.COMPOSANTS)
RAL={'Bandeau supérieur bleu':'Bleu IDFM RAL 50555 (S033, application à cette rame non confirmée)','Bande blanche':'Blanc RAL 9003 (S033, application non confirmée)','Bas de caisse gris':'Vif-argent IDFM, teinte RAL 9006 (S033, application non confirmée)'}
co=J('couleurs.json'); T['materiaux']=[]
for i,zo,tr,cl,pbr,s in D.MATERIAUX:
    c=co[cl.split(':')[1]] if cl else None
    T['materiaux'].append(dict(Material_ID=i,Zone=zo,Rames=tr,sRGB_brut=str(c['brut']) if c else '',sRGB_normalise=str(c['normalise']) if c else '',Hex_estime=c['hex'] if c else '',Dispersion=str(c['dispersion']) if c else '',PBR=pbr,Statut='ESTIMÉE' if c else 'HYPOTHÉTIQUE',Confiance=45 if c else 30,Source_ID=s,Reference_officielle=RAL.get(zo,'INCONNUE'),Avertissement='Prélevé sur photo : ce n’est pas une teinte officielle' if c else 'Valeurs PBR proposées, non mesurées'))
T['animations']=z(('Animation_ID','Mouvement','Rames','Amplitude','Duree','Statut','Evenement_TF3'),D.ANIMATIONS)
T['contradictions']=z(('Contradiction_ID','Sujet','Valeurs','Retenue','Justification','Statut'),D.CONTRADICTIONS)
T['manques']=z(('Manque_ID','Sujet','Rames','Importance','Piste'),D.MANQUES)
T['chronologie']=z(('Rames','Date','Evenement','Source_ID','Confiance'),D.CHRONO)
T['ecartes']=z(('Ecarte_ID','Ressource','Motif'),D.ECARTES)
T['valeurs_rejetees']=z(('Rame','Parametre','Valeur','Source_ID','Motif'),[('MRV','Longueur','46 m','S007','Étude antérieure à la rame livrée'),('MRV','Longueur','45 m','S006','Arrondi 3 × 15 m'),('MRV','Entraxe des portes','4,95 m','S007','Non conforme à la rame 4004 mesurée'),('MRV','Entraxe des portes','4,716 m','M03','Premier calcul, sans correction de profondeur du nez'),('MRV','Nez au-delà du joint de cabine','1,50 m','M03','Forme elliptique supposée ; 1,06 m mesuré sur trois photos (M08)'),('MRV','Empattement','2,41 m','M03','Roues mal ramenées à leur plan ; 2,28 m sur deux photos'),('MRV','Capacité','498','S032','Densité non précisée'),('MR6V','Capacité','960','S018','Presse ; 1 000 officiel'),('MR3V;MR6V','Forme de face avant','Rendus 2018-2019','S022','Les rames photographiées priment'),('MR3V;MR6V','Pantographes','2 par motrice','S005','Un seul observé ; à vérifier')])
T['couverture']=[dict(Domaine=a,Element=b,MR3V=x[0],MR3V_ref=x[1],MR6V=y[0],MR6V_ref=y[1],MRV=w[0],MRV_ref=w[1]) for a,b,x,y,w in M.COUV]
v=G.v; A,B=G.MR6,G.MRV
def cmp(p,a,b,c_,src,cf,dif,cons,mut,var): return dict(Parametre=p,MR3V=a,MR6V=b,MRV=c_,Source_ID=src,Confiance=cf,Difference=dif,Consequence_modelisation=cons,Mutualisation=mut,Variante_specifique=var)
f=lambda x:str(x).replace('.',',')
C=[cmp('Lignes','16 et 17','15','18','S001;S008',97,'','Afficheurs, marquages','','oui'),
cmp('Voitures','3','6','3','S001;S008',99,'','Compositions .mu.lua','MR3V et MR6V : mêmes modèles','oui'),
cmp('Longueur','≈ 54 m','≈ 108 m','≈ 47 m','S001;S008',90,'MRV plus courte de 7 m que MR3V','extent des .mdl','','oui')]
for k,n in (('largeur','Largeur (m)'),('pas_voiture','Pas de voiture (m)'),('caisse_interm','Caisse intermédiaire (m)'),('intercirc','Intercirculation (m)'),('entraxe_portes','Entraxe des portes (m)'),('porte_vantaux','Vantaux visibles (m)'),('plancher','Seuil / rail (m)'),('hauteur_max','Hauteur max. (m)'),('z_bleu','Limite blanc / bleu (m)'),('z_vitre_bas','Bas des baies (m)'),('z_vitre_haut','Haut des baies (m)'),('empattement','Empattement (m)'),('roue','Diamètre de roue (m)')):
    a,b=v(A[k]),v(B[k]); C.append(cmp(n,f(a),f(a),f(b),A[k]['src']+' / '+B[k]['src'],min(A[k]['conf'],B[k]['conf']),f(round(b-a,3))+' m','Maillage distinct' if abs(b-a)>.03 else 'Écart sous l’incertitude : gabarit commun possible','MR3V = MR6V','oui' if abs(b-a)>.03 else 'non'))
C+=[cmp('Bogies','Châssis extérieur','Châssis extérieur','Flexx Eco, châssis intérieur','V005;S010',80,'Architecture opposée','Deux familles de bogies','MR3V = MR6V','oui'),
cmp('Captage','Pantographe 1 500 V','Pantographe 1 500 V','Troisième rail 1 500 V','S001;S009',95,'','Pas de pantographe sur MRV','MR3V = MR6V','oui'),
cmp('Baies par face et voiture intermédiaire','4 larges + 2 petites','4 larges + 2 petites','2 larges + 2 petites','M01;M03',85,'','Découpe du flanc','MR3V = MR6V','oui'),
cmp('Baie latérale de cabine','non','non','oui','P008;I-01',92,'','Voiture d’extrémité MRV','','oui'),
cmp('Signature lumineuse','Anneau épais segmenté','Anneau épais segmenté','Filet fin + barre basse','I-07;I-02',88,'','Maillages émissifs distincts','MR3V = MR6V','oui'),
cmp('Capacité','≈ 500','≈ 1 000','350','S001;S008',88,'','seatProvider, compartments','','oui'),
cmp('Vitesse max.','110 km/h','110 km/h','100 (110 technique)','S001;S008;S015',93,'','topSpeed','','oui'),
cmp('Masse à vide','≈ 100 t','≈ 200 t','INCONNUE (≈ 78 t supposés)','S005',50,'','weightEmpty','','oui'),
cmp('Intérieur','Bleu et rouge, sol clair','Bleu et rouge, sol clair','Bleu, vert et rouge, sol foncé','P002;P013;V005',88,'','Coques et textures distinctes','MR3V = MR6V','oui'),
cmp('Livrée','Bleu clair, blanc, bas gris','Bleu clair, blanc, bas gris','Bleu plus soutenu, blanc, bas gris','M05',55,'Teintes prélevées ; charte IDFM générale : RAL 50555, 9003 et 9006','Deux jeux de textures','MR3V = MR6V','oui'),
cmp('Son de traction','INCONNU','INCONNU','≈ 860 Hz fixe, puis raie montante ≈ 100 Hz/s','M04',50,'Aucun son MR exploitable','Mods : sons de la MRV prêtés aux MR, par décision de l’utilisateur','Aucune à ce jour','oui'),
cmp('Animation des portes','2 vantaux louvoyants, 0,83 m','2 vantaux louvoyants, 0,83 m','2 vantaux, 0,83 m, type à confirmer','S001;M01;M03',60,'Durées non mesurées','Mêmes courbes, gabarits voisins','MR3V = MR6V','non'),
cmp('Animation du captage','Pantographe','Pantographe','Aucune','S001;S009',90,'','Pas de nœud pantographe sur MRV','MR3V = MR6V','oui')]
T['comparatif']=C
if __name__=='__main__':
    o=os.path.join(R,'donnees'); db=os.path.join(o,'GPE_base_principale.sqlite')
    if os.path.exists(db): os.remove(db)
    q=sqlite3.connect(db)
    for t,rows in T.items():
        cols=list(rows[0]); ty=lambda c:'REAL' if any(isinstance(r[c],(int,float)) for r in rows) and all(r[c] is None or isinstance(r[c],(int,float)) for r in rows) else 'TEXT'
        q.execute(f'CREATE TABLE {t} ({",".join(chr(34)+c+chr(34)+" "+ty(c)+(" PRIMARY KEY" if i==0 and len({r[c] for r in rows})==len(rows) and c.endswith("_ID") else "") for i,c in enumerate(cols))})')
        q.executemany(f'INSERT INTO {t} VALUES ({",".join("?"*len(cols))})',[[r[c] for c in cols] for r in rows])
        with open(os.path.join(o,'csv',t+'.csv'),'w',encoding='utf-8-sig',newline='') as h: w=csv.DictWriter(h,cols,delimiter=';'); w.writeheader(); w.writerows(rows)
    q.commit(); q.close()
    from openpyxl import Workbook; from openpyxl.styles import Font,PatternFill,Alignment; from openpyxl.utils import get_column_letter as L
    wb=Workbook(); wb.remove(wb.active); F=dict(CONFIRMÉE='C6E7CE',RECOUPÉE='D5EBF7',MESURÉE='DDE3FA',ESTIMÉE='FFF0C2',HYPOTHÉTIQUE='FCDCC0',CONTRADICTOIRE='F8C9C9',INCONNUE='D9D9D9')
    for t,rows in T.items():
        s=wb.create_sheet(t); cols=list(rows[0]); s.append(cols)
        for r in rows: s.append([r[c] for c in cols])
        for c in s[1]: c.font=Font(bold=True,color='FFFFFF'); c.fill=PatternFill('solid',fgColor='1F3A5F')
        for i,c in enumerate(cols):
            s.column_dimensions[L(i+1)].width=min(52,max(11,max(len(str(r[c] if r[c] is not None else '')) for r in rows[:300])+2))
            if c in('Verification_Status','Statut'):
                for k in range(2,len(rows)+2):
                    x=s.cell(k,i+1)
                    if x.value in F: x.fill=PatternFill('solid',fgColor=F[x.value])
        for row in s.iter_rows(min_row=2):
            for c in row: c.alignment=Alignment(vertical='top',wrap_text=True)
        s.freeze_panes='B2'; s.auto_filter.ref=s.dimensions
    wb.save(os.path.join(o,'GPE_base_principale.xlsx'))
    for t in T: print(t,len(T[t]))
