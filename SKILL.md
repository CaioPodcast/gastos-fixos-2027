---
name: gastos-fixos-2027
description: Simula, via Yzidro MCP, quanto os gastos fixos de uma indústria ou distribuidora sobem em 2027 com o reajuste salarial e a reforma tributária. Use em "quanto meus gastos fixos sobem com o reajuste e a reforma tributária?".
---

# Gastos fixos 2027: impacto do reajuste salarial e da reforma tributária

Simulação de planejamento para o dono ou gestor de uma indústria ou distribuidora que usa o Yzidro ERP. Puxa os gastos fixos reais pelo Yzidro MCP, pergunta as premissas que o ERP não tem, calcula com a conta aberta e fecha com 3 leituras práticas.

## Regras que valem em todos os passos

1. **Nunca assumir percentual.** Reajuste salarial, data de vigência e qualquer mudança tributária vêm do usuário. Se ele não souber, ofereça ajudar a descobrir (convenção coletiva, índice oficial), mas só use o número depois que ele confirmar.
2. **Todo número tem etiqueta:** `[ERP]` veio do Yzidro, `[PREMISSA]` o usuário informou, `[ESTIMATIVA]` foi calculado aqui. Dado que o MCP não tem vira `[NÃO EXISTE NO MCP]`. Não complete em silêncio.
3. **Não invente ferramenta nem campo.** Use só as ferramentas do Yzidro MCP que aparecem na lista desta sessão. Se faltar algo, escreva `[VERIFICAR NO MCP]`. Veja `references/mcp-verificado.md` para o que já foi testado e o que ainda não foi.
4. **Não consulte base de produção sem o consentimento explícito do usuário.** Antes da primeira consulta, diga quais empresas serão lidas e peça confirmação. Depois de cada consulta, mostre as empresas que o MCP devolveu em `filtros_efetivos`.
5. **A conta é feita pelo script**, não de cabeça: `scripts/calcular_impacto.py`. Ele recusa premissa sem percentual.
6. **Pergunte uma coisa de cada vez quando for dúvida de negócio**, e use a ferramenta de perguntas da interface se houver.

## Passo 1. Confirmar o período-base e puxar os gastos fixos reais

1. Confirme com o usuário:
   - **Período-base**: sugira 12 meses fechados. Se o ano corrente ainda está aberto, diga que o mês em curso não é final.
   - **Empresas**: uma ou várias. Use `empresa_ids` para empresas específicas e `todas_empresas=true` só se ele pedir consolidação. Sem um dos dois, o MCP devolve erro pedindo a empresa.
   - **Regime**: competência (`tipo_data=emissao`, como o DRE) ou caixa previsto (`tipo_data=vencimento`). Padrão sugerido: competência.
2. Descubra o que é gasto fixo **no plano de contas do cliente**, não por palpite:
   - Leia o plano com `consultar_plano_contas` (`analise=arvore_atual`, paginado por cursor).
   - Proponha uma classificação de partida e peça confirmação. Ponto de partida comum (os códigos variam por cliente): 4.9 Pessoal, 4.1 Administrativas, 4.2 Financeiras, 4.8 Veículos. A 4.5 Compra e Serviços fica como "a confirmar". CMV, 4.3 Tributárias s/ venda e 4.4 Despesas com venda são variáveis e ficam fora do fixo. Investimentos (6.x) ficam separados.
