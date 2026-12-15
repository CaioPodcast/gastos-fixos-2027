# Exemplo do fluxo completo (dados fictícios)

Passo 1, relatório 2025 x 2026, projeção 2027 e pressão sobre o preço. Rodado por `python3 -I scripts/autoteste.py --escrever`, que também confere se os números fecham.

---

## Parte 1. Relatório comparativo

> **DADOS FICTÍCIOS. Não são do Yzidro nem de nenhum cliente.**

**Empresas lidas:** Indústria Exemplo Ltda (FICTÍCIA). **Base atualizada em:** 11/12/2026 06:29 (FICTÍCIO).

## Despesas por plano de contas: 2025 x 2026

Todos os valores [ERP]. A variação compara 2026 (jan a nov) com o mesmo período de 2025. O ano 2025 completo aparece só como referência.

| Plano de contas | Tipo | 2025 completo | 2025 (jan a nov) | 2026 (jan a nov) | Variação % | Variação R$ |
|---|---|---:|---:|---:|---:|---:|
| 4.9 Despesas com pessoal | Fixo | R$ 5.000.000,00 | R$ 4.580.000,00 | R$ 5.150.000,00 | +12,4% | R$ 570.000,00 |
| 4.1 Despesas administrativas | Fixo | R$ 1.000.000,00 | R$ 915.000,00 | R$ 1.030.000,00 | +12,6% | R$ 115.000,00 |
| 4.2 Despesas financeiras | Fixo | R$ 600.000,00 | R$ 548.000,00 | R$ 660.000,00 | +20,4% | R$ 112.000,00 |
| 4.8 Despesas com veículos | Fixo | R$ 100.000,00 | R$ 92.000,00 | R$ 98.000,00 | +6,5% | R$ 6.000,00 |
| **Subtotal fixo** | | **R$ 6.700.000,00** | **R$ 6.135.000,00** | **R$ 6.938.000,00** | **+13,1%** | **R$ 803.000,00** |
| 4.5 Despesas com compra e serviços | A confirmar | R$ 240.000,00 | R$ 220.000,00 | R$ 215.000,00 | -2,3% | R$ -5.000,00 |
| **Subtotal a confirmar** | | **R$ 240.000,00** | **R$ 220.000,00** | **R$ 215.000,00** | **-2,3%** | **R$ -5.000,00** |
| 5.1 Custos diretos | Variável | R$ 20.000.000,00 | R$ 18.300.000,00 | R$ 20.700.000,00 | +13,1% | R$ 2.400.000,00 |
| 4.3 Despesas tributárias s/ venda | Variável | R$ 1.500.000,00 | R$ 1.375.000,00 | R$ 1.420.000,00 | +3,3% | R$ 45.000,00 |
| 4.4 Despesas com venda | Variável | R$ 900.000,00 | R$ 825.000,00 | R$ 780.000,00 | -5,5% | R$ -45.000,00 |
| **Subtotal variável** | | **R$ 22.400.000,00** | **R$ 20.500.000,00** | **R$ 22.900.000,00** | **+11,7%** | **R$ 2.400.000,00** |
| 6.1 Investimentos diretos | Investimento | R$ 700.000,00 | R$ 640.000,00 | R$ 950.000,00 | +48,4% | R$ 310.000,00 |
| **Subtotal investimento** | | **R$ 700.000,00** | **R$ 640.000,00** | **R$ 950.000,00** | **+48,4%** | **R$ 310.000,00** |
| **Total das despesas listadas** | | **R$ 30.040.000,00** | **R$ 27.495.000,00** | **R$ 31.003.000,00** | **+12,8%** | **R$ 3.508.000,00** |

Fontes:
- FICTÍCIO (em um caso real: consultar_demonstrativo_financeiro, analise=comparacao, agrupar_por=plano_nivel_2, tipo_data=emissao)


**Quer que eu faça a projeção para 2027?**

---

## Parte 2. Projeção 2027 (o usuário aceitou e informou reajuste de 6% em maio, fictício)

> **DADOS FICTÍCIOS. Não são do Yzidro nem de nenhum cliente.**

**Período-base:** 2025-12 a 2026-11 | **Ano projetado:** 2027

## 1. Conta aberta por categoria

Legenda: [ERP] veio do Yzidro | [PREMISSA] informada pelo usuário | [ESTIMATIVA] calculada aqui

