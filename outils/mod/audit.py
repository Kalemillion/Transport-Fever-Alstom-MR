"""Audit du dossier : livrables 1 à 42, base, références, plans, configuration, maquettes, liens. Écrit index_livrables.md et audit.md."""
import os, re, json, sqlite3, csv, glob, zipfile, urllib.parse, xml.dom.minidom
import geometrie as G
R=G.RACINE; ok=[]; ko=[]; av=[]
def t(n,c,d=''): (ok if c else ko).append((n,d))
P=lambda p:os.path.join(R,p)
F='docs/suivi/'
L=[(1,'Rapport général',F+'rapport_general.md'),(2,'Monographie MR3V','docs/rames/monographie_MR3V.md'),(3,'Monographie MR6V','docs/rames/monographie_MR6V.md'),(4,'Monographie MRV','docs/rames/monographie_MRV.md'),(5,'Tableau comparatif',F+'tableau_comparatif.md'),(6,'Chronologies','docs/sources/chronologies.md'),(7,'Catalogue des sources','docs/sources/catalogue_sources.md'),(8,'Bibliographie commentée','docs/sources/bibliographie_commentee.md'),(9,'Registre des incertitudes','docs/qualite/registre_incertitudes.md'),(10,'Registre des contradictions','docs/qualite/registre_contradictions.md'),(11,'Informations manquantes','docs/qualite/informations_manquantes.md'),(12,'Cahier des charges du mod','docs/mod/cahier_des_charges_mod.md'),
(13,'Base principale','donnees/GPE_base_principale.sqlite;donnees/GPE_base_principale.xlsx'),(14,'Base des dimensions','donnees/csv/dimensions.csv'),(15,'Base des performances','donnees/csv/performances.csv'),(16,'Catalogue des photos','docs/sources/catalogue_photos.md;donnees/csv/photos.csv'),(17,'Catalogue des vidéos','docs/sources/catalogue_videos.md;donnees/csv/videos.csv'),(18,'Catalogue audio','docs/sources/catalogue_audio.md;donnees/csv/audio.csv'),(19,'Composants','donnees/csv/composants.csv'),(20,'Matériaux','donnees/csv/materiaux.csv;docs/rames/livrees.md'),(21,'Matrice de mutualisation','docs/rames/matrice_mutualisation.md'),(22,'Matrice de couverture','docs/qualite/matrice_couverture.md'),
(23,'Planches photo annotées','references/photos/mr6v/exterieur/planche_MR6V_profil.jpg;references/photos/mr6v/exterieur/planche_MR6V_face.jpg;references/photos/mr6v/interieur/planche_MR6V_interieur.jpg;references/photos/mr6v/bogies/planche_MR6V_sous_caisse.jpg;references/photos/mrv/exterieur/planche_MRV_exterieur.jpg;references/photos/mrv/exterieur/planche_MRV_feux.jpg;references/photos/mrv/exterieur/planche_MRV_face.jpg;references/photos/mrv/bogies/planche_MRV_bogie.jpg;references/photos/mrv/interieur/planche_MRV_interieur.jpg;references/photos/mrv/interieur/planche_MRV_intercirculation.jpg;references/photos/mrv/toiture/planche_MRV_toiture_remorque.jpg')]
pl=lambda *n:';'.join(f'plans/svg/{x}.svg' for x in n)
L+=[(24,'Planches par type de voiture',pl('voiture_MR6_extremite','voiture_MR6_intermediaire','voiture_MRV_extremite','voiture_MRV_intermediaire')),(25,'Planches des faces',pl('faces_coupes_MR3V_MR6V','faces_coupes_MRV')),(26,'Planches des toitures',pl('toitures')),(27,'Planches des bogies',pl('bogies')),(28,'Planches des intérieurs',pl('interieurs')),(29,'Planches des livrées',pl('livrees')),(30,'Plans dimensionnels',pl('rame_MR3V','rame_MR6V','rame_MRV')),(31,'Schémas de composition',pl('compositions')),(32,'Implantation intérieure',pl('interieurs')),(33,'Guide Blender','docs/modele/guide_blender.md'),(34,'Guide des maillages','docs/modele/guide_maillages.md'),(35,'Guide matériaux et textures','docs/modele/guide_materiaux_textures.md'),(36,'Guide des animations','docs/mod/guide_animations.md'),(37,'Guide sonore','docs/mod/guide_sonore.md'),(38,'Guide d’intégration TF3','docs/mod/guide_integration_tf3.md'),(39,'Spécifications LOD','docs/modele/specifications_lod.md'),(40,'Plan de validation en jeu','docs/qualite/plan_validation_jeu.md'),(41,'Feuille de route','docs/suivi/roadmap.md'),(42,'Modèle de données automatique','donnees/modele_donnees.json;docs/sources/modele_de_donnees.md'),
('+','Maquettes Blender et FBX','maquettes/MR3V_blockout.blend;maquettes/MR6V_blockout.blend;maquettes/MRV_blockout.blend;maquettes/fbx'),('+','Motrice d’extrémité MR détaillée','maquettes/MR_motrice_extremite.blend;docs/modele/modele_mr_extremite.md;controle/controle_MR_extremite.json'),('+','Rames MR3V et MR6V détaillées, extérieur','maquettes/MR3V_exterieur.blend;maquettes/MR6V_exterieur.blend;maquettes/MR_remorque.blend;maquettes/MR_motrice_intermediaire.blend;maquettes/MR_raccord.blend;docs/modele/modeles_mr_intermediaires.md;controle/controle_MR6V_exterieur.json;controle/controle_MR3V_exterieur.json'),('+','Intérieurs MR détaillés','docs/modele/interieurs_mr.md;maquettes/rendus/MR_interieur.jpg;controle/comparaison_MR_interieur.jpg'),('+','Intérieur MRV détaillé','docs/modele/interieurs_MRV.md;maquettes/rendus/MRV_interieur.jpg;controle/comparaison_MRV_interieur.jpg'),('+','Rame MRV détaillée, extérieur','maquettes/MRV_exterieur.blend;maquettes/MRV_motrice_extremite.blend;maquettes/MRV_remorque.blend;maquettes/MRV_raccord.blend;docs/modele/modeles_MRV.md;controle/controle_MRV_extremite.json;controle/controle_MRV_exterieur.json'),('+','Configuration TF3 préliminaire','archives/mod_preliminaire'),('+','Mod de sortie, MR3V, MR6V et MRV réunies','publication;docs/mod/fiche_sortie.md;docs/mod/fiche_essai.md'),('+','Fiches réel et jeu','docs/mod/fiches_reel_et_jeu.md'),('+','Contrôles et évaluation','docs/qualite/protocole_et_controles.md;docs/qualite/evaluation_du_dossier.md'),('+','Scripts','outils/mod')]
RES={23:'11 planches, MR6V et MRV. Aucune MR3V : pas de photo libre',26:'Positions estimées sur vues obliques',28:'Motrice intermédiaire MR : sièges hypothétiques',32:'Motrice intermédiaire MR : sièges hypothétiques',37:'Sons de la MRV dans les deux mods, pas encore entendus en jeu',40:'Aucun essai exécuté',18:'Mesures sur spectrogramme, sans écoute','+':''}
o='# Index des livrables\n\nNumérotation du § 23. La réserve signale ce que le livrable ne contient pas.\n\n| N° | Livrable | Fichiers | Réserve |\n|---|---|---|---|\n'
for n,ti,ch in L:
    fs=ch.split(';'); b=all(os.path.exists(P(f)) and (os.path.isdir(P(f)) or os.path.getsize(P(f))>300) for f in fs); t(f'Livrable {n} : {ti}',b,'' if b else ch)
    o+=f"| {n} | {ti} | {', '.join(f'[{os.path.basename(f)}](../../{urllib.parse.quote(f)})' for f in fs)} | {RES.get(n,'')} |\n"
