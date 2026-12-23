"""Analisa um ficheiro Touchstone .s1p (exportado do CST ou medido no NanoVNA).

Diz onde está a ressonância, que banda cumpre S11 < -10 dB, se a sub-banda
869,40-869,65 MHz está coberta, quanto cortar à ponta da MIFA, o εef efetivo
e uma rede de adaptação em L para 50 Ω à frequência central.

Uso:
    python scripts/analisar_s1p.py ficheiro.s1p [--mhz-por-mm 5] [--png figura.png]
"""
import argparse, cmath, math, sys
import numpy as np

F0 = 869.525e6            # centro da sub-banda Meshtastic EU_868
BANDA = (869.40e6, 869.65e6)
Z0 = 50.0


def ler_s1p(caminho):
    """Lê .s1p em qualquer formato (MA, DB, RI) e unidade (Hz, kHz, MHz, GHz)."""
    escala = {'HZ': 1, 'KHZ': 1e3, 'MHZ': 1e6, 'GHZ': 1e9}
    unid, fmt, zref = 'GHZ', 'MA', 50.0
    f, s = [], []
    with open(caminho, encoding='utf-8', errors='ignore') as fh:
        for linha in fh:
            linha = linha.split('!')[0].strip()
            if not linha:
                continue
            if linha.startswith('#'):
                p = linha[1:].upper().split()
                for i, tok in enumerate(p):
                    if tok in escala:
                        unid = tok
                    elif tok in ('MA', 'DB', 'RI'):
                        fmt = tok
                    elif tok == 'R' and i + 1 < len(p):
                        zref = float(p[i + 1])
                continue
            v = [float(x.replace(',', '.')) for x in linha.split()]
            if len(v) < 3:
                continue
            a, b = v[1], v[2]
            if fmt == 'RI':
                g = complex(a, b)
            elif fmt == 'MA':
                g = cmath.rect(a, math.radians(b))
            else:
                g = cmath.rect(10 ** (a / 20), math.radians(b))
            f.append(v[0] * escala[unid]); s.append(g)
    if not f:
        sys.exit(f'Sem dados em {caminho}')
    return np.array(f), np.array(s), zref


def banda_10db(f, sdb):
    """Intervalo contínuo com S11 < -10 dB à volta do mínimo."""
    i = int(np.argmin(sdb))
    if sdb[i] > -10:
        return None
    a = i
    while a > 0 and sdb[a - 1] < -10:
        a -= 1
    b = i
    while b < len(f) - 1 and sdb[b + 1] < -10:
        b += 1
    return f[a], f[b]