| Categoria | Período-base [ERP] | Linha de base 2027 [ESTIMATIVA] | Premissas aplicadas [PREMISSA] | Projetado 2027 [ESTIMATIVA] | Diferença |
|---|---:|---:|---|---:|---:|
| Despesas com pessoal (4.9) | R$ 5.630.000,00 | R$ 6.330.676,86 | reajuste 6,00% a partir de mai | R$ 6.589.751,09 | R$ 259.074,24 |
| Despesas administrativas (4.1) | R$ 1.114.000,00 | R$ 1.254.010,93 | nenhuma | R$ 1.254.010,93 | R$ 0,00 |
| Despesas financeiras (4.2) | R$ 708.000,00 | R$ 852.700,73 | nenhuma | R$ 852.700,73 | R$ 0,00 |
| Despesas com veículos (4.8) | R$ 106.400,00 | R$ 113.339,13 | nenhuma | R$ 113.339,13 | R$ 0,00 |
| **Total** | R$ 7.558.400,00 | R$ 8.550.727,65 | | R$ 8.809.801,88 | R$ 259.074,24 |

## 2. Contas para conferir

**Despesas com pessoal (4.9)** (fonte: FICTÍCIO (em um caso real: consultar_demonstrativo_financeiro, analise=serie, plano 4.9); dado: FICTICIO)
- Média mensal do período-base: R$ 5.630.000,00 / 12 = R$ 469.166,67
- crescimento histórico 12,45% (relatório comparativo, mesmo período dos dois anos)
- Linha de base 2027 = R$ 5.630.000,00 × (1 + 12,45%) = R$ 6.330.676,86
- reajuste: 6,00% nos 8 meses de mai a dez (valor do mês × 1,0600)
- Projetado 2027 = R$ 6.589.751,09; diferença sobre a linha de base = R$ 259.074,24

**Despesas administrativas (4.1)** (fonte: FICTÍCIO (em um caso real: consultar_demonstrativo_financeiro, analise=serie, plano 4.1); dado: FICTICIO)
- Média mensal do período-base: R$ 1.114.000,00 / 12 = R$ 92.833,33
- crescimento histórico 12,57% (relatório comparativo, mesmo período dos dois anos)
- Linha de base 2027 = R$ 1.114.000,00 × (1 + 12,57%) = R$ 1.254.010,93

**Despesas financeiras (4.2)** (fonte: FICTÍCIO (em um caso real: consultar_demonstrativo_financeiro, analise=serie, plano 4.2); dado: FICTICIO)
- Média mensal do período-base: R$ 708.000,00 / 12 = R$ 59.000,00
- crescimento histórico 20,44% (relatório comparativo, mesmo período dos dois anos)
- Linha de base 2027 = R$ 708.000,00 × (1 + 20,44%) = R$ 852.700,73

**Despesas com veículos (4.8)** (fonte: FICTÍCIO (em um caso real: consultar_demonstrativo_financeiro, analise=serie, plano 4.8); dado: FICTICIO)
- Média mensal do período-base: R$ 106.400,00 / 12 = R$ 8.866,67
- crescimento histórico 6,52% (relatório comparativo, mesmo período dos dois anos)
- Linha de base 2027 = R$ 106.400,00 × (1 + 6,52%) = R$ 113.339,13

## 3. Mês a mês (total dos gastos fixos)

| Mês | Linha de base | Projetado | Diferença |
|---|---:|---:|---:|
| jan | R$ 659.716,21 | R$ 659.716,21 | R$ 0,00 |
| fev | R$ 668.979,45 | R$ 668.979,45 | R$ 0,00 |
| mar | R$ 678.242,68 | R$ 678.242,68 | R$ 0,00 |
| abr | R$ 687.505,92 | R$ 687.505,92 | R$ 0,00 |
| mai | R$ 697.894,83 | R$ 728.929,77 | R$ 31.034,93 |
| jun | R$ 708.283,75 | R$ 739.656,02 | R$ 31.372,27 |
| jul | R$ 718.672,67 | R$ 750.382,28 | R$ 31.709,61 |
| ago | R$ 731.312,95 | R$ 763.359,90 | R$ 32.046,94 |
| set | R$ 741.701,87 | R$ 774.086,15 | R$ 32.384,28 |
| out | R$ 754.342,15 | R$ 787.063,77 | R$ 32.721,62 |
| nov | R$ 803.021,75 | R$ 838.442,06 | R$ 35.420,31 |
| dez | R$ 701.053,41 | R$ 733.437,69 | R$ 32.384,28 |

## 4. Pontos de partida para as 3 leituras

- Maior impacto: **Despesas com pessoal (4.9)**, R$ 259.074,24 de diferença.
- Mês de maior gasto projetado: **nov**; mês de maior diferença: **nov**.
- O que revisar: veja o que ficou como [DADO AUSENTE] e confirme as premissas com o usuário.

