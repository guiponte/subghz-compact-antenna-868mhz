# Estudo e Otimização de Antenas Compactas Sub-GHz (868 MHz) para Comunicações de Longo Alcance e Baixa Potência

Estudo de três antenas para um nó LoRa portátil na banda europeia de 868 MHz. A comparação vai de uma antena de referência a uma antena impressa compacta (MIFA), com modelação eletromagnética pelo método dos momentos (NEC2), adaptação de impedâncias e orçamento de ligação com estimativa de alcance.

## 1. Objetivo

- Projetar uma antena **compacta e integrada na placa** (30 × 20 mm de área livre, plano de massa de 30 × 70 mm) que funcione a **869,525 MHz**.
- Quantificar o que se perde face a soluções maiores: um **monopolo λ/4 com radiais**, usado como referência, e um **chicote λ/4** ligado por SMA.
- Traduzir as diferenças de ganho e de adaptação em **alcance de ligação**, em vários ambientes de propagação.
- Preparar a **validação experimental**: S11 em VNA, diagrama de radiação em câmara anecoica e ensaios de alcance.

## 2. Especificações regulamentares (ETSI EN 300 220 / ERC/REC 70-03)

O nó funciona como *Short Range Device* (SRD) não específico. A norma harmonizada que se aplica é a **ETSI EN 300 220-2**, e os limites da banda vêm da **ERC/REC 70-03, Anexo 1**.

| Parâmetro | Valor de projeto | Limite regulamentar |
| --- | --- | --- |
| Sub-banda | 869,40 – 869,65 MHz | 869,40 – 869,65 MHz |
| Frequência central | 869,525 MHz | — |
| Potência radiada | ≤ 21,1 dBm ERP (caso mais desfavorável: monopolo, 22 dBm no chip) | 500 mW ERP (27 dBm) |
| Ciclo de trabalho | ≤ 10 % | ≤ 10 % |
| Largura de banda do sinal | 125 / 250 kHz (LoRa) | dentro da sub-banda de 250 kHz |

Camada física LoRa considerada (transcetor SX1262, figura de ruído de 6 dB):

| Configuração | SF | BW | Sensibilidade calculada |
| --- | --- | --- | --- |
| LongFast | 11 | 250 kHz | −131,5 dBm |
| LongSlow | 12 | 125 kHz | −137,0 dBm (coincide com a folha de dados) |
| MediumFast | 9 | 250 kHz | −126,5 dBm |

> Todas as antenas estão afinadas para 869,525 MHz e não para 868 MHz, para ficarem centradas na sub-banda de maior potência.

## 3. Metodologia

- **Modelação:** NEC2 (método dos momentos, através do PyNEC), com perdas no cobre. O plano de massa da placa é modelado por uma grelha de fios com passo de 5 mm.
- **Substrato:** o NEC2 não modela dielétricos. A MIFA foi afinada no ar à frequência equivalente f·√ε<sub>ef</sub>, com ε<sub>ef</sub> ≈ 1,4, valor estimado para uma pista impressa em FR4 de 1,6 mm. **É a principal incerteza do estudo**, e o desenho prevê afinação física por corte da ponta (cerca de +5 MHz por mm cortado).
- **Propagação:** modelo de terra plana de dois raios para antenas baixas (1,5 m), com perdas fixas por obstáculos em cada ambiente (0 / 12 / 25 / 32 dB). O alcance fica limitado pelo horizonte rádio.
- **Orçamento de ligação:** 22 dBm à saída do chip, 1 dB de perdas em cada extremo, 10 dB de margem de desvanecimento e 5 dB de perda pelo corpo quando o nó está na mão.

## 4. Resultados preliminares de simulação

### Antenas estudadas

| | Monopolo com radiais | Chicote λ/4 na placa | MIFA impressa |
| --- | --- | --- | --- |
| Dimensões | elemento de 78,5 mm e 4 radiais de 80,9 mm a 45° | 83 mm no eixo da placa | meandro de 4 linhas em 30 × 20 mm |
| Z<sub>in</sub> a 869,5 MHz | 49,1 − j0,2 Ω | 67,2 − j2,3 Ω | 64,6 + j11,6 Ω (escalado para o FR4) |
| S11 | −40 dB | −16,6 dB | −15,8 dB |
| Banda com S11 < −10 dB | ≈ 815–940 MHz | ≈ 820–915 MHz | ≈ 850–890 MHz (estimada) |
| Ganho máximo | 2,2 dBi | 2,0 dBi | 1,3 dBi (sem perdas no FR4) |

