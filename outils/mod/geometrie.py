"""Source unique de vérité géométrique (échelle 1:1, mètres).
Repère d'une voiture : X longitudinal, + vers le nez ; Y transversal ; Z vertical, 0 = plan de roulement.
Chaque cote porte : valeur, min, max, statut, confiance (0-100), méthode, source.
python geometrie.py  -> écrit donnees/modele_donnees.json"""
import json, os
RACINE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def c(v, a, b, statut, conf, meth, src): return dict(v=v, min=a, max=b, statut=statut, conf=conf, methode=meth, src=src)
OFF, REC, MES, EST, HYP = 'CONFIRMÉE', 'RECOUPÉE', 'MESURÉE', 'ESTIMÉE', 'HYPOTHÉTIQUE'
PM6 = "Pose de caméra résolue sur la photo CC0 P008 (57 points, résidu 2,4 px), échelle : entraxe officiel de 6 m"
PM6b = "Pose de caméra sur la photo CC0 P007, plan du rail proche (résidu 3,4 px)"
PMV = "Ajustement projectif 1D sur 9 portes de la vue latérale I-01 (résidu ≈ 44 mm), échelle : 47,0 m, nez corrigé de la profondeur"
PMVz = "Lecture verticale sur l'orthophoto de I-01, calée sur le seuil nominal de 1,10 m"
ELE = "Élévation simplifiée 2019 (S005 p. 28), mise à l'échelle 12 m entre portes extrêmes"

