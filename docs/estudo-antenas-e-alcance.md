# Antenas LoRa a 869,5 MHz: medidas e alcance (3 de dezembro de 2026)

## Pressupostos

**Rádio** (sub-banda EU 869,40–869,65 MHz, presets Meshtastic EU_868):
- Banda de 869,40 a 869,65 MHz, centro em 869,525 MHz. Todas as antenas estão afinadas para esta frequência, não para 868 MHz.
- Limite legal de 27 dBm ERP e 10 % de duty cycle.
- O SX1262 emite até 22 dBm.
- Sensibilidade calculada com figura de ruído de 6 dB, o que bate com os −137 dBm da folha de dados em SF12 a 125 kHz.

**Placa do dispositivo** (requisitos de partida):
- 30 mm de largura.
- 70 mm de plano de massa.
- Zona de 30 × 20 mm sem cobre na ponta, para a antena.

**Simulação:**
- NEC2 (método dos momentos, com o PyNEC), com perdas no cobre.
- O NEC2 não modela o FR4. A MIFA foi afinada no ar à frequência equivalente 869,5 × √εef, com εef = 1,4 estimado para uma pista impressa em FR4 de 1,6 mm. Esta é a principal incerteza e é corrigida cortando a ponta, medindo com o NanoVNA.

## As três antenas

| | Monopolo com radiais | Chicote λ/4 na placa | MIFA impressa na placa |
|---|---|---|---|
| Para quê | referência para medir e comparar, e mais tarde a estação fixa | primeiro protótipo | versão integrada, tudo dentro da caixa |
| Medidas | elemento de 78,5 mm e 4 radiais de 80,9 mm a 45° para baixo, em fio de 1,5 mm² | fio ou chicote de 83 mm no eixo da placa, ligado por SMA | ver o desenho abaixo |
| Impedância a 869,5 MHz | 49,1 − j0,2 Ω | 67,2 − j2,3 Ω | 64,6 + j11,6 Ω (no ar escalado) |
| S11 | −40 dB | −16,6 dB | −15,8 dB |
| Banda com S11 < −10 dB | cerca de 815–940 MHz | cerca de 820–915 MHz | cerca de 850–890 MHz (estimada) |
| Ganho máximo | 2,2 dBi | 2,0 dBi | 1,3 dBi (sem perdas do FR4) |
| Ganho usado no alcance | 2,2 dBi | 1,5 dBi | −1,75 dBi (3 dB de perdas no FR4, na caixa e na adaptação) |

### MIFA: desenho

![MIFA](figuras/mifa_desenho.png)

- Pista de 1 mm de largura em FR4 de 1,6 mm, sem cobre por baixo nas duas faces.
- Curto à massa em x = 0. Alimentação a 50 Ω em x = 15 mm, ligada ao rádio por uma pista coplanar de 50 Ω.
- Meandro com 4 linhas, em y = 4, 8, 12 e 16 mm. As três primeiras vão de x = 1 a 29 mm. A última vai de x = 29 até x ≈ 6 mm (ponta nominal).
- **Desenha a última linha inteira, até x = 1 mm**, e afina cortando a ponta, já dentro da caixa. Cada milímetro cortado sobe a ressonância cerca de 5 MHz. Se o FR4 se comportar como estimado, cortas uns 5 mm. É mais fácil cortar do que acrescentar.
- Deixa espaço para uma rede de adaptação em π (três componentes 0402 ou 0603) entre o rádio e a alimentação. Começa com 0 Ω em série e sem os condensadores em paralelo.

## Adaptação

![S11](figuras/s11.png)

![Carta de Smith](figuras/smith.png)

## Diagramas de radiação

![Radiação](figuras/radiacao.png)

## Alcance estimado

### Como foi calculado

**Modelo de propagação:**
- Terra plana de dois raios, adequada para antenas baixas, com os dois nós a 1,5 m de altura.
- Mais uma perda fixa pelos obstáculos de cada ambiente:
  - campo aberto: 0 dB
  - rural com árvores ou suburbano: 12 dB
  - cidade: 25 dB
  - um dos lados dentro de casa: 32 dB
- Limitado pelo horizonte rádio.

**Orçamento de ligação:**
- 22 dBm à saída do chip, menos 1 dB de perdas na emissão e 1 dB na receção.
- Margem de 10 dB para desvanecimento.
- 5 dB de perda pelo corpo quando o dispositivo está na mão.

### Resultados (nó ↔ nó com a mesma antena, preset LongFast)

![Alcance](figuras/alcance.png)

| Antena | Campo aberto | Rural / suburbano | Cidade | Dentro de casa | Nó a 30 m de altura |
|---|---|---|---|---|---|
| Monopolo com radiais | 6,7 km | 3,3 km | 1,6 km | 1,1 km | 27,6 km (horizonte) |
| Chicote λ/4 na placa, na mão | 3,5 km | 1,7 km | 0,8 km | 0,5 km | 15,5 km |
| MIFA na placa, na mão | 2,4 km | 1,2 km | 0,6 km | 0,4 km | 10,6 km |
| MIFA na placa, pousada | 4,2 km | 2,1 km | 1,0 km | 0,7 km | 18,9 km |

Com LongSlow (SF12, 125 kHz) os alcances crescem cerca de 40 %. Com MediumFast (SF9) descem cerca de 25 %. Os valores de todos os presets estão em `resultados/alcance.json`.

### O que os números dizem

1. **A altura conta mais do que a antena.** Um único nó num ponto alto multiplica o alcance de todos os nós por 4 a 5. Um repetidor num prédio alto ou num monte vale mais do que qualquer melhoria da antena do nó portátil.
2. **A MIFA perde cerca de 3 dB para o chicote, o que dá menos 30 % de alcance.** Em troca fica tudo dentro da caixa e não há peças que partem.
3. **O corpo pesa 5 dB de cada lado.** Pousar o dispositivo num sítio alto rende mais do que trocar de antena.
4. **A rede em malha soma alcances:** cada nó pelo caminho reenvia a mensagem.

## Limites desta análise

- O FR4, a caixa e a mão não entram na simulação. Estão estimados e têm de ser medidos.
- Os modelos de propagação dão uma ordem de grandeza. O terreno real (relevo, vegetação, prédios) muda os resultados para cima e para baixo.
- Validar com o NanoVNA (S11) e com testes de alcance no terreno, comparando com um módulo LoRa de referência.

## Ficheiros

- `simulations/nec2/nec_util.py`: chamada ao NEC2.
- `simulations/nec2/monopolo.py`, `placa.py` (plano de massa e chicote), `mifa.py` e `mifa2.py`: geometria e afinação de cada antena.
- `simulations/results/*_sim.s1p`: varrimentos simulados de S11 em formato Touchstone.
- `scripts/alcance.py`: orçamento de ligação e alcance (escreve `docs/resultados/alcance.json`).
- `scripts/figuras.py`: gera as figuras e os ficheiros `.s1p`.
- Correr com Python e os pacotes numpy, matplotlib e PyNEC.
