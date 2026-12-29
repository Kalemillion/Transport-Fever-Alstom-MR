"""Sol des intérieurs selon le cahier design revêtement de sol d'IDFM (modes ferrés, octobre 2023) : pose, zones foncées et symbole fauteuil. Dessin et teintes : tissu_idfm.py."""
import math, numpy as np, tissu_idfm as TI
PICTO=[[(0.242, -0.197), (0.163, -0.055), (0.157, -0.046), (0.139, -0.035), (-0.001, 0.007), (0.024, 0.126), (0.026, 0.137), (0.022, 0.156), (0.01, 0.171), (-0.008, 0.179), (-0.021, 0.179), (-0.151, 0.136), (-0.167, 0.126), (-0.239, 0.031), (-0.246, 0.013), (-0.234, -0.003), (-0.216, -0.01), (-0.2, 0.002), (-0.133, 0.09), (-0.08, 0.108), (-0.098, 0.027), (-0.103, -0.0), (-0.103, -0.024), (-0.09, -0.043), (-0.068, -0.052), (-0.053, -0.055), (-0.028, -0.059), (0.115, -0.083), (0.198, -0.222), (0.213, -0.235), (0.232, -0.23), (0.246, -0.216)], [(0.007, 0.199), (0.027, 0.202), (0.045, 0.211), (0.054, 0.229), (0.057, 0.249), (0.054, 0.27), (0.045, 0.288), (0.027, 0.297), (0.007, 0.3), (-0.014, 0.297), (-0.032, 0.288), (-0.041, 0.27), (-0.043, 0.249), (-0.041, 0.229), (-0.032, 0.211), (-0.014, 0.202)], [(0.105, -0.155), (0.09, -0.152), (0.08, -0.154), (0.074, -0.163), (0.053, -0.204), (0.019, -0.236), (-0.024, -0.253), (-0.07, -0.254), (-0.114, -0.238), (-0.149, -0.208), (-0.171, -0.167), (-0.177, -0.121), (-0.166, -0.076), (-0.139, -0.038), (-0.135, -0.028), (-0.138, -0.018), (-0.148, -0.006), (-0.159, -0.001), (-0.17, -0.006), (-0.212, -0.072), (-0.22, -0.151), (-0.168, -0.253), (-0.063, -0.3), (0.015, -0.288), (0.08, -0.243), (0.117, -0.174), (0.115, -0.162)]]      # fauteuil, planche de pictogrammes d'IDFM ; a : sens du regard, b : bas
A0,A1,B0,B1=min(a for q in PICTO for a,_ in q),max(a for q in PICTO for a,_ in q),min(b for q in PICTO for _,b in q),max(b for q in PICTO for _,b in q)
def pose(L,k,P,z):
    """revêtement k ('sol_clair', 'sol_fonce') sur le contour convexe P, à la hauteur z"""
    for q,uv in TI.sol(k,P): L.poly([(x,y,z) for x,y in q],k,(0,0,1),uv)
def zone(L,x0,x1,y0,y1,s,z,coins=(1,1)):
    """zone foncée entre x0 et x1, de y0 (couloir) à y1 (paroi), côté s ; coins libres arrondis à 70 mm (p. 21), droits contre un élément de la voiture"""
    r=.07; a=np.linspace(0,math.pi/2,6); P=[(x0,y1)]+([(x0+r-r*math.cos(q),y0+r-r*math.sin(q)) for q in a] if coins[0] else [(x0,y0)])+([(x1-r+r*math.sin(q),y0+r-r*math.cos(q)) for q in a] if coins[1] else [(x1,y0)])+[(x1,y1)]; pose(L,'sol_fonce',[(x,s*y) for x,y in P],z+.0035)
def symbole(L,x,s,y,z):
    """symbole de 209 x 250 mm (p. 20), dos tourné vers l'appui du flanc s, bord arrière à la distance y de l'axe de la voiture"""
    from mathutils.geometry import tessellate_polygon as tri
    f=lambda a,b:(x-s*((b-B0)/(B1-B0)-.5)*HB,s*(y-(a-A0)/(A1-A0)*HA),z+.0068)
    for P in PICTO: [L.poly([f(*P[i]) for i in g],'symbole',(0,0,1)) for g in tri([[(a,b,0) for a,b in P]])]
HA,HB=.209,.250