3. Puxe os valores:
   - **Despesas por conta**: `consultar_demonstrativo_financeiro` com `agrupar_por=plano_nivel_2` (ou `plano_nivel_4` se precisar de mais detalhe), `metrica=debito`, o período-base e, se houver o ano anterior, `comparar_com=ano_anterior`. Para os 12 meses, use a série mensal (`analise=serie` ou `serie_comparativa`) [VERIFICAR NO MCP: formato da resposta].
   - O DRE (`analise=dre`) pode colocar a mesma conta em mais de um bloco (por exemplo, 4.1 em "Despesas Gerais" e em "Participações"). Some por conta antes de usar.
   - **Folha**: `consultar_folha_mensal` (exige `folha_codigo`) com as métricas `proventos`, `encargos_patronais`, `beneficios_patronais`, `provisao_registrada`. Como obter o `folha_codigo` [VERIFICAR NO MCP]. Se um componente não vier classificado no relatório oficial, diga isso.
   - **Tributos recorrentes**: contas do plano que o usuário indicar (por exemplo 4.7 s/ resultado e taxas fixas). Tributos sobre venda (4.3) são variáveis: mostre-os à parte, não dentro do fixo.
4. **Mostre a fonte de cada número**: ferramenta, parâmetros principais, conta do plano, período e a data da última atualização da base (`atualizacao_fonte`). Se `defasada` for verdadeiro ou houver `avisos_qualidade`, escreva isso junto dos números.

## Passo 2. Perguntar as premissas que não estão no ERP

Pergunte, sem sugerir número:
- **Reajuste salarial**: qual percentual, a partir de qual mês de 2027 (data-base), e quais grupos recebem (folha, encargos, benefícios). Os encargos patronais acompanham a folha? Confirme em vez de supor.
- **Mudança tributária a simular**: quais categorias ou contas, qual variação percentual e a partir de que mês. A reforma mexe sobretudo em tributos sobre consumo (venda e compra), não em folha. Pergunte onde ele quer aplicar e deixe claro se o efeito cai em conta variável (fora do fixo).
- **Crescimento histórico**: usar a variação do ano anterior para o período-base na linha de base de 2027? Se o ano anterior não existir no ERP, diga `[DADO AUSENTE]` e calcule sem crescimento.

Não escreva alíquotas ou cronograma da reforma de memória. A legislação tem transição e muda. Se o usuário pedir o cronograma oficial, busque em fonte oficial (Receita Federal, gov.br) antes de falar, cite a fonte e só use o número depois que ele confirmar.

## Passo 3. Calcular o antes e o depois

1. Monte o JSON de entrada (modelo em `exemplo/entrada_ficticia.json`): despesas em módulo (positivas), 12 meses por categoria, o total do ano anterior quando existir, e o bloco `premissas` com o que o usuário respondeu.
2. Rode `python3 -I scripts/calcular_impacto.py entrada.json`.
3. Apresente a tabela do script com a conta aberta:
   - Linha de base 2027 `[ESTIMATIVA]` = total do período-base `[ERP]` × (1 + crescimento histórico). A sazonalidade vem do formato mensal do período-base.
   - Projetado `[ESTIMATIVA]` = valor de cada mês a partir da vigência × (1 + percentual `[PREMISSA]`).
   - Diferença = projetado menos linha de base, por categoria, por mês e no total.

## Passo 4. Separar dado, premissa e estimativa

Feche o bloco com três listas curtas: o que veio do ERP (com a fonte), o que o usuário informou, o que foi estimado. Liste também o que **não existe no MCP** (por exemplo, alíquotas da reforma, data-base do sindicato, quadro de pessoal previsto). Nunca preencha esses vazios em silêncio.

## Passo 5. Fechar com 3 leituras práticas e o aviso

1. **Maior impacto**: qual categoria mais pesa na diferença e quanto isso é do total.
2. **Mês em que aperta**: o mês de maior gasto projetado e o de maior diferença, com atenção ao 13º e às férias.
3. **O que revisar**: dados ausentes, base defasada, classificação das contas, data-base do reajuste e as premissas mais incertas.

Termine sempre com este aviso: **simulação de planejamento, não é consultoria tributária. Valide com o contador.**

## Se o MCP não estiver disponível

Diga que o Yzidro MCP não está conectado nesta sessão e peça os valores ao usuário (planilha ou digitados), marcando-os como `[INFORMADO PELO USUÁRIO]`, não como `[ERP]`. As premissas e o cálculo seguem iguais.