MR6 = dict(  # famille MR3V / MR6V
 entraxe_portes=c(6.00,5.95,6.05,OFF,95,"Tableau officiel ; vérifié par mesure (−6,000 m) et à travers l'intercirculation (5,93 ± 0,04)","S001"),
 pas_voiture=c(18.0,17.9,18.1,REC,92,"« Voiture ≈ 18 m » officiel ; 3 × 6 m mesuré","S001"),
 largeur=c(2.80,2.75,2.85,OFF,88,"Valeur officielle arrondie","S001"),
 hauteur_max=c(4.00,3.90,4.00,OFF,85,"Hauteur maximale officielle, hors pantographe déployé","S001"),
 plancher=c(1.10,1.08,1.15,OFF,92,"Officiel ; 1,15 m lu sur photo par rapport au rail (± 5 cm)","S001"),
 caisse_interm=c(17.09,17.0,17.2,MES,80,PM6+" ; 18,00 − 0,91","M01"),
 intercirc=c(0.91,0.87,0.95,MES,80,PM6,"M01"),
 joint_cabine=c(7.79,7.76,7.82,MES,82,PM6+" ; X depuis le centre de la porte 2","M01"),
 nez=c(9.00,8.90,9.05,REC,82,"(108 − 5 × 18) / 2 ; photo corrigée de la profondeur : 8,99 m","S001+M01"),
 attelage=c(9.50,9.35,9.75,EST,45,ELE+" ; saillie au-delà du nez 0,35 à 0,75 m","S005"),
 porte_vantaux=c(1.875,1.86,1.89,MES,85,PM6+" ; largeur visible des deux vantaux","M01"),
 porte_passage=c(1.65,1.65,1.65,OFF,97,"Passage libre officiel","S001"),
 porte_passage_h=c(2.00,1.90,2.10,EST,45,"Hauteur visible des vantaux 2,16 m (3,257 − 1,10) moins recouvrement haut supposé de 0,16 m","M01"),
 z_bas_caisse=c(0.95,0.92,1.00,MES,60,PM6,"M01"),
 z_gris=c(1.387,1.375,1.40,MES,78,PM6,"M01"), z_bleu=c(1.928,1.915,1.94,MES,82,PM6,"M01"),
 z_vitre_bas=c(2.041,2.03,2.055,MES,82,PM6,"M01"), z_vitre_haut=c(3.059,3.045,3.075,MES,82,PM6,"M01"),
 z_porte_haut=c(3.257,3.24,3.275,MES,82,PM6,"M01"), z_bleu_haut=c(3.257,3.24,3.275,MES,82,PM6,"M01"),
 z_epaule=c(3.60,3.52,3.68,EST,55,PM6+" ; profondeur transversale supposée 0,3 m","M01"),
 z_toit=c(3.68,3.58,3.78,EST,45,"Interpolation épaule / CVC","M01"),
 z_nez=c(3.85,3.73,3.97,EST,45,PM6+" ; bornes selon la profondeur supposée du sommet","M01"),
 z_cvc=c(3.94,3.85,4.00,EST,55,PM6+" ; profondeur supposée 0,7 m, bornée par 4,00 m officiel","M01"),
 empattement=c(2.39,2.30,2.50,MES,68,PM6b+" ; 2,39 m (roues proches) et 2,38 m (roues opposées)","M02"),
 bogie=c(6.00,5.90,6.10,REC,75,"Centre de bogie sous les portes extrêmes : 5,85 m sur photo, 6,00 m sur l'élévation 2019","M02+S005"),
 panto_pied=c(-6.45,-6.70,-6.20,MES,58,"Motrice d'extrémité ; signe opposé sur la motrice intermédiaire (P005, P007). Rayon de la caméra P008 coupé avec le plan axial ; pied en partie masqué",'M01'),
 panto_genou=c(-7.85,-8.05,-7.65,MES,64,'Même méthode ; Z = 5,04 m bras levé','M01'),
 panto_tete=c(-5.55,-5.80,-5.30,MES,60,'Même méthode ; Z = 6,16 m, position d’atelier','M01'),
 roue=c(0.86,0.80,0.92,EST,55,PM6b,"M02"),
 vitre_petite=[c(7.475,7.45,7.50,MES,78,PM6,"M01"), c(8.047,8.02,8.07,MES,78,PM6,"M01")],
 vitres=[[1.475,2.775],[3.225,4.531]],
 vitre_porte=[0.079,0.803],
 interieur_h=c(2.20,2.05,2.35,HYP,30,"Épaule 3,60 − épaisseur de toit supposée 0,30 − plancher 1,10","M01"),
)
MRV = dict(
 entraxe_portes=c(4.60,4.50,4.72,MES,76,PMV,"M03"),
 entraxe_interc=c(5.78,5.65,5.93,MES,74,PMV+" ; portes de part et d'autre de l'intercirculation","M03"),
 pas_voiture=c(14.98,14.65,15.37,REC,82,PMV+" ; l'étude indique des voitures de 15 m","M03+S006"),
 largeur=c(2.50,2.48,2.52,OFF,95,"Communiqués 2023 et 2025","S008"),
 hauteur_max=c(3.95,3.85,4.05,MES,55,PMVz+" (dessus CVC)","M03"),
 plancher=c(1.10,1.05,1.12,REC,82,"Wikipédia EN (1 100 mm) ; 1,11 m lu sur photo","S011+M03"),
 caisse_interm=c(13.96,13.65,14.32,REC,84,PMV+" ; l'étude L18 cote 13 950 mm","M03+S007"),
 intercirc=c(0.89,0.86,0.91,REC,82,PMV+" ; l'étude L18 cote 900 mm","M03+S007"),
 joint_cabine=c(7.02,6.88,7.18,MES,74,PMV+" ; X depuis le centre de la porte 2","M03"),
 nez=c(8.08,8.02,8.16,MES,82,"Trois photos CC0 calées ensemble (P015, P016, P018), lèvre basse dans l'axe ; I-01 donne le même coin de lèvre (7,92 m)","M08"),
 attelage=c(8.66,8.58,8.76,MES,78,"Face d'accouplement, même calage : 2 × (14,98 + 8,66) = 47,3 m, donc les 47 m officiels comptent les attelages","M08"),
 porte_vantaux=c(1.85,1.81,1.90,MES,75,PMV,"M03"),
 porte_passage=c(1.65,1.65,1.65,REC,78,"Étude L18 (1 650 mm), cohérent avec les vantaux mesurés","S007"),
 porte_passage_h=c(2.00,1.88,2.10,EST,38,"Hauteur visible des vantaux 2,13 m moins recouvrement supposé","M03"),
 z_bas_caisse=c(0.94,0.90,0.98,MES,65,PMVz,"M03"),
 z_gris=c(1.34,1.30,1.38,MES,70,PMVz,"M03"), z_bleu=c(1.92,1.88,1.96,MES,72,PMVz,"M03"),
 z_vitre_bas=c(2.04,2.00,2.08,MES,72,PMVz,"M03"), z_vitre_haut=c(3.03,2.98,3.08,MES,72,PMVz,"M03"),
 z_porte_haut=c(3.23,3.18,3.28,MES,72,PMVz,"M03"), z_bleu_haut=c(3.34,3.29,3.39,MES,70,PMVz,"M03"),
 z_epaule=c(3.65,3.58,3.72,EST,55,PMVz,"M03"), z_toit=c(3.68,3.60,3.76,EST,45,"Interpolation","M03"),
 z_nez=c(3.80,3.70,3.90,EST,50,PMVz+" corrigé de la profondeur","M03"), z_cvc=c(3.93,3.85,4.02,EST,55,PMVz,"M03"),
 empattement=c(2.28,2.22,2.35,MES,76,"I-01 : 2,27 / 2,29 / 2,31 m ; P016 : 2,27 m","M03+M08"),
 bogie_interm=c(4.75,4.65,4.85,MES,72,"Vue I-01, roues ramenées à leur plan : 4,72 et 4,77 m","M03"),
 bogie_ext_avant=c(4.93,4.85,5.02,MES,80,"I-01 : 4,89 m ; P016 : 4,97 m","M03+M08"), bogie_ext_arr=c(-4.87,-4.97,-4.77,MES,74,"Vue I-01","M03"),
 roue=c(0.84,0.78,0.88,EST,52,"Vue I-01","M03"),
 vitre_petite_i=[5.88,6.46], vitres_i=[[1.47,3.03]],
 vitre_petite_e=[-6.62,-6.03], vitres_e=[[-3.13,-1.54],[1.50,3.09]], vitre_cabine=[6.06,6.62],
 vitre_porte=[0.08,0.79],
 interieur_h=c(2.20,2.05,2.40,HYP,28,"Épaule 3,65 − épaisseur de toit supposée 0,35 − plancher 1,10","M03"),
)
v = lambda d: d['v'] if isinstance(d, dict) else d

