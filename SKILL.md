---
name: gastos-fixos-2027
description: Ao carregar, confere o Yzidro MCP, lê o financeiro e mostra despesas do ano anterior x ano atual por plano de contas; se o usuário aceitar, projeta 2027 com reajuste salarial e CBS/IBS oficiais e estima a pressão sobre o preço.
---

# Gastos fixos 2027: relatório, projeção e pressão sobre o preço

Simulação de planejamento para o dono ou gestor de uma indústria ou distribuidora que usa o Yzidro ERP.

## Como esta skill começa (leia primeiro)

**Assim que for carregada, ou na primeira mensagem do usuário (mesmo um "oi" ou só o arquivo anexado), execute o Passo 0 sem esperar pedido e sem perguntar nada antes.** A primeira resposta já traz números reais do Yzidro. As perguntas só vêm depois do relatório, e a primeira é: "Quer que eu faça a projeção para 2027?"

## Regras que valem em todos os passos

1. **Leitura somente.** Use só ferramentas de consulta do Yzidro. Nunca grave nada. Diga sempre quais empresas foram lidas (`filtros_efetivos`) e a data de atualização da base (`atualizacao_fonte`).
2. **Sem ERP, sem número.** Se o Yzidro MCP não estiver conectado, pare no Passo 0 e mostre a conexão. Não invente valor, não peça para o usuário digitar valores no lugar do ERP.
3. **Nunca assumir percentual.** Reajuste, vigência, carga atual de PIS/Cofins, percentual de compras com crédito e qualquer variação de custo vêm do usuário.
4. **Alíquota da reforma só de fonte oficial.** Nunca escreva alíquota de memória. Busque em fonte oficial (Receita Federal, Ministério da Fazenda, Senado, Planalto, Câmara; todos em gov.br ou leg.br) e cite a norma, o ano e o link de cada alíquota.
5. **Etiquetas em todo número:** `[ERP]` veio do Yzidro, `[PREMISSA]` o usuário informou, `[ESTIMATIVA]` calculado aqui, `[OFICIAL]` alíquota de fonte oficial citada, `[NÃO EXISTE NO MCP]` o Yzidro não tem esse dado.
6. **Não invente ferramenta nem campo.** Use só ferramentas que aparecem na lista da sessão. O que já foi testado está em `references/mcp-verificado.md`.
7. **Dado ausente nunca vira zero.** Se `cobertura_dados` mostrar meses fora da fonte ou uma métrica vier `null`, diga em linguagem simples, use a alternativa descrita abaixo e siga. Não estime em silêncio e não trave.
8. **A conta é feita pelos scripts** da pasta `scripts/`, nunca de cabeça. Valores do Yzidro vêm negativos (débito): passe ao script em módulo.

## Passo 0. Conectar, ler e entregar o relatório (automático)

1. **Verifique a conexão.** Procure na lista de ferramentas da sessão as do Yzidro MCP (nomes como `consultar_contexto_acesso` e `consultar_demonstrativo_financeiro`).
   - **Não há ferramentas do Yzidro:** diga em duas frases que o Yzidro MCP não está conectado nesta IA, mostre o passo a passo de conexão do `README.md` e **pare aí**. Se pedir autorização, diga que o conector precisa ser autorizado nas configurações; nunca peça senha, código ou token.
