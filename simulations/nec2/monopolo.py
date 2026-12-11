"""Monopolo λ/4 com 4 radiais inclinados (antena de referência).
Correr: python monopolo.py"""
from nec_util import *
A=0.69e-3
def geo(L,R,ang=45,nr=4):
    w=[(1,17,(0,0,0),(0,0,L),A)]
    for i in range(nr):
        phi=2*math.pi*i/nr; h=R*math.cos(math.radians(ang)); v=-R*math.sin(math.radians(ang))
        w.append((2+i,17,(0,0,0),(h*math.cos(phi),h*math.sin(phi),v),A))
    return w
best=(0,0.0785,0.080855,45,0)
if 0:
  best=None
  for ang in [30,40,45,50]:
    for L in np.arange(0.076,0.088,0.0005):
      R=L*1.03
      Z=corre(geo(L,R,ang),(1,1),F0)['Z']; s=s11(Z)
      if best is None or s<best[0]: best=(s,L,R,ang,Z)
print('melhor',best)
s,L,R,ang,Z=best
for dr in [0.95,1.0,1.05]:
  pass
r=corre(geo(L,R,ang),(1,1),F0,rp=True)
print('Z',r['Z'],'S11',s11(r['Z']),'Gmax',r['gmax'],'eff',r['eff'])
fs=np.arange(840e6,900e6,2e6)
print([round(s11(corre(geo(L,R,ang),(1,1),f)['Z']),1) for f in fs])