open(P(F+'index_livrables.md'),'w',encoding='utf8').write(o)
c=sqlite3.connect(P('donnees/GPE_base_principale.sqlite')); q=lambda s:c.execute(s).fetchall()
t('SQLite : intégrité',q('pragma integrity_check')[0][0]=='ok')
ids={r[0] for r in q('select Source_ID from sources')}|{r[0] for r in q('select Photo_ID from photos')}|{r[0] for r in q('select Video_ID from videos')}
bad=[(d,s) for tb in ('donnees','dimensions','performances','chronologie','comparatif','valeurs_rejetees') for d,s in q(f'select rowid,Source_ID from {tb}') for x in re.split(r'[;+/ ]+',s or '') if x and x not in ids]; t('Toutes les sources citées existent',not bad,str(bad[:5]))
t('Identifiants de données uniques',q('select count(*)-count(distinct Data_ID) from donnees')[0][0]==0)
ST='CONFIRMÉE RECOUPÉE MESURÉE ESTIMÉE HYPOTHÉTIQUE CONTRADICTOIRE INCONNUE'.split(); t('Statuts admis seulement',{r[0] for r in q('select distinct Verification_Status from donnees')}<=set(ST))
t('Confiance entre 0 et 100',q('select min(Confidence_Score),max(Confidence_Score) from donnees')[0][0]>=0 and q('select max(Confidence_Score) from donnees')[0][0]<=100)
t('Bornes cohérentes',not [r for r in q('select Data_ID,Normalized_Value,Minimum_Estimated_Value,Maximum_Estimated_Value from donnees') if all(isinstance(x,(int,float)) for x in r[1:]) and not r[2]-1e-9<=r[1]<=r[3]+1e-9])
t('MR3V : aucune mesure MR6V présentée comme directe',q("select count(*) from donnees where Train_Type='MR3V' and Source_ID like '%M0%' and Verification_Status in ('MESURÉE','RECOUPÉE','CONFIRMÉE')")[0][0]==0); cols=[r[1] for r in q('pragma table_info(donnees)')]; t('24 champs du § 24',len(cols)==24)
nu=q("select count(*) from donnees where Source_URL is null or Source_URL=''")[0][0]; ni=q("select count(*) from donnees where Verification_Status='INCONNUE'")[0][0]; t('Seules les données inconnues sont sans source',nu<=ni,f'{nu} sans adresse, {ni} inconnues')
import openpyxl; wb=openpyxl.load_workbook(P('donnees/GPE_base_principale.xlsx'),read_only=True); t('Classeur lisible',len(wb.sheetnames)>=16,f'{len(wb.sheetnames)} feuilles')
for f in glob.glob(P('plans/svg/*.svg')): xml.dom.minidom.parse(f)
t('Plans SVG bien formés',len(glob.glob(P('plans/svg/*.svg')))==14)
for r,v in dict(MR3V=54,MR6V=108,MRV=46.12).items():
    m=json.load(open(P(f'controle/mesures_blender_{r}.json'),encoding='utf8')); l=m['longueur_nez'][1]-m['longueur_nez'][0]; la=m['largeur_caisse'][1]-m['largeur_caisse'][0]; t(f'Maquette {r} : longueur et largeur',abs(l-v)<.05 and abs(la-(2.5 if r=='MRV' else 2.8))<.02,f'{l:.3f} m × {la:.2f} m')
