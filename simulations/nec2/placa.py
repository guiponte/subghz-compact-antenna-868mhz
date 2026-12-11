"""Plano de massa da placa (grelha de fios) e monopolo λ/4 (chicote) na extremidade.
Correr: python placa.py   (varrimento do comprimento do chicote)"""
from nec_util import *
MM=1e-3
def grelha(W=30,Lg=70,p=5,a=0.5):
    """plano de massa da placa (z=0), x 0..W, y -Lg..0, em mm"""
    w=[]; t=100
    xs=np.arange(0,W+0.01,p); ys=np.arange(-Lg,0.01,p)
    for y in ys:
        for x0,x1 in zip(xs[:-1],xs[1:]):
            w.append((t,1,(x0*MM,y*MM,0),(x1*MM,y*MM,0),a*MM)); t+=1
    for x in xs:
        for y0,y1 in zip(ys[:-1],ys[1:]):
            w.append((t,1,(x*MM,y0*MM,0),(x*MM,y1*MM,0),a*MM)); t+=1
    return w
def chicote(Lw,W=30,Lg=70,raio=0.5):
    """monopolo de lambda/4 na extremidade da placa, no eixo (conector SMA)"""
    return grelha(W,Lg)+[(1,17,(W/2*MM,0,0),(W/2*MM,Lw*MM,0),raio*MM)]
if __name__=="__main__":
    for Lw in range(70,96,2):
        Z=corre(chicote(Lw),(1,1),F0)['Z']; print(Lw, Z, round(s11(Z),1))