def voiture(fam, typ):
    """typ : 'E' extrémité (nez vers +X) ou 'I' intermédiaire. Renvoie la géométrie numérique d'une voiture."""
    if fam == 'MR6':
        G = MR6; d = v(G['caisse_interm'])/2
        g = dict(portes=[-6.0,0.0,6.0], arr=-d, av=d if typ=='I' else v(G['joint_cabine']), bogies=[-v(G['bogie']), v(G['bogie'])])
        lat = [[-4.531,-3.225],[-2.775,-1.475],[1.475,2.775],[3.225,4.531]]
        p = [v(x) for x in G['vitre_petite']]
        g['vitres'] = lat + [[-p[1],-p[0]]] + ([p] if typ=='I' else [])
        g['cvc'] = [-1.0,3.1]                              # même place dans toutes les voitures d'une demi-rame (P005)
        g['panto_sens'] = 1 if typ=='E' else -1            # motrice intermédiaire : pantographe à l'about + (P005 et P007), genou vers cet about
        g['toit_divers'] = [dict(nom='Coffret_noir',x=[4.86,5.99],z=0.20,y=1.5),dict(nom='Antennes',x=[6.3,6.8],z=0.12,y=0.6)] if typ=='E' else []
        g['cabine_vitre'] = None; g['logo'] = [7.385,0.57,2.28] if typ=='E' else None
        g['caissons'] = [[-4.3,-1.6],[-1.4,0.3],[0.5,2.0],[2.2,4.4]]
    else:
        G = MRV
        if typ=='I':
            d = v(G['caisse_interm'])/2; p = G['vitre_petite_i']; w = G['vitres_i'][0]
            g = dict(portes=[-4.6,0.0,4.6], arr=-d, av=d, bogies=[-v(G['bogie_interm']),v(G['bogie_interm'])],
              vitres=[[-p[1],-p[0]],[-w[1],-w[0]],w,p], cvc=[-2.85,0.80], cabine_vitre=None, logo=None,
              toit_divers=[dict(nom='Coffret_toiture',x=[1.1,3.4],z=0.24,y=1.6),dict(nom='Antenne_A',x=[-6.55,-6.2],z=0.12,y=0.5),dict(nom='Antenne_B',x=[6.2,6.55],z=0.12,y=0.5)],
              caissons=[[-3.1,-0.5],[0.0,1.7],[1.8,3.1]])
        else:
            g = dict(portes=[-4.6,0.0,4.6], arr=-7.11, av=v(G['joint_cabine']), bogies=[v(G['bogie_ext_arr']),v(G['bogie_ext_avant'])],
              vitres=[G['vitre_petite_e']]+G['vitres_e'], cvc=[-1.1,2.7], cabine_vitre=G['vitre_cabine'], logo=[6.855,0.27,2.45],
              toit_divers=[dict(nom='Coffret_toiture',x=[-6.8,-2.0],z=0.22,y=1.6),dict(nom='Antennes',x=[4.9,6.0],z=0.12,y=0.6)],
              caissons=[[-2.3,0.0],[0.8,2.6]])
    g.update(nez=v(G['nez']) if typ=='E' else None, attelage=v(G['attelage']) if typ=='E' else None,
      largeur=v(G['largeur']), plancher=v(G['plancher']), vantaux=v(G['porte_vantaux']), passage=v(G['porte_passage']), vitre_porte=G['vitre_porte'],
      empattement=v(G['empattement']), roue=v(G['roue']), intercirc=v(G['intercirc']),
      z={k[2:]:v(G[k]) for k in G if k.startswith('z_')}, famille=fam, type=typ)
    return g