def rede_L(z, f, z0=Z0):
    """Rede em L (sem perdas) de z0 para a carga z. Devolve até duas soluções."""
    w = 2 * math.pi * f
    R, X = z.real, z.imag
    sol = []
    def comp(x, serie):
        # x: reatância (série) ou susceptância (paralelo)
        if serie:
            return ('L', x / w * 1e9, 'nH') if x > 0 else ('C', -1 / (w * x) * 1e12, 'pF')
        return ('C', x / w * 1e12, 'pF') if x > 0 else ('L', -1 / (w * x) * 1e9, 'nH')
    if R > z0:   # paralelo junto à carga, série do lado da fonte
        for sg in (1, -1):
            B = (X + sg * math.sqrt(R / z0) * math.sqrt(R * R + X * X - z0 * R)) / (R * R + X * X)
            Xs = 1 / B + X * z0 / R - z0 / (B * R)
            sol.append(('paralelo junto à antena', comp(B, False), 'série do lado do rádio', comp(Xs, True)))
    else:        # série junto à carga, paralelo do lado da fonte
        for sg in (1, -1):
            Xs = sg * math.sqrt(R * (z0 - R)) - X
            B = sg * math.sqrt((z0 - R) / R) / z0
            sol.append(('série junto à antena', comp(Xs, True), 'paralelo do lado do rádio', comp(B, False)))
    return sol


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('s1p')
    ap.add_argument('--mhz-por-mm', type=float, default=5.0,
                    help='subida da ressonância por mm cortado na ponta (simulação: ~5)')
    ap.add_argument('--eef-ref', type=float, default=1.4, help='εef assumido no projeto')
    ap.add_argument('--png', help='guardar gráfico de S11')
    a = ap.parse_args()

    f, s, zref = ler_s1p(a.s1p)
    sdb = 20 * np.log10(np.maximum(np.abs(s), 1e-12))
    i = int(np.argmin(sdb)); fres = f[i]
    z = lambda g: zref * (1 + g) / (1 - g)
    g0 = np.interp(F0, f, s.real) + 1j * np.interp(F0, f, s.imag)
    z0 = z(g0); s0 = 20 * math.log10(abs(g0))
    bw = banda_10db(f, sdb)

    print(f'Ficheiro: {a.s1p}  ({len(f)} pontos, {f[0]/1e6:.1f}-{f[-1]/1e6:.1f} MHz)')
    print(f'Ressonância (S11 mínimo): {fres/1e6:.1f} MHz, {sdb[i]:.1f} dB')
    if bw:
        print(f'Banda S11 < -10 dB: {bw[0]/1e6:.1f}-{bw[1]/1e6:.1f} MHz ({(bw[1]-bw[0])/1e6:.1f} MHz)')
        coberta = bw[0] <= BANDA[0] and bw[1] >= BANDA[1]
    else:
        print('Banda S11 < -10 dB: nenhuma (antena desadaptada)')
        coberta = False
    print(f'A 869,525 MHz: S11 = {s0:.1f} dB, Zin = {z0.real:.1f} {z0.imag:+.1f}j Ω')
    print('Sub-banda 869,40-869,65 MHz coberta:', 'SIM' if coberta else 'NÃO')

    df = (F0 - fres) / 1e6
    if abs(df) < 2:
        print('Afinação: a ressonância já está na sub-banda. Não cortar.')
    elif df > 0:
        print(f'Afinação: está {df:.1f} MHz abaixo. Cortar cerca de {df/a.mhz_por_mm:.1f} mm à ponta '
              f'(no CST: diminuir tp {df/a.mhz_por_mm:.1f} mm). Cortar aos poucos e medir.')
    else:
        print(f'Afinação: está {-df:.1f} MHz acima. A ponta é curta: no CST aumentar tp {-df/a.mhz_por_mm:.1f} mm; '
              'na placa já feita, só dá para compensar com a rede de adaptação.')
    eef = a.eef_ref * (fres / F0) ** -2 if abs(df) >= 2 else a.eef_ref
    print(f'εef efetivo estimado (se o desenho previa {a.eef_ref} para 869,5 MHz): {eef:.2f}')

    if s0 > -15:
        if abs(df) >= 2:
            print('\nNota: afinar primeiro o comprimento (corte) e voltar a medir; a rede abaixo é só para o estado atual.')
        print('\nRede de adaptação em L para 50 Ω a 869,525 MHz (valores ideais, escolher o mais próximo da série E12/E24):')
        for k, (p1, c1, p2, c2) in enumerate(rede_L(z0, F0), 1):
            print(f'  Solução {k}: {c1[0]} de {c1[1]:.2f} {c1[2]} em {p1}; {c2[0]} de {c2[1]:.2f} {c2[2]} em {p2}')
    else:
        print('\nAdaptação já boa (S11 < -15 dB): deixar 0 Ω em série e os paralelos por montar.')

    if a.png:
        import matplotlib; matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        plt.figure(figsize=(8, 4.5))
        plt.plot(f / 1e6, sdb)
        plt.axvspan(*(np.array(BANDA) / 1e6), color='orange', alpha=.3, label='EU_868 869,4-869,65 MHz')
        plt.axhline(-10, ls='--', c='gray', lw=.8)
        plt.xlabel('Frequência (MHz)'); plt.ylabel('S11 (dB)'); plt.grid(alpha=.3); plt.legend()
        plt.title(a.s1p.replace('\\', '/').split('/')[-1]); plt.tight_layout(); plt.savefig(a.png, dpi=150)
        print('Gráfico:', a.png)


if __name__ == '__main__':
    main()