2. **Leia o contexto de acesso** (`consultar_contexto_acesso`): empresas autorizadas e escopos (precisa de `financeiro:read`). Uma empresa: use-a. Várias: leia todas consolidadas com `todas_empresas=true` e diga quais entraram, oferecendo filtrar por uma depois. Sem `empresa_ids` nem `todas_empresas=true` o MCP devolve erro.
3. **Defina os anos.** Ano B = ano corrente, de janeiro até o último mês fechado. Ano A = ano anterior. (Em 15/12/2026: A = 2025, B = 2026 de janeiro a novembro.) Se ainda não houver mês fechado no ano corrente, use A = dois anos atrás e B = ano anterior inteiro.
4. **Puxe as despesas por plano de contas** com `consultar_demonstrativo_financeiro`, `analise=comparacao`, `agrupar_por=plano_nivel_2`, `metrica=debito`, `tipo_data=emissao`, `periodo=personalizado`, `limite=30` (o MCP não aceita `comparar_com=nenhum`):
   - **Chamada 1**, ano B até o último mês fechado, `comparar_com=ano_anterior`: devolve o ano B e o mesmo período do ano A, com variação.
   - **Chamada 2**, ano A completo, `comparar_com=ano_anterior`: use só a coluna do ano A completo. A coluna do ano anterior a ele pode ser incompleta (a base pode começar no meio do ano); ignore-a.
   - Descarte grupos com valor zero nos dois anos (por exemplo os 3.x de receita, que não têm débito).
5. **Classifique** e proponha (não imponha) o que é fixo. Ponto de partida comum, que varia por cliente: fixo 4.9 Pessoal, 4.1 Administrativas, 4.2 Financeiras, 4.8 Veículos; a confirmar 4.5 Compra e Serviços (e 4.6 Adiantamentos, se existir); variável 5.x Custos diretos, 4.3 Tributárias s/ venda, 4.4 Despesas com venda; investimento 6.x; 4.7 e 7.x conforme o cliente.
6. **Monte o relatório com o script.** Preencha um JSON no formato de `exemplo/entrada_relatorio_ficticia.json` e rode `python3 -I scripts/relatorio_comparativo.py entrada.json`. Entregue a tabela: cada plano de contas com ano A completo, ano A no mesmo período, ano B e a **variação percentual de cada grupo** (ano B contra o mesmo período do ano A), subtotais por tipo e total, tudo `[ERP]`, com a fonte (ferramenta e parâmetros).
7. **Escreva o fecho:** uma linha com empresas lidas e data da base (avise se estiver defasada), até 3 pontos de atenção (maior variação, grupos ambíguos, base defasada) e, por último, exatamente a pergunta: **"Quer que eu faça a projeção para 2027?"** Modelo completo em `exemplo/abertura_ficticia.md`.

## Passo 1. Se o usuário aceitar: perguntar de uma vez só

Em uma única mensagem, sem sugerir número:
- **Reajuste salarial:** percentual, mês de vigência em 2027 e quais grupos recebem.
- **Grupos fixos:** confirme a lista proposta no Passo 0 (e a 4.5, se ficou "a confirmar").
- **Crescimento histórico:** usar a variação medida no relatório na linha de base de 2027? (sim ou não)
- **Tributos:** carga líquida efetiva de PIS/Cofins hoje (% da receita) e que parte das compras gera crédito (% do CMV). Pergunte também se a empresa está no regime regular ou no Simples Nacional; a conta de preço vale para o regime regular.
- **Custo variável (opcional):** quer simular uma variação do CMV? Sem resposta, não se estima.

## Passo 2. Alíquotas oficiais da reforma (CBS e IBS)

Busque agora, em fonte oficial, a alíquota de cada tributo para o ano projetado e cite norma, ano e link. Se a sessão não tiver busca na web, use `references/aliquotas-oficiais.md` informando a data em que foi conferido, avise que pode ter mudado e peça ao usuário para confirmar. Sem nenhuma das duas fontes, diga que não há alíquota oficial disponível e **não** calcule a parte tributária. Pontos de atenção:
- A alíquota de referência da CBS é fixada por Resolução do Senado a cada ano, e em 2027 e 2028 a CBS cobrada fica 0,1 ponto abaixo da referência, porque esse 0,1 vai para o IBS de teste. Use a alíquota padrão cobrada (referência menos 0,1) e o IBS separado, e diga isso.
- ICMS e ISS continuam em vigor em 2027; o IBS só avança de 2029 em diante.

