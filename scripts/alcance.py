"""Orçamento de ligação LoRa a 869,525 MHz (sub-banda 869,40–869,65 MHz, presets Meshtastic EU_868) e alcance estimado.
Modelo: terra plana de dois raios (antenas baixas), mais perdas de obstáculos por ambiente,
limitado pelo horizonte rádio. São estimativas; medir no terreno."""
import numpy as np, json, pathlib
SAIDA = pathlib.Path(__file__).resolve().parent.parent / "docs" / "resultados" / "alcance.json"
F=869.525e6; LAMB=3e8/F
PT=22.0      # dBm, SX1262 à saída do chip
PERDA_TX=1.0 # dB, comutador e conector
PERDA_RX=1.0
MARGEM=10.0  # dB de margem de desvanecimento
NF=6.0
SNR={7:-7.5,8:-10,9:-12.5,10:-15,11:-17.5,12:-20}
def sens(sf,bw): return -174+10*np.log10(bw)+NF+SNR[sf]
PRESETS={'LongFast (SF11, 250 kHz)':(11,250e3),'LongSlow (SF12, 125 kHz)':(12,125e3),'MediumFast (SF9, 250 kHz)':(9,250e3)}
# ganho realizado (dBi) e perda de corpo (dB) por antena, em uso típico
ANTENAS={
 'Monopolo com radiais (referência)':dict(g=2.2, corpo=0.0, nota='no exterior, fixo'),
 'Chicote λ/4 na placa (SMA)':dict(g=2.0-0.5, corpo=5.0, nota='dispositivo portátil, na mão'),
 'MIFA impressa na placa':dict(g=1.25-3.0, corpo=5.0, nota='dispositivo portátil, na mão'),
 'MIFA impressa na placa, pousada':dict(g=1.25-3.0, corpo=0.0, nota='dispositivo pousado, sem corpo por perto'),
}
AMBIENTES={ # (altura emissor, altura recetor, perdas de obstáculos)
 'Campo aberto, à vista':(1.5,1.5,0),
 'Rural com árvores / suburbano':(1.5,1.5,12),
 'Cidade (prédios)':(1.5,1.5,25),
 'Um dos lados dentro de casa':(1.5,1.5,32),
 'Um nó num ponto alto (30 m)':(30,1.5,0),
}
def pl_max(a,b,sf,bw):
    A=ANTENAS[a]; B=ANTENAS[b]
    return PT-PERDA_TX+A['g']-A['corpo']+B['g']-B['corpo']-PERDA_RX-sens(sf,bw)-MARGEM
def alcance(plmax,h1,h2,obst):
    pl=plmax-obst
    d2=10**((pl+20*np.log10(h1*h2))/40)          # dois raios
    dfs=LAMB/(4*np.pi)*10**(pl/20)                # espaço livre (limite superior)
    dc=4*np.pi*h1*h2/LAMB                         # distância de transição
    d=d2 if d2>dc else dfs
    hor=4120*(np.sqrt(h1)+np.sqrt(h2))            # horizonte rádio (m)
    return min(d,hor)
if __name__=="__main__":
    out={}
    for p,(sf,bw) in PRESETS.items():
        print(f"\n{p}: sensibilidade {sens(sf,bw):.1f} dBm")
        for a in ANTENAS:
            plm=pl_max(a,a,sf,bw)
            ERP=PT-PERDA_TX+ANTENAS[a]['g']-2.15
            row={amb:alcance(plm,*v)/1000 for amb,v in AMBIENTES.items()}
            out.setdefault(p,{})[a]=dict(plmax=plm,erp=ERP,**row)
            print(f"  {a}: perda máx {plm:.1f} dB, ERP {ERP:.1f} dBm | "+" | ".join(f"{k}: {v:.1f} km" for k,v in row.items()))
    json.dump(out,open(SAIDA,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    print('Resultados em', SAIDA)
