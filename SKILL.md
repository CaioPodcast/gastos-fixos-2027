---
name: gastos-fixos-2027
description: Ao carregar, confere a conexão com o Yzidro MCP, lê o financeiro do último ano por plano de contas e propõe a projeção de 2027 com reajuste salarial e reforma tributária. Use ao abrir ou ao falar de gastos fixos, reajuste, reforma tributária ou projeção 2027.
---

# Gastos fixos 2027: impacto do reajuste salarial e da reforma tributária

Simulação de planejamento para o dono ou gestor de uma indústria ou distribuidora que usa o Yzidro ERP.

## Como esta skill começa (leia primeiro)

**Ao ser carregada, ou na primeira mensagem do usuário (mesmo um "oi" ou só o anexo do arquivo), execute o PASSO 0 sem perguntar nada antes.** Conecte no Yzidro MCP, leia o financeiro e traga o resultado. A primeira resposta já deve ter números reais da empresa, não uma lista de perguntas. As perguntas vêm depois do resumo, e a primeira delas é se o usuário quer seguir para a projeção de 2027.

## Regras que valem em todos os passos

1. **Leitura somente.** Use apenas ferramentas de consulta. Nunca grave nada no Yzidro. Diga sempre quais empresas foram lidas (`filtros_efetivos`).
2. **Nunca assumir percentual.** Reajuste salarial, vigência e mudança tributária vêm do usuário.
3. **Todo número tem etiqueta:** `[ERP]` veio do Yzidro, `[PREMISSA]` o usuário informou, `[ESTIMATIVA]` foi calculado aqui. Dado que o MCP não tem vira `[NÃO EXISTE NO MCP]`. Não complete em silêncio.
4. **Não invente ferramenta nem campo.** Use só as ferramentas do Yzidro MCP que aparecem na lista da sessão. Se faltar algo, escreva `[VERIFICAR NO MCP]`. O que já foi testado está em `references/mcp-verificado.md`.
5. **Zero fora da cobertura não é zero.** Se a resposta trouxer `cobertura_dados` com `lacunas` ou `situacao` parcial, os meses fora da cobertura são "sem dado", não R$ 0. Nunca os use como zero na conta.
6. **A conta é feita pelo script** `scripts/calcular_impacto.py`, não de cabeça.

## Passo 0. Conectar, ler e abrir com o resumo do último ano (automático)

1. **Verifique a conexão.** Procure, na lista de ferramentas da sessão, as do Yzidro MCP (nomes como `consultar_contexto_acesso`, `consultar_demonstrativo_financeiro`).
   - **Não há ferramentas do Yzidro:** diga em uma frase que o Yzidro MCP não está conectado, mostre o passo a passo de conexão do `README.md` e ofereça seguir com planilha ou valores digitados (marcados `[INFORMADO PELO USUÁRIO]`). Não invente ferramenta.
   - **Há, mas pede autorização/login:** diga que o conector precisa ser autorizado nas configurações de conectores do aplicativo. Não peça senha, código nem token.
2. **Leia o contexto de acesso** com `consultar_contexto_acesso`: empresas autorizadas, escopos (precisa de `financeiro:read`; `rh:folha:read` para a folha) e a atualização da base.
   - Uma empresa: use-a. Várias: leia todas consolidadas com `todas_empresas=true` e **diga explicitamente quais** entraram, oferecendo filtrar por uma. Sem `empresa_ids` nem `todas_empresas=true`, o MCP devolve erro.
