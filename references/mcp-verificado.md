# O que foi verificado no Yzidro MCP

Verificação feita em 15/12/2026, numa sessão do Claude. As consultas devolveram as empresas "EMPRESA TESTE", "Empresa 2" e "Empresa 3" (nomes e dados que parecem de teste, mas **não foi certificado** que é uma base de teste: confirmar com a Domtec).

## Executado e funcionou

| Ferramenta | Parâmetros usados | Resultado |
|---|---|---|
| `consultar_demonstrativo_financeiro` | `analise=comparacao`, `agrupar_por=plano_nivel_2`, `metrica=debito`, `tipo_data=vencimento`, `comparar_com=ano_anterior`, período 2026, `todas_empresas=true` | Despesas por grupo do plano, 2026 contra 2025, com total e variação |
| `consultar_demonstrativo_financeiro` | `analise=dre`, `nivel_dre=2`, `tipo_data=emissao`, período 01/01 a 15/12/2026, `todas_empresas=true` | DRE por competência com linhas `parte`, `conta`, `subtotal` e `fora_da_dre` |
| `consultar_plano_contas` | `analise=arvore_atual`, `todas_empresas=true`, `limite=100` | 628 contas, paginadas por `proximo_cursor`; campos `estrutura_atual`, `descricao_atual`, `inativa`, `parte_visao_dre` |

Comportamentos observados:
- Sem `empresa_ids` nem `todas_empresas=true`, a consulta falha pedindo a empresa.
- A resposta traz `filtros_efetivos` (empresas lidas), `atualizacao_fonte` (com `defasada`) e `avisos_qualidade`. Mostre-os ao usuário.
- O DRE pode repetir a mesma conta em mais de um bloco (4.1 e 4.2 apareceram em dois). Some por conta.
- No DRE de teste, R$ 20,2 mi (cerca de 75% da receita) ficaram em `fora_da_dre`: conferir antes de apresentar.

## Só lido na descrição da ferramenta, nunca executado [VERIFICAR NO MCP]

| Ferramenta | O que falta confirmar |
|---|---|
| `consultar_folha_mensal` | Exige `folha_codigo`; como descobrir esse código; se `encargos_patronais`, `beneficios_patronais`, `provisao_registrada`, `um_terco` e `abono` vêm preenchidos no cliente |
| `consultar_demonstrativo_financeiro` com `analise=serie` / `serie_comparativa` | Formato da série mensal e cobertura de meses |
| `consultar_demonstrativo_financeiro` com `analise=projecao_caixa` | Se serve de apoio à projeção (usa títulos já lançados) |
| `consultar_contas_pagar` | Uso para conferir títulos já lançados em 2027 |
| `solicitar_exportacao_analitica` | Exportação em CSV de séries grandes |

## Não encontrado entre as ferramentas listadas

- Alíquotas, cronograma ou regime tributário da reforma tributária (CBS/IBS): **premissa do usuário**.
- Data-base, convenção coletiva ou percentual de reajuste do sindicato: **premissa do usuário**.
- Quadro de pessoal previsto para 2027 (contratações e desligamentos).
- Rótulo de "gasto fixo" no plano de contas: o ERP não marca; a classificação é feita com o usuário.