_Simulação de planejamento, não é consultoria tributária. Valide com o contador._


---

## Parte 3. Pressão sobre o preço

> **DADOS FICTÍCIOS. Não são do Yzidro nem de nenhum cliente.**

## Pressão estimada sobre o preço em 2027

Legenda: [ERP] veio do Yzidro | [PREMISSA] informada pelo usuário | [ESTIMATIVA] calculada aqui | [OFICIAL] alíquota de fonte oficial

**Alíquotas usadas [OFICIAL]**

- CBS 10,4% (2027). Fonte: Resolução do Senado Federal nº 61/2026 (DOU de 11/12/2026): alíquota de referência da CBS de 10,5% para 2027 (https://www2.camara.leg.br/legin/fed/ressen/2026/resolucao-61-10-dezembro-2026-800467-publicacaooriginal-182479-pl.html). Em 2027 e 2028 a CBS é reduzida em 0,1 ponto percentual (Ministério da Fazenda, https://www2.camara.leg.br/atividade-legislativa/comissoes/grupos-de-trabalho/57a-legislatura/grupo-de-trabalho-sobre-a-regulamentacao-da-reforma-tributaria-plp-68-de-2024/apresentacoes-em-eventos/2024.06.19BernardAppyAliquotasdeReferencia.pdf), portanto 10,4%.
- IBS 0,1% (2027). Fonte: IBS de 0,1% em 2027 e 2028, sendo 0,05% estadual e 0,05% municipal (Ministério da Fazenda, mesma apresentação de junho de 2024 citada acima).

**Conta aberta**

| Item | Conta | Valor |
|---|---|---:|
| Receita bruta [ERP] | FICTÍCIO (em um caso real: consultar_demonstrativo_financeiro, analise=dre, receita bruta e CMV dos 12 meses do período-base) | R$ 31.000.000,00 |
| CMV [ERP] | FICTÍCIO (em um caso real: consultar_demonstrativo_financeiro, analise=dre, receita bruta e CMV dos 12 meses do período-base) | R$ 20.900.000,00 |
| Compras que geram crédito [PREMISSA] | R$ 20.900.000,00 × 80,0% | R$ 16.720.000,00 |
| CBS + IBS sobre vendas [ESTIMATIVA] | R$ 31.000.000,00 × 10,5% | R$ 3.255.000,00 |
| (-) Crédito sobre compras [ESTIMATIVA] | R$ 16.720.000,00 × 10,5% | R$ 1.755.600,00 |
| CBS + IBS líquidos [ESTIMATIVA] | débito - crédito | R$ 1.499.400,00 |
| PIS/Cofins que paga hoje [PREMISSA] | R$ 31.000.000,00 × 3,65% | R$ 1.131.500,00 |
| **Variação de tributo** [ESTIMATIVA] | CBS+IBS líquidos - PIS/Cofins | **R$ 367.900,00** |
| **Variação dos gastos fixos** [ESTIMATIVA] | projeção: reajuste e premissas sobre a linha de base | **R$ 259.074,24** |
| Variação do custo variável | não informada pelo usuário; **não estimada** | R$ 0,00 |
| **Pressão total** [ESTIMATIVA] | soma das variações | **R$ 626.974,24** |

**Impacto percentual [ESTIMATIVA]**

- Sobre o custo: R$ 626.974,24 / R$ 29.450.727,65 (CMV + gastos fixos da linha de base) = **2,13%**
- Sobre o preço, para manter o mesmo resultado em reais: R$ 626.974,24 / R$ 31.000.000,00 (receita) = **2,02%**
- Variante com o crescimento histórico dos gastos fixos incluído: a variação dos fixos passa a R$ 1.251.401,88 (projetado 2027 contra o período-base), a pressão total a R$ 1.619.301,88 e o impacto sobre o preço a **5,22%**.
- Sensibilidade: cada +10 pontos percentuais de compras com crédito reduzem a pressão em cerca de R$ 219.450,00.

**Limites desta estimativa**

- É estimativa de planejamento, não precificação fechada: o preço de cada produto depende de alíquota por item (reduções, regimes específicos), crédito real e concorrência.
- A receita bruta foi usada como base de cálculo e o crédito vem da premissa informada; ICMS e ISS seguem em vigor em 2027 e ficaram de fora.
- Conferir se a empresa está no regime regular ou no Simples Nacional: a conta acima vale para o regime regular.

_Simulação de planejamento, não é consultoria tributária. Valide com o contador._

