"""Gera as figuras e os ficheiros Touchstone simulados a partir dos modelos NEC2.

Saídas:
  docs/figuras/s11.png            S11 das três antenas (800–940 MHz)
  docs/figuras/smith.png          Carta de Smith dos mesmos varrimentos
  docs/figuras/radiacao.png       Cortes do diagrama de radiação a 869,5 MHz
  docs/figuras/mifa_desenho.png   Geometria da MIFA
  docs/figuras/alcance.png        Alcance estimado (precisa de docs/resultados/alcance.json)
  simulations/results/*.s1p       Varrimentos simulados em formato Touchstone (S11, 50 Ω)

Correr a partir da raiz do repositório:
  python scripts/alcance.py
  python scripts/figuras.py
Requisitos: Python 3, numpy, matplotlib e PyNEC.
"""
import json
import pathlib
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

RAIZ = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "simulations" / "nec2"))
from nec_util import corre, s11, F0  # noqa: E402
from placa import chicote  # noqa: E402
from mifa2 import mifa  # noqa: E402
import monopolo as M  # noqa: E402  (imprime também a afinação do monopolo)

FIG = RAIZ / "docs" / "figuras"
RES = RAIZ / "simulations" / "results"
FIG.mkdir(parents=True, exist_ok=True)
RES.mkdir(parents=True, exist_ok=True)

EEF = 1.4          # permitividade efetiva estimada da pista em FR4 de 1,6 mm
K = np.sqrt(EEF)   # a MIFA é simulada no ar à frequência equivalente f·√εef
Z0 = 50.0

GEOMETRIAS = {
    "monopolo_radiais": ("Monopolo com 4 radiais (78,5 mm)", lambda: M.geo(0.0785, 0.080855, 45), 1.0),
    "chicote_lambda4": ("Chicote λ/4 na placa (83 mm)", lambda: chicote(83), 1.0),
    "mifa_fr4": ("MIFA impressa (estimativa FR4, εef = 1,4)", lambda: mifa(23, 15)[0], K),
}

fs = np.arange(800, 941, 2)  # MHz
varrimentos = {}
for chave, (nome, geo, escala) in GEOMETRIAS.items():
    w = geo()
    Z = np.array([corre(w, (1, 1), f * 1e6 * escala)["Z"] for f in fs])
    varrimentos[chave] = Z
    gama = (Z - Z0) / (Z + Z0)
    nota = ("! Geometria simulada no ar a f·sqrt(1,4) para aproximar o FR4 de 1,6 mm.\n"
            if escala != 1.0 else "")
    linhas = [
        f"! {nome}",
        "! SIMULAÇÃO NEC2 (PyNEC, método dos momentos), não é uma medição.",
        nota.rstrip("\n"),
        f"# MHz S RI R {Z0:g}",
    ] + [f"{f:.3f} {g.real:.6f} {g.imag:.6f}" for f, g in zip(fs, gama)]
    (RES / f"{chave}_sim.s1p").write_text("\n".join(l for l in linhas if l) + "\n", encoding="utf-8")

# --- S11 ---------------------------------------------------------------
plt.figure(figsize=(8, 4.5))
for chave, (nome, _, _) in GEOMETRIAS.items():
    plt.plot(fs, s11(varrimentos[chave], Z0), label=nome)
plt.axvspan(869.4, 869.65, color="orange", alpha=.3, label="Sub-banda 869,40–869,65 MHz")
plt.axhline(-10, ls="--", c="gray", lw=.8)
plt.xlabel("Frequência (MHz)"); plt.ylabel("S11 (dB)"); plt.ylim(-30, 0)
plt.grid(alpha=.3); plt.legend(fontsize=8, loc="lower left")
plt.title("Adaptação das antenas (simulação NEC2)"); plt.tight_layout()
plt.savefig(FIG / "s11.png", dpi=150); plt.close()

# --- Carta de Smith ------------------------------------------------------
fig, ax = plt.subplots(figsize=(6.5, 6.5))
t = np.linspace(0, 2 * np.pi, 400)
ax.plot(np.cos(t), np.sin(t), c="k", lw=1)
for r in [0.2, 0.5, 1, 2, 5]:            # círculos de resistência constante
    c, rad = r / (1 + r), 1 / (1 + r)
    ax.plot(c + rad * np.cos(t), rad * np.sin(t), c="gray", lw=.5)
for x in [0.2, 0.5, 1, 2, 5]:            # arcos de reatância constante
    for s in (1, -1):
        zz = np.linspace(0, 50, 2000) + 1j * s * x
        g = (zz - 1) / (zz + 1)
        ax.plot(g.real, g.imag, c="gray", lw=.5)
ax.plot([-1, 1], [0, 0], c="gray", lw=.5)
i0 = int(np.argmin(abs(fs - 869.5)))
for chave, (nome, _, _) in GEOMETRIAS.items():
    g = (varrimentos[chave] - Z0) / (varrimentos[chave] + Z0)
    linha, = ax.plot(g.real, g.imag, label=nome)
    ax.plot(g.real[i0], g.imag[i0], "o", c=linha.get_color())
ax.set_aspect("equal"); ax.set_xlim(-1.05, 1.05); ax.set_ylim(-1.05, 1.05); ax.axis("off")
ax.set_title("Carta de Smith, 800–940 MHz (● = 869,5 MHz, Z0 = 50 Ω)")
ax.legend(fontsize=7, loc="lower left"); plt.tight_layout()
plt.savefig(FIG / "smith.png", dpi=150); plt.close()

