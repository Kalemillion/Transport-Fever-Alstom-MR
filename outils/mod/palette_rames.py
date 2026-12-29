"""Palette commune aux rames du mod : une colonne unie par matière. Teinte sRVB, rugosité, métal.
Bleu, blanc et gris : charte IDFM de janvier 2025 (S033). Le reste : estimations du dossier, sur photo."""
import numpy as np, tissu_idfm as TI
NC=64
PAL=dict(bleu=('#57B4E6',.25,0),blanc=('#ECECE7',.3,0),gris=('#A1A1A0',.4,0),toit=('#D3D2CE',.55,0),noir=('#0C0D0F',.45,0),soufflet=('#141414',.85,0),chassis=('#33363A',.6,.2),acier=('#9A9DA0',.32,1),cvc=('#A3A7AB',.45,.2),sol=(TI.moyenne('sol_clair'),.7,0),paroi=('#D9D7D2',.5,0),plafond=('#A9ACAF',.45,0),ecran=('#0A0A0C',.15,0),
 s_bleu=(TI.moyenne('s_bleu'),.95,0),s_rouge=(TI.moyenne('s_rouge'),.95,0),s_vert=(TI.moyenne('s_vert'),.95,0),coque=('#1B4F6B',.4,0),barre=('#EFEDE8',.35,0),patin=('#A8742A',.6,.5),blanc_pur=('#FFFFFF',.5,0),
 carenage=('#A9ACB0',.3,.25),masque=('#08090B',.08,0),joint=('#131416',.75,0),vitre_loin=('#1B262C',.10,0),diffuseur=('#A39FAE',.35,0),feu=('#D9DCE0',.10,0),feu_rouge=('#7A1418',.12,0),coffre=('#4B5257',.5,.15),roue=('#6B6460',.5,.7),grille=('#17191B',.8,0),coffret=('#22262B',.55,0),caoutchouc=('#141414',.9,0),attelage=('#5C6040',.65,.2),chrome=('#C9CBCC',.2,1),fonte=('#7B7670',.55,.8),laiton=('#9A7B3C',.4,.9),alerte=('#E8B312',.5,0),vert_att=('#1E5A48',.5,.1),gris_clair=('#C2C5C7',.45,.1),
 creme=('#E2DAD3',.3,0),soffite=('#C9C4C0',.25,0),rouge=('#B0182C',.22,0),ecran_on=('#B9D3E2',.3,0),seuil=('#ECC920',.7,0),symbole=('#D2D3D1',.7,0),orange=('#F2701D',.4,0),temoin=('#3A5BFF',.3,0),noir_int=('#17181B',.4,0),acier_sat=('#8E8C8C',.35,.6),
 capot=('#CDC5BE',.3,0),s_prune=(TI.moyenne('s_prune'),.95,0),sol_fonce=(TI.moyenne('sol_fonce'),.7,0),anthra=('#54575D',.45,0))      # crème du poste (P001), un peu moins claire : le jeu ajoute le reflet des lampes à la couleur, sans tenir compte de la brillance ; en crème, le bord du capot sortait blanc en jeu, de nuit
PAL['repere']=('#4B83D8',.35,0)      # petit repère bleu des bogies de la MRV : jamais recoloré, seul « bleu » suit la couleur du joueur
COL=list(PAL); ALIAS=dict(sol_clair='sol',verre='vitre_loin',led_int='blanc_pur',led_avant='blanc_pur',led_arriere='blanc_pur')
def palette(fam):
    p=dict(PAL)
    if fam=='mr': p.update(coque=('#0E4463',.3,0),plafond=('#A9A5A4',.45,.2),ecran_on=('#0B0C0F',.12,0))      # écrans éteints (décision de l'utilisateur, 29/12/2026) ;      # relevés sur P002 à P004
    if fam=='mrv': p.update(coque=('#C3C5C7',.3,0),plafond=('#A9A8A6',.4,.2),paroi=('#96979B',.4,0))      # relevés sur P011 à P014 ; paroi : dedans des portes
    return [p[k] for k in COL]+[('#808080',.5,0)]*(NC-len(COL))
rgb=lambda h:[int(h[i:i+2],16) for i in (1,3,5)]
u=lambda k:(np.array([COL.index(ALIAS.get(str(x),str(x))) for x in k])+.5)/NC
TAILLE=2048; RANGS=64      # colonnes de 32 pixels : aux réglages les plus bas, le jeu divise les textures par quatre ; en 512, les couleurs voisines s'y mélangeaient deux par deux (vu en jeu, 29/12/2026)
# l'occlusion n'occupe que 1/32 de la hauteur : davantage ferait déborder les colonnes voisines vues de loin
rang=lambda ao:(1+(RANGS-2)*np.asarray(ao))/TAILLE
def image(fam,taille=512):
    from PIL import Image
    a=np.repeat(np.array([rgb(c[0]) for c in palette(fam)],'u1'),taille//NC,0); return Image.fromarray(np.repeat(a[None],taille,0))
