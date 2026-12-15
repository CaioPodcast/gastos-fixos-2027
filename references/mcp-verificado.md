# O que foi verificado no Yzidro MCP

Verificação feita em 15/12/2026, numa sessão do Claude. As consultas devolveram as empresas "EMPRESA TESTE", "Empresa 2" e "Empresa 3" (nomes e dados que parecem de teste, mas **não foi certificado** que é uma base de teste: confirmar com a Domtec).

## Executado e funcionou

| Ferramenta | Parâmetros usados | Resultado |
|---|---|---|
| `consultar_demonstrativo_financeiro` | `analise=comparacao`, `agrupar_por=plano_nivel_2`, `metrica=debito`, `tipo_data=vencimento`, `comparar_com=ano_anterior`, período 2026, `todas_empresas=true` | Despesas por grupo do plano, 2026 contra 2025, com total e variação |
| `consultar_demonstrativo_financeiro` | `analise=dre`, `nivel_dre=2`, `tipo_data=emissao`, período 01/01 a 15/12/2026, `todas_empresas=true` | DRE por competência com linhas `parte`, `conta`, `subtotal` e `fora_da_dre` |
| `consultar_plano_contas` | `analise=arvore_atual`, `todas_empresas=true`, `limite=100` | 628 contas, paginadas por `proximo_cursor`; campos `estrutura_atual`, `descricao_atual`, `inativa`, `parte_visao_dre` |

Verificação da abertura automática (15/12/2026, mesmas empresas):

| Ferramenta | Parâmetros usados | Resultado |
|---|---|---|
| `consultar_contexto_acesso` | nenhum | Empresas autorizadas (3), 26 escopos, versão da base e `atualizacao_fonte` (estava `defasado`, última carga em 11/12/2026) |
| `consultar_demonstrativo_financeiro` | `analise=comparacao`, `agrupar_por=plano_nivel_2`, `metrica=debito`, `tipo_data=emissao`, `periodo=personalizado` 01/12/2025 a 30/11/2026, `comparar_com=periodo_anterior`, `limite=20`, `todas_empresas=true` | 15 grupos com valor atual, anterior e variação; o período comparado foi calculado pelo servidor (01/12/2024 a 30/11/2025) |
| `consultar_demonstrativo_financeiro` | `analise=serie`, `granularidade=month`, `agrupar_por=plano_nivel_2`, `filtros=[{campo: plano_nivel_2, operador: em, valor: [4.9, 4.1]}]`, mesmo período | 24 linhas (12 meses por grupo), com `cobertura_dados` sem lacunas |
| `consultar_folha_mensal` | `analise=serie`, `granularidade=month`, `agrupar_por=total`, `metricas=[proventos, encargos_patronais, beneficios_patronais, custo_total]`, mesmo período, `todas_empresas=true` | Funcionou, mas com `cobertura_parcial`: a folha só tem dados até 31/08/2026; `encargos_patronais`, `beneficios_patronais` e `custo_total` vieram `null` nessa base; de set a nov/2026 o valor veio 0 por falta de cobertura, não por ausência de folha |

Descobertas que mudam o uso:
- `folha_codigo` **foi recusado** em `analise=entidades` (erro 400 "argumento não aceito nesta análise"). A `analise=serie` funcionou sem ele, então não é preciso descobrir esse código para a série mensal.
- Os grupos do plano de contas na base de teste incluíam também 4.6 Adiantamentos, 7.1 Circulante e 3.x Receitas (valor 0 em débito); a skill deve listar o que vier e não supor que só existem os grupos 4.x, 5.x e 6.x.
- No `comparacao` o total devolvido soma todos os grupos de débito, inclusive custos diretos (5.1) e investimentos (6.1): o "total de despesas" não é o "total de gastos fixos".

Comportamentos observados:
- Sem `empresa_ids` nem `todas_empresas=true`, a consulta falha pedindo a empresa.
- A resposta traz `filtros_efetivos` (empresas lidas), `atualizacao_fonte` (com `defasada`) e `avisos_qualidade`. Mostre-os ao usuário.
- O DRE pode repetir a mesma conta em mais de um bloco (4.1 e 4.2 apareceram em dois). Some por conta.
- No DRE de teste, R$ 20,2 mi (cerca de 75% da receita) ficaram em `fora_da_dre`: conferir antes de apresentar.

## Só lido na descrição da ferramenta, nunca executado [VERIFICAR NO MCP]

| Ferramenta | O que falta confirmar |
|---|---|
| `consultar_folha_mensal` | Se `encargos_patronais`, `beneficios_patronais`, `provisao_registrada`, `um_terco` e `abono` vêm preenchidos em clientes reais (na base testada vieram `null`); o uso de `folha_codigo` em outras análises |
| `consultar_demonstrativo_financeiro` com `analise=serie_comparativa` | Formato da série comparada com o ano anterior (a `serie` simples foi testada) |
| `consultar_demonstrativo_financeiro` com `analise=projecao_caixa` | Se serve de apoio à projeção (usa títulos já lançados) |
| `consultar_contas_pagar` | Uso para conferir títulos já lançados em 2027 |
| `solicitar_exportacao_analitica` | Exportação em CSV de séries grandes |

## Não encontrado entre as ferramentas listadas

- Alíquotas, cronograma ou regime tributário da reforma tributária (CBS/IBS): **premissa do usuário**.
- Data-base, convenção coletiva ou percentual de reajuste do sindicato: **premissa do usuário**.
- Quadro de pessoal previsto para 2027 (contratações e desligamentos).
- Rótulo de "gasto fixo" no plano de contas: o ERP não marca; a classificação é feita com o usuário.
