"""Funções comuns: corre uma geometria de fios no NEC2 (PyNEC) e devolve a impedância
(e, opcionalmente, o diagrama de radiação). Frequência de projeto: 869,525 MHz."""
import numpy as np, math
from PyNEC import nec_context
F0=869.525e6
COBRE=5.8e7
def corre(wires, feed, f, rp=False, ld=True):
    """wires: lista (tag, segs, p1, p2, raio) em metros. feed: (tag, seg)."""
    c=nec_context(); g=c.get_geometry()
    for t,n,p1,p2,a in wires: g.wire(t,n,*p1,*p2,a,1,1)
    c.geometry_complete(0); c.gn_card(-1,0,0,0,0,0,0,0)
    if ld: c.ld_card(5,0,0,0,COBRE,0,0)
    c.ex_card(0,feed[0],feed[1],0,1.0,0,0,0,0,0)
    c.fr_card(0,1,f/1e6,0)
    out={}
    if rp:
        c.rp_card(0,37,72,0,0,0,1,0,0,5,5,0,0)
        r=c.get_radiation_pattern(0)
        G=np.array(r.get_gain_tot())
        out['eff']=float(r.get_average_power_gain())
        out['gmax']=float(G.max()); out['G']=G; out['th']=np.array(r.get_theta_angles()); out['ph']=np.array(r.get_phi_angles())
    else:
        c.xq_card(0)
    ip=c.get_input_parameters(0)
    out['Z']=complex(ip.get_impedance()[0])
    return out
def s11(Z,z0=50): return 20*np.log10(abs((Z-z0)/(Z+z0)))