# --- Diagramas de radiação (ganho total, dBi) ---------------------------
fig, axs = plt.subplots(1, 2, subplot_kw={"projection": "polar"}, figsize=(10, 4.8))
for chave, (nome, geo, escala) in GEOMETRIAS.items():
    r = corre(geo(), (1, 1), F0 * escala, rp=True)
    thu, phu = np.asarray(r["th"]), np.asarray(r["ph"])
    # o NEC2 devolve o ganho com φ no ciclo exterior e θ no interior → matriz [θ, φ]
    G = np.asarray(r["G"]).reshape(len(phu), len(thu)).T
    Gm = np.maximum(G, -30)
    # corte vertical (φ = 0°/180°) e corte horizontal (θ = 90°)
    j0, j180 = int(np.argmin(abs(phu - 0))), int(np.argmin(abs(phu - 180)))
    ang = np.concatenate([np.radians(thu), 2 * np.pi - np.radians(thu[::-1])])
    axs[0].plot(ang, np.concatenate([Gm[:, j0], Gm[::-1, j180]]), label=f"{nome} (máx. {r['gmax']:.1f} dBi)")
    i90 = int(np.argmin(abs(thu - 90)))
    axs[1].plot(np.radians(np.append(phu, phu[0])), np.append(Gm[i90, :], Gm[i90, 0]), label=nome)
axs[0].set_title("Corte vertical (φ = 0°), dBi", fontsize=10); axs[0].set_theta_zero_location("N"); axs[0].set_theta_direction(-1)
axs[1].set_title("Corte horizontal (θ = 90°), dBi", fontsize=10)
for a in axs:
    a.set_rlim(-30, 5); a.set_rticks([-30, -20, -10, 0])
axs[0].legend(fontsize=7, loc="upper center", bbox_to_anchor=(1.1, -0.08), ncol=1)
plt.suptitle("Diagramas de radiação simulados a 869,5 MHz (NEC2, sem caixa nem FR4)")
plt.tight_layout(); plt.savefig(FIG / "radiacao.png", dpi=150, bbox_inches="tight"); plt.close()

# --- Desenho da MIFA -----------------------------------------------------
w, L, pts = mifa(23, 15)
fig, ax = plt.subplots(figsize=(6, 7.5))
ax.add_patch(plt.Rectangle((0, -70), 30, 70, color="#c8a24a", alpha=.5))
ax.text(15, -35, "Plano de massa\n(cobre nas 2 faces)\n30 × 70 mm", ha="center", va="center")
ax.add_patch(plt.Rectangle((0, 0), 30, 20, fill=False, ls="--", ec="gray"))
ax.text(15, 21, "zona sem cobre 30 × 20 mm", ha="center", fontsize=7, color="gray")
ax.plot([p[0] for p in pts], [p[1] for p in pts], c="#b33", lw=3)
ax.plot([0, 0], [0, 4], c="#b33", lw=3); ax.plot([15, 15], [0, 4], c="#36c", lw=3)
ax.annotate("curto à massa (x=0)", (0, 2), (-14, -6), fontsize=8, arrowprops=dict(arrowstyle="->"))
ax.annotate("alimentação 50 Ω (x=15)", (15, 2), (17, -8), fontsize=8, arrowprops=dict(arrowstyle="->"))
ax.annotate("ponta: cortar aqui para subir a frequência\n(≈ +5 MHz por mm)", (6, 16), (-14, 25), fontsize=8,
            arrowprops=dict(arrowstyle="->"))
for y in [4, 8, 12, 16]:
    ax.text(31, y, f"y={y}", fontsize=7, va="center")
ax.set_xlim(-16, 40); ax.set_ylim(-72, 32); ax.set_aspect("equal"); ax.set_xlabel("mm"); ax.set_ylabel("mm")
ax.set_title("MIFA para 869,5 MHz — pista de 1 mm, FR4 1,6 mm"); plt.tight_layout()
plt.savefig(FIG / "mifa_desenho.png", dpi=150); plt.close()

# --- Alcance -------------------------------------------------------------
d = json.loads((RAIZ / "docs" / "resultados" / "alcance.json").read_text(encoding="utf-8"))["LongFast (SF11, 250 kHz)"]
amb = ["Campo aberto, à vista", "Rural com árvores / suburbano", "Cidade (prédios)",
       "Um dos lados dentro de casa", "Um nó num ponto alto (30 m)"]
ants = list(d.keys())
fig, ax = plt.subplots(figsize=(9, 5)); x = np.arange(len(amb)); wd = 0.2
for i, a in enumerate(ants):
    b = ax.bar(x + (i - 1.5) * wd, [d[a][k] for k in amb], wd, label=a)
    ax.bar_label(b, fmt="%.1f", fontsize=6)
ax.set_xticks(x, ["Campo aberto,\nà vista", "Rural com árvores\n/ suburbano", "Cidade\n(prédios)",
                  "Um dos lados\ndentro de casa", "Um nó num ponto\nalto (30 m)"], fontsize=8)
ax.set_ylabel("Alcance estimado (km)"); ax.set_yscale("log")
ax.set_title("Alcance nó↔nó com a mesma antena — LoRa SF11/250 kHz (LongFast), margem 10 dB")
ax.legend(fontsize=7); ax.grid(axis="y", alpha=.3)
plt.tight_layout(); plt.savefig(FIG / "alcance.png", dpi=150); plt.close()
print("Figuras em", FIG, "e ficheiros .s1p em", RES)
