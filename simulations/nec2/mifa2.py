"""MIFA com n linhas de meandro (versão final). Correr: python mifa2.py <frequência em MHz>
Para a MIFA em FR4, usar a frequência equivalente no ar: 869,5 × √εef (εef ≈ 1,4)."""
from mifa import grelha_xf
from placa import *
def mifa(t,d,h=4,s=4,n=4,xr=29,a=0.25,W=30,Lg=70):
    """curto em x=0, alimentação em x=d; n linhas de meandro com passo s, a última com t mm"""
    a=a*MM; P=lambda x,y:(x*MM,y*MM,0); seg=lambda L:max(1,int(round(L/2.5)))
    pts=[(0,h),(d,h),(xr,h)]; y=h; lado=1
    for i in range(1,n):
        y+=s; pts.append((pts[-1][0],y))
        alvo = (1 if lado==1 else xr) if i<n-1 else ((xr-t) if lado==1 else (1+t))
        pts.append((alvo,y)); lado*=-1
    w=[(1,3,P(d,0),P(d,h),a),(2,3,P(0,0),P(0,h),a)]; tag=3
    for (x0,y0),(x1,y1) in zip(pts[:-1],pts[1:]):
        L=math.hypot(x1-x0,y1-y0)
        if L>1e-9: w.append((tag,seg(L),P(x0,y0),P(x1,y1),a)); tag+=1
    comp=sum(math.hypot(x1-x0,y1-y0) for (x0,y0),(x1,y1) in zip(pts[:-1],pts[1:]))
    return grelha_xf(d,W,Lg)+w, comp, pts
if __name__=="__main__":
    import sys
    f=float(sys.argv[1])*1e6
    for d in [3,4,5,6,7]:
        for t in range(0,29,3):
            w,L,_=mifa(t,d); Z=corre(w,(1,1),f)['Z']
            if abs(Z.imag)<30: print(d,t,round(L),f"{Z.real:.1f}{Z.imag:+.1f}j",round(s11(Z),1))