RAMES = dict(  # (rôle, type, sens, motrice, pantographe)
 MR3V=dict(fam='MR6', lignes='16 et 17', comp=[('M30xx-1','E',1,True,True),('R30xx-2','I',1,False,False),('M30xx-3','E',-1,True,True)]),
 MR6V=dict(fam='MR6', lignes='15', comp=[('M61xx-1','E',1,True,True),('R61xx-2','I',1,False,False),('M61xx-3','I',1,True,True),('M61xx-4','I',-1,True,True),('R61xx-5','I',-1,False,False),('M61xx-6','E',-1,True,True)]),
 MRV=dict(fam='MRV', lignes='18', comp=[('M40xx-1','E',1,True,False),('R40xx-2','I',1,False,False),('M40xx-3','E',-1,True,False)]))

def rame(nom):
    """Positions X des origines de voiture ; X = 0 au centre de la rame, voiture 1 côté +X."""
    r = RAMES[nom]; G = MR6 if r['fam']=='MR6' else MRV; p = v(G['pas_voiture']); n = len(r['comp'])
    return [dict(role=a,type=t,sens=s,motrice=m,panto=k,x=round(p*((n-1)/2-i),4),geo=voiture(r['fam'],t)) for i,(a,t,s,m,k) in enumerate(r['comp'])]
def longueur(nom):
    q = rame(nom); return round(q[0]['x']+q[0]['geo']['nez']-(q[-1]['x']-q[-1]['geo']['nez']),3)

if __name__ == '__main__':
    d = dict(schema='gpe-tf3/1', unite='m', date='2026-12-26', repere='X vers le nez, Y transversal, Z = 0 au plan de roulement',
      statuts=[OFF,REC,MES,EST,HYP,'CONTRADICTOIRE','INCONNUE'], cotes=dict(MR3V_MR6V=MR6, MRV=MRV),
      voitures={f'{f}_{t}':voiture(f,t) for f in ('MR6','MRV') for t in 'EI'},
      rames={n:dict(lignes=RAMES[n]['lignes'],longueur_nez_a_nez=longueur(n),voitures=[{k:w for k,w in x.items() if k!='geo'} for x in rame(n)]) for n in RAMES})
    json.dump(d, open(os.path.join(RACINE,'donnees','modele_donnees.json'),'w',encoding='utf8'), ensure_ascii=False, indent=1)
    for n in RAMES: print(n, longueur(n), [x['x'] for x in rame(n)])