m=json.load(open(P('controle/mesures_blender_MRV.json'),encoding='utf8')); t('MRV : aucun équipement de type pantographe dans Blender',m['collections']['Equipment']==0)
mv=''.join(open(f,encoding='utf8').read().lower() for f in glob.glob(P('archives/mod_preliminaire/**/gpe_mrv/*.mdl'),recursive=True)); t('MRV : aucun pantographe dans la configuration','panto' not in mv and len(mv)>1000)
k=json.load(open(P('controle/controle_config_tf3.json'),encoding='utf8')); t('Configuration Lua lue sans erreur',not k['erreurs'] and k['fichiers_lua']==24,f"{k['fichiers_lua']} fichiers"); t('Totaux par rame',[k['totaux'][r]['cap'] for r in('mr3v','mr6v','mrv')]==[500,1000,350] and [round(k['totaux'][r]['L'],1) for r in('mr3v','mr6v','mrv')]==[54,108,46.1])
for d_ in ('mr',): z=json.load(open(P(f'controle/controle_kalemillion_alstom_{d_}.json'),encoding='utf8')); t(f'Mod {d_.upper()} relu hors jeu',not z['echecs'] and len(z['reussis'])>200,f"{len(z['reussis'])} contrôles")
if os.path.exists(P('controle/controle_fbx.json')):
    x=json.load(open(P('controle/controle_fbx.json'))); b=[n for n,v in x.items() if abs(v['longueur']-v['attendue'])>.12]; t('FBX réimportés aux bonnes cotes',len(x)==21 and not b,f'{len(x)} fichiers '+str(b))
