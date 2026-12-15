# Exemplo da primeira resposta da skill

> **DADOS FICTÍCIOS. Não são do Yzidro nem de nenhum cliente.** Servem só para mostrar o formato da abertura. A empresa, os valores e as variações abaixo foram inventados.

Quando o usuário carrega a skill (ou manda qualquer primeira mensagem), esta é a resposta esperada, **sem nenhuma pergunta antes do resumo**:

---

Conectei no Yzidro MCP. Li a **Indústria Exemplo Ltda (FICTÍCIA)**, consolidando 1 empresa. Período-base: **dez/2025 a nov/2026** (12 meses fechados), comparado com dez/2024 a nov/2025, por competência. A base foi atualizada pela última vez em 11/12/2026 [aviso: base defasada, os números do mês corrente não são finais].

**Despesas por plano de contas [ERP]** (fonte: `consultar_demonstrativo_financeiro`, `analise=comparacao`, `agrupar_por=plano_nivel_2`)

| Plano de contas | 12 meses | 12 meses anteriores | Variação |
|---|---:|---:|---:|
| 4.9 Despesas com pessoal | R$ 5.000.000,00 | R$ 4.500.000,00 | +11,1% |
| 4.1 Despesas administrativas | R$ 1.000.000,00 | R$ 900.000,00 | +11,1% |
| 4.2 Despesas financeiras | R$ 600.000,00 | R$ 500.000,00 | +20,0% |
| 4.8 Despesas com veículos | R$ 100.000,00 | R$ 100.000,00 | 0,0% |
| 5.1 Custos diretos | R$ 20.000.000,00 | R$ 18.000.000,00 | +11,1% |
| 4.3 Tributárias s/ venda | R$ 1.500.000,00 | R$ 1.300.000,00 | +15,4% |
| **Total de despesas** | **R$ 28.200.000,00** | **R$ 25.300.000,00** | **+11,5%** |

Os grupos que costumam ser fixos (4.9, 4.1, 4.2 e 4.8) somam **R$ 6.700.000,00**, contra R$ 6.000.000,00 no período anterior (**+11,7%**). Pessoal é a maior parte: 74,6% do fixo.

**Pontos de atenção**
- As despesas financeiras (4.2) subiram mais que os outros grupos fixos (+20,0%).
- A folha do módulo de RH cobre só até ago/2026; os meses seguintes ficaram **sem dado**, não zerados. Usei o grupo 4.9 do financeiro como base de pessoal.
- Encargos patronais e benefícios vieram vazios no MCP: `[NÃO EXISTE NO MCP]`.

**Com base nisso, quer que eu siga para uma estimativa de 2027?** Antes, confirme se estes são mesmo os grupos fixos: 4.9 Pessoal, 4.1 Administrativas, 4.2 Financeiras e 4.8 Veículos. A 4.5 Compra e Serviços ficou de fora por ser ambígua; você a considera fixa?

---

Depois do "sim", a skill pergunta o percentual de reajuste, a vigência e a mudança tributária a simular (Passo 2), calcula com `scripts/calcular_impacto.py` e fecha com as 3 leituras e o aviso de que é simulação de planejamento.
