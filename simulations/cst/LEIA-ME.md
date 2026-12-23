# Simulação da MIFA no CST Studio Suite

A macro `mifa_868_cst.bas` monta sozinha o modelo da antena impressa, já com o FR4 incluído. Isto resolve a principal incerteza da simulação NEC2, que não modela o substrato.

## O que a macro constrói

| Elemento | Valor |
|---|---|
| Placa | FR4 de 30 × 90 mm e 1,6 mm de espessura (εr = 4,4 e tan δ = 0,02 como parâmetros) |
| Plano de massa | 30 × 70 mm nas duas faces, em cobre de 35 µm, ligado por vias de 0,6 mm na periferia (passo de 5 mm) |
| Zona da antena | 30 × 20 mm na ponta, sem cobre por baixo |
| MIFA | pista de 1 mm, 4 linhas em y = 4, 8, 12 e 16 mm, curto em x = 1 mm, alimentação em x = 15 mm |
| Porta | porta discreta de 50 Ω entre a massa e o início da alimentação (folga de 1 mm) |
| Simulação | 0,7 a 1,0 GHz, fronteiras abertas, monitores de campo distante e de campo H a 869,525 MHz |

Todos os valores são parâmetros na lista de parâmetros do CST:

| Parâmetro | O que muda |
|---|---|
| `tp` | comprimento da última linha, a ponta (23 mm). Baixar o `tp` sobe a frequência, como cortar a ponta na placa real. Máximo: 25,5 mm. |
| `xf` | posição da alimentação (15 mm). Muda a parte real da impedância. |
| `eps_r`, `tand` | o FR4. Varia entre lotes e fabricantes, por isso convém varrer 4,2 a 4,6. |
| `h1`, `sp`, `wt`, `xs`, `xret`, `xr` | a geometria do meandro: altura da 1.ª linha, passo entre linhas, largura da pista e posições das voltas |

Os nomes evitam letras soltas (`w`, `W`, `t`, `d`) porque o CST não distingue maiúsculas de minúsculas nos parâmetros.

## Passos no CST (2021)

1. **Projeto novo:** *New Template* → *MW & RF & Optical* → *Antennas* → *Planar* → workflow *Time Domain*. Unidades em mm, GHz e ns, banda de 0,7 a 1,0 GHz. A macro volta a definir isto, por isso os valores do assistente não importam.
2. **Correr a macro:** no separador *Home*, *Macros* → *Edit VBA Macro* (ou *Run VBA Code…*). Cola o conteúdo de `mifa_868_cst.bas` e carrega em *Run* (F5).
   - Aparece a mensagem "Modelo da MIFA criado".
   - Tudo fica no *History List*, por isso mudar um parâmetro reconstrói o modelo.
3. **Confirmar o desenho:** placa verde, massa nas duas faces, o meandro na ponta e a porta vermelha a 15 mm do canto.
4. **Malha:** *Simulation* → *Mesh* → *Global Properties*. Põe *Cells per wavelength* em 20 e *Minimum cell* em 20 (ou *Fraction of max. cell near to model*), para a pista de 1 mm ter pelo menos 2 a 3 células na largura.
5. **Simular:** *Simulation* → *Start Simulation* (Time Domain Solver), com *Accuracy* em −40 dB.
6. **Resultados que preciso:**
   - **S11:** *1D Results* → *S-Parameters* → *S1,1*. Exporta em Touchstone: *Post-Processing* → *Import/Export* → *Touchstone*, ou botão direito no resultado → *Export*. Grava o ficheiro em `simulations/results/` com um nome como `mifa_cst_tp23_eps4.4.s1p`.
   - **Eficiência e ganho:** *2D/3D Results* → *Farfields* → *farfield (f=f0)*. Aponta a *Rad. efficiency*, a *Tot. efficiency* e o ganho máximo (*Realized Gain*), ou tira uma captura de ecrã.
7. **Varrimento (quando a primeira simulação estiver bem):** *Simulation* → *Par. Sweep*.
   - Sequência 1: `tp` de 13 a 25 em passos de 3.
   - Sequência 2: `eps_r` em 4,2, 4,4 e 4,6, com o `tp` que der melhor.
   - Exporta o S11 de cada caso.

Se o CST der erro num dos comandos da macro (os nomes de alguns métodos mudam entre versões), diz-me a linha e a mensagem de erro, que eu corrijo.

## Analisar os resultados

```bash
python scripts/analisar_s1p.py simulations/results/mifa_cst_tp23_eps4.4.s1p --png docs/figuras/s11_cst.png
```

O script mostra:
- onde ficou a ressonância e a banda com S11 < −10 dB;
- se a sub-banda de 869,40 a 869,65 MHz fica coberta;
- quanto mudar o `tp`, ou quanto cortar à ponta na placa real;
- o εef efetivo;
- uma rede de adaptação em L para 50 Ω, quando o S11 a 869,525 MHz for pior do que −15 dB.

Funciona também com os ficheiros `.s1p` do NanoVNA (pasta `measurements/vna/`). Se não tiveres Python com numpy no PC, manda-me os ficheiros `.s1p` e eu analiso-os aqui.

## Depois do CST

O comprimento `tp` e a posição `xf` que derem o melhor S11 com εr = 4,4 passam a ser as medidas da placa de teste em KiCad. Desenha-se a última linha um pouco mais comprida (`tp` + 3 mm), para afinar por corte com o NanoVNA.