## Passo 3. Projeção de 2027 dos gastos fixos

1. Puxe a **série mensal** dos grupos fixos (`analise=serie`, `granularidade=month`, `agrupar_por=plano_nivel_2`, `filtros` por `plano_nivel_2` com `operador=em`) para os 12 meses fechados mais recentes. Arrume `mensal_base` no calendário: jan a nov do ano B e dez do ano A.
2. **Pessoal:** consulte a folha (`consultar_folha_mensal`, `analise=serie`, `agrupar_por=total`, métricas `proventos`, `encargos_patronais`, `beneficios_patronais`, `custo_total`; não envie `folha_codigo`) e monte um JSON no formato de `exemplo/entrada_pessoal_preenchido_ficticia.json` com os 12 meses da folha e os 12 meses do grupo 4.9. Rode `python3 -I scripts/base_pessoal.py pessoal.json --json`. O script escolhe uma fonte só para o ano inteiro:
   - **Folha completa nos 12 meses** (encargos e benefícios preenchidos, custo total batendo com a soma): usa proventos, encargos e benefícios separados e **tira o grupo 4.9 da lista de fixos**, para não contar pessoal duas vezes. O reajuste vale para proventos e encargos; benefícios só entram se o usuário disser. Se o custo total da folha divergir mais de 15% do 4.9, diga isso ao usuário antes de apresentar.
   - **Qualquer outro caso** (campo `null`, mês sem cobertura, soma que não bate): usa o grupo 4.9 do financeiro, que tem os 12 meses, sem misturar fontes. Repita ao usuário o `aviso` que o script devolve, que já está em linguagem simples. Não estime nada em silêncio.
   Use as `categorias` e os `grupos_reajuste` devolvidos no lugar da categoria de pessoal do JSON da projeção.
3. Preencha `exemplo/entrada_ficticia.json` com os dados reais, o `crescimento_percentual` de cada grupo vindo do relatório (ou `null` se o usuário recusou o crescimento) e as premissas do usuário. Rode `python3 -I scripts/calcular_impacto.py entrada.json` e, para o passo seguinte, também com `--json`.
4. Apresente a conta aberta: linha de base 2027 `[ESTIMATIVA]` = período-base `[ERP]` × (1 + crescimento), depois o reajuste `[PREMISSA]` a partir do mês de vigência. A projeção fica **separada do realizado**.

## Passo 4. Pressão sobre o preço

1. Puxe do DRE (`analise=dre`, `nivel_dre=2`, `tipo_data=emissao`, os mesmos 12 meses) a **receita bruta** e o **CMV**. Avise se uma grande parte dos títulos estiver em `fora_da_dre`.
2. Monte o JSON de `exemplo/entrada_preco_ficticia.json` com esses valores `[ERP]`, as alíquotas `[OFICIAL]` do Passo 2 (com a fonte) e as premissas do Passo 1.
3. Rode `python3 -I scripts/impacto_preco.py preco.json --projecao saida_projecao.json`.
4. Entregue o impacto percentual estimado sobre o custo e sobre o preço, separado em dado do ERP, premissa do usuário e estimativa. Deixe claro que é **estimativa de planejamento, não precificação fechada**.

## Passo 5. Fechar

Três listas curtas: o que veio do ERP (com a fonte), o que o usuário informou, o que foi estimado. Liste também o que **não existe no MCP** (alíquotas por produto, data-base do sindicato, quadro de pessoal previsto, encargos quando vierem vazios). Depois, 3 leituras práticas:
1. **Maior impacto:** qual categoria ou tributo mais pesa e quanto.
2. **Mês em que aperta:** mês de maior gasto projetado e de maior diferença (atenção ao 13º e às férias).
3. **O que revisar:** dados ausentes, base defasada, classificação das contas, premissas mais incertas.

Termine sempre com: **simulação de planejamento, não é consultoria tributária. Valide com o contador.**