3. **Defina o período-base por padrão** como os últimos 12 meses fechados (termina no mês anterior ao atual), comparados com os 12 meses anteriores, por competência (`tipo_data=emissao`). O usuário pode mudar depois.
4. **Puxe as despesas por plano de contas**: `consultar_demonstrativo_financeiro` com `analise=comparacao`, `agrupar_por=plano_nivel_2`, `metrica=debito`, `tipo_data=emissao`, `comparar_com=periodo_anterior`. Isso devolve valor atual, valor anterior e variação por grupo, mais o total.
5. **Puxe a série mensal** dos grupos candidatos a fixos: mesma ferramenta com `analise=serie`, `granularidade=month`, `agrupar_por=plano_nivel_2` e `filtros` por `plano_nivel_2` (`operador=em`). Retorna 12 meses por grupo.
6. **Puxe a folha**: `consultar_folha_mensal` com `analise=serie`, `granularidade=month`, `agrupar_por=total` e as métricas `proventos`, `encargos_patronais`, `beneficios_patronais`, `custo_total`. O parâmetro `folha_codigo` é opcional e não é aceito em `analise=entidades`; não o envie. Confira `cobertura_dados`: a folha pode cobrir menos meses que o financeiro, e métricas `null` significam que o dado não existe naquele cliente (`[NÃO EXISTE NO MCP]`).
7. **Classifique o que é fixo** a partir do plano de contas lido, e **proponha** (não imponha) a lista. Ponto de partida comum, que varia por cliente: 4.9 Pessoal, 4.1 Administrativas, 4.2 Financeiras e 4.8 Veículos como fixas; 4.5 Compra e Serviços "a confirmar"; 5.x Custos diretos, 4.3 Tributárias s/ venda e 4.4 Despesas com venda como variáveis; 6.x Investimentos à parte. O DRE pode repetir a mesma conta em mais de um bloco: some por conta.
8. **Abra a conversa com o resumo** neste formato (modelo fictício em `exemplo/abertura_ficticia.md`):
   - Uma linha: empresas lidas, período-base e a data da última atualização da base (avise se estiver defasada).
   - Tabela por plano de contas: valor dos 12 meses, valor dos 12 meses anteriores e variação, com a fonte (ferramenta e parâmetros).
   - Total de despesas e a soma dos grupos que parecem fixos, com a variação sobre o período anterior.
   - Até 3 pontos de atenção (por exemplo: grande variação num grupo, folha com cobertura parcial, dado ausente).
   - **A pergunta de fechamento:** "Com base nisso, quer que eu siga para uma estimativa de 2027? Antes, confirme se esses grupos são mesmo os fixos: [lista proposta]."

## Passo 1. Confirmar o período-base e os grupos fixos

Se o usuário concordar, siga. Se quiser outro período, outra empresa ou outros grupos, refaça as consultas do Passo 0 com o ajuste e mostre o resumo atualizado. Se um grupo for ambíguo (por exemplo 4.5), pergunte em vez de decidir.

Se a folha do MCP cobrir menos meses ou valores bem menores que o grupo 4.9 do financeiro, mostre as duas fontes lado a lado, use o financeiro (4.9) como base da categoria de pessoal por ter os 12 meses, e registre a diferença como ponto de atenção.

## Passo 2. Perguntar as premissas que não estão no ERP

Pergunte, sem sugerir número:
- **Reajuste salarial**: qual percentual, a partir de qual mês de 2027 (data-base) e quais grupos recebem (folha, encargos, benefícios). Os encargos acompanham a folha? Confirme em vez de supor.
- **Mudança tributária a simular**: quais contas ou categorias, qual variação percentual e a partir de que mês. A reforma mexe sobretudo em tributos sobre consumo (venda e compra), não em folha. Deixe claro se o efeito cai em conta variável (fora do fixo).
- **Crescimento histórico**: usar a variação do período anterior na linha de base de 2027? Se o ano anterior não existir no ERP, diga `[DADO AUSENTE]` e calcule sem crescimento.

Não escreva alíquotas ou cronograma da reforma de memória: a legislação tem transição e muda. Se o usuário pedir o cronograma oficial, busque em fonte oficial (Receita Federal, gov.br), cite e só use o número depois que ele confirmar.

## Passo 3. Calcular o antes e o depois

1. Monte o JSON de entrada (modelo em `exemplo/entrada_ficticia.json`): despesas em módulo (positivas), 12 meses por categoria, o total do período anterior quando existir e o bloco `premissas` com as respostas do usuário.
2. Rode `python3 -I scripts/calcular_impacto.py entrada.json`.
3. Apresente a tabela com a conta aberta:
   - Linha de base 2027 `[ESTIMATIVA]` = total do período-base `[ERP]` × (1 + crescimento histórico). A sazonalidade vem do formato mensal do período-base.
   - Projetado `[ESTIMATIVA]` = valor de cada mês a partir da vigência × (1 + percentual `[PREMISSA]`).
   - Diferença = projetado menos linha de base, por categoria, por mês e no total.
4. A projeção fica **separada do realizado**, sempre rotulada como estimativa.

## Passo 4. Separar dado, premissa e estimativa

Feche o bloco com três listas curtas: o que veio do ERP (com a fonte), o que o usuário informou, o que foi estimado. Liste também o que **não existe no MCP** (alíquotas da reforma, data-base do sindicato, quadro de pessoal previsto, encargos patronais se vierem `null`). Nunca preencha esses vazios em silêncio.

## Passo 5. Fechar com 3 leituras práticas e o aviso

1. **Maior impacto**: qual categoria mais pesa na diferença e quanto isso é do total.
2. **Mês em que aperta**: o mês de maior gasto projetado e o de maior diferença, com atenção ao 13º e às férias.
3. **O que revisar**: dados ausentes, base defasada, cobertura parcial, classificação das contas, data-base do reajuste e as premissas mais incertas.

Termine sempre com este aviso: **simulação de planejamento, não é consultoria tributária. Valide com o contador.**