mort=[]; nl=0
for f in glob.glob(P('**/*.md'),recursive=True):
    for l in re.findall(r'\]\(([^)\s]+(?:\([^)]*\)[^)\s]*)?)\)',open(f,encoding='utf8').read()):
        if l.startswith(('http','#')): continue
        nl+=1
        if not os.path.exists(os.path.normpath(os.path.join(os.path.dirname(f),urllib.parse.unquote(l.split('#')[0])))): mort.append((os.path.relpath(f,R),l))
t('Liens internes valides',not mort,f'{nl} liens '+str(mort[:6]))
tous=[f for f in glob.glob(P('**/*'),recursive=True) if os.path.isfile(f) and '__pycache__' not in f and not os.path.relpath(f,R).startswith(('jeu','archives'))]; t('Aucun fichier vide',not [f for f in tous if os.path.getsize(f)==0]); vd=[os.path.relpath(d,R) for d,s,fs in os.walk(R) if not s and not fs and '.git' not in d]; t('Aucun dossier vide',not vd,str(vd))
at=open(P('docs/sources/attributions_photos.md'),encoding='utf8').read(); im=[os.path.basename(f)[:-4] for f in tous if re.fullmatch(r'P\d{3}\.jpg',os.path.basename(f))]; t('Chaque photo copiée est attribuée',all(i in at for i in im),f'{len(im)} photos'); t('Aucune image officielle copiée',not [f for f in tous if re.match(r'I-\d\d',os.path.basename(f))])
txt=''.join(open(f,encoding='utf8',errors='ignore').read() for f in tous if f.endswith(('.md','.json','.csv','.lua','.mdl','.html')) ); t('Aucune adresse personnelle ni chemin utilisateur','@gmail' not in txt and not re.search(r'(?i)users[\\/]+'+re.escape(os.path.basename(os.path.expanduser('~'))),txt))
no=json.load(open(P('controle/notes_dossier.json')))
s=f"# Audit du dossier\n\nProduit par `audit.py`. **{len(ok)} contrôles réussis, {len(ko)} en échec.** {len(tous)} fichiers, {sum(map(os.path.getsize,tous))/1e6:.0f} Mo.\n\nComplétude du dossier : "+', '.join(f'{r} {v}/100' for r,v in no.items())+". Aucune note de fidélité : pas de modèle final.\n\n"
s+=('## Échecs\n\n'+''.join(f'- {a} : {b}\n' for a,b in ko)+'\n' if ko else '')+'## Contrôles réussis\n\n'+''.join(f'- {a}{" : "+b if b else ""}\n' for a,b in ok)
s+='''
## Ce que l’audit ne prouve pas

- Que les valeurs estimées ou hypothétiques sont justes.
- Que la MRV détaillée est bonne en jeu : son intérieur n’a été vu qu’à vide et à l’arrêt, ses voyageurs jamais. Le mod préliminaire, lui, n’a pas de maillages.
- Que les sons décrits correspondent à l’oreille : ils ont été mesurés, pas écoutés.
- Que les 29 vidéos non vues ne contiennent rien d’utile.

## Écarts assumés avec le cahier des charges

| Paragraphe | Écart | Raison |
|---|---|---|
| 9 | Pas de photo MR3V | Aucune image libre trouvée |
| 11 | Pas de photogrammétrie | Trop peu de vues concordantes d’une même rame immobile |
| 15 | Pas de son propre aux MR3V et MR6V | Aucun enregistrement exploitable ; sons de la MRV |
| 25 | Contrôles en jeu partiels | Révisions 1 à 6 vues en jeu ; fluidité non mesurée, révision 8 vue à vide |
| 26 | Pas de score de fidélité | Règle du paragraphe : modèle absent |
'''
open(P('docs/qualite/audit.md'),'w',encoding='utf8').write(s); print(len(ok),'réussis,',len(ko),'échecs'); [print('ÉCHEC',a,b) for a,b in ko]