![S11](docs/figuras/s11.png)

![Carta de Smith](docs/figuras/smith.png)

![Diagramas de radiação](docs/figuras/radiacao.png)

![Geometria da MIFA](docs/figuras/mifa_desenho.png)

### Alcance estimado (LongFast, mesma antena nos dois extremos)

| Antena | Campo aberto | Rural / suburbano | Urbano | Interior | Um extremo a 30 m |
| --- | --- | --- | --- | --- | --- |
| Monopolo com radiais | 6,7 km | 3,3 km | 1,6 km | 1,1 km | 27,6 km (horizonte) |
| Chicote λ/4, na mão | 3,5 km | 1,7 km | 0,8 km | 0,5 km | 15,5 km |
| MIFA, na mão | 2,4 km | 1,2 km | 0,6 km | 0,4 km | 10,6 km |
| MIFA, pousada | 4,2 km | 2,1 km | 1,0 km | 0,7 km | 18,9 km |

![Alcance](docs/figuras/alcance.png)

**Conclusões preliminares:**
1. **A MIFA custa cerca de 3 dB face ao chicote**, o que corresponde a cerca de −30 % de alcance. Em troca, fica totalmente integrada e sem peças salientes.
2. **A altura de um dos extremos pesa mais do que a antena:** um nó a 30 m multiplica o alcance por 4 a 5.
3. **A perda pelo corpo (≈ 5 dB por extremo)** pesa tanto como a diferença entre antenas.

A análise completa está em [`docs/estudo-antenas-e-alcance.md`](docs/estudo-antenas-e-alcance.md).

## 5. Próximos passos: validação experimental

0. **Simulação com o substrato (CST):** a macro `simulations/cst/mifa_868_cst.bas` monta o modelo da MIFA com o FR4 e as vias. Varrer o comprimento da ponta e o εr e analisar o S11 com `scripts/analisar_s1p.py`.
1. **Fabrico da MIFA** em FR4 de 1,6 mm, com a última linha do meandro completa e uma rede de adaptação em π (0402/0603) começando com 0 Ω em série.
2. **S11 em VNA** (NanoVNA ou VNA de laboratório, calibração SOL no conector): medir a ressonância real, estimar o ε<sub>ef</sub> efetivo e afinar por corte da ponta. Os resultados ficam em `measurements/` como ficheiros Touchstone.
3. **Adaptação:** dimensionar a rede em π a partir da impedância medida, para S11 < −10 dB em toda a sub-banda com caixa e mão presentes.
4. **Câmara anecoica:** diagrama de radiação e ganho realizado, para quantificar as perdas no FR4, na caixa e no corpo que agora são estimadas.
5. **Ensaios de alcance no terreno:** RSSI e SNR em LongFast e LongSlow, em ambiente aberto, suburbano e urbano, comparados com um módulo LoRa de referência.
6. **Banda de 433 MHz** (EU433): estudo equivalente para comparar dimensões e alcance na banda inferior.

## Estrutura do repositório

```
simulations/
  nec2/        modelos NEC2 (monopolo, chicote na placa, MIFA) e funções comuns
  cst/         macro VBA do CST para a MIFA com o FR4 incluído (ver LEIA-ME.md)
  results/     varrimentos simulados de S11 em formato Touchstone (.s1p)
measurements/  medições de VNA e câmara anecoica (por fazer)
scripts/       orçamento de ligação (alcance.py), figuras (figuras.py) e análise de .s1p (analisar_s1p.py)
docs/          relatório do estudo, figuras e resultados (alcance.json)
```

## Reproduzir os resultados

```bash
pip install numpy matplotlib PyNEC
python scripts/alcance.py     # orçamento de ligação → docs/resultados/alcance.json
python scripts/figuras.py     # figuras → docs/figuras/ e .s1p → simulations/results/
```

## Limitações

- O FR4, a caixa e a mão não estão incluídos na simulação eletromagnética: são estimados e têm de ser medidos.
- Os modelos de propagação dão uma ordem de grandeza. O terreno real (relevo, vegetação, edifícios) pode alterar os resultados nos dois sentidos.
- Os ficheiros `.s1p` em `simulations/results/` são **simulações** e não medições.
