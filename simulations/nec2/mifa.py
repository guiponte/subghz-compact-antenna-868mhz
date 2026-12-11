"""MIFA (IFA em meandro) impressa na zona sem cobre da placa — primeira versão (2 linhas).
Correr: python mifa.py [frequência em MHz]"""
from placa import *
def grelha_xf(xf,W=30,Lg=70,p=5,a=0.5):
    w=[]; t=100
    xs=np.arange(0,W+0.01,p); ys=np.arange(-Lg,0.01,p)
    for y in ys:
        xr=sorted(set(list(xs)+([xf] if y==0 else [])))
        for x0,x1 in zip(xr[:-1],xr[1:]):
            w.append((t,1,(x0*MM,y*MM,0),(x1*MM,y*MM,0),a*MM)); t+=1
    for x in xs:
        for y0,y1 in zip(ys[:-1],ys[1:]):
            w.append((t,1,(x*MM,y0*MM,0),(x*MM,y1*MM,0),a*MM)); t+=1
    return w
def mifa(t,d,h=5,s=5,xr=29,a=0.25):
    """IFA em meandro na zona livre por cima da massa (y>0). curto em x=0, alimentação em x=d.
    braço: y=h de 0 a xr, sobe s, volta a 0? não: volta até x=1, sobe s, e anda t mm."""
    xf=d
    P=lambda x,y:(x*MM,y*MM,0)
    seg=lambda L: max(1,int(round(L/2.5)))
    pts=[(0,h),(xf,h),(xr,h),(xr,h+s),(1,h+s),(1,h+2*s),(1+t,h+2*s)]
    a=a*MM
    w=[(1,3,P(xf,0),P(xf,h),a), (2,3,P(0,0),P(0,h),a)]
    tag=3
    for (x0,y0),(x1,y1) in zip(pts[:-1],pts[1:]):
        L=math.hypot(x1-x0,y1-y0)
        if L>0: w.append((tag,seg(L),P(x0,y0),P(x1,y1),a)); tag+=1
    return grelha_xf(xf)+w
def comp(t,h=5,s=5,xr=29): return xr+s+(xr-1)+s+t   # comprimento do braço desde o curto
if __name__=="__main__":
    import sys
    f=float(sys.argv[1])*1e6 if len(sys.argv)>1 else F0
    for d in [3,4,5,6]:
        for t in range(4,29,4):
            Z=corre(mifa(t,d),(1,1),f)['Z']; print(d,t,comp(t),f"{Z.real:.1f}{Z.imag:+.1f}j",round(s11(Z),1))
