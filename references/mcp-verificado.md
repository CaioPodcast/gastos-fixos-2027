# O que foi verificado no Yzidro MCP

Verificação feita em 15/12/2026, numa sessão do Claude, só com ferramentas de leitura.

## A base testada era de teste? NÃO CONFIRMADO

- As consultas devolveram as empresas "EMPRESA TESTE" (id 1), "Empresa 2" (id 2) e "Empresa 3" (id 3). Os nomes sugerem teste.
- Tentei confirmar pelo próprio MCP e **não há como**: `consultar_contexto_acesso` devolve só empresas, 26 escopos e versões (`tipo_base: "at"`, pacote `961-at.2.0-generico-completo`, semântica `0.6.0`), e `consultar_status_sincronizacao` devolve só a situação da carga (defasada, última carga em 11/12/2026 06:29). Nenhum dos dois traz um indicador de teste ou produção, e o significado de `tipo_base "at"` não está documentado.
- Os volumes (R$ 30,9 mi de despesas em 2025 em 3 empresas) são grandes demais para dizer "é dado de teste" só pelo aspecto.
- **Conclusão: não foi confirmado.** Antes de publicar este repositório, a Domtec precisa confirmar se a base lida era de teste. Nenhum número real da base foi copiado para os exemplos: todos os exemplos usam dados fictícios.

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

Verificação do fluxo 2025 x 2026 (15/12/2026, mesmas empresas):

| Ferramenta | Parâmetros usados | Resultado |
|---|---|---|
| `consultar_demonstrativo_financeiro` | `analise=comparacao`, `agrupar_por=plano_nivel_2`, `metrica=debito`, `tipo_data=emissao`, `periodo=personalizado` 01/01/2026 a 30/11/2026, `comparar_com=ano_anterior`, `limite=30`, `todas_empresas=true` | 2026 (jan a nov) contra o mesmo período de 2025, por grupo, com variação |
| mesma ferramenta | mesmos parâmetros, `periodo=personalizado` 01/01/2025 a 31/12/2025 | Valor do ano 2025 completo na coluna atual; a coluna do ano anterior (2024) vem quase vazia e não serve |
| `consultar_demonstrativo_financeiro` | `analise=dre`, `nivel_dre=2`, `tipo_data=emissao`, 01/01/2026 a 30/11/2026 | Receita bruta, CMV, lucro bruto e resultado; cerca de 74% dos títulos ficaram em `fora_da_dre` |

Descobertas que mudam o uso:
- `comparar_com=nenhum` **é recusado** (erro 400). Só são aceitos `periodo_anterior`, `ano_anterior` e `personalizado`. Para ler um ano completo, use `ano_anterior` e leia só a coluna atual.
- A base testada quase não tem dados de 2024 (R$ 3,6 mi contra R$ 31 mi em 2025), então comparar 2025 com 2024 dá variações absurdas. O fluxo compara 2026 (jan a nov) com o mesmo período de 2025.
- Valores de débito vêm negativos; os scripts recebem a despesa em módulo.
- `folha_codigo` **foi recusado** em `analise=entidades` (erro 400 "argumento não aceito nesta análise"). A `analise=serie` funcionou sem ele, então não é preciso descobrir esse código para a série mensal.
- Os grupos do plano de contas na base de teste incluíam também 4.6 Adiantamentos, 7.1 Circulante e 3.x Receitas (valor 0 em débito); a skill deve listar o que vier e não supor que só existem os grupos 4.x, 5.x e 6.x.
- No `comparacao` o total devolvido soma todos os grupos de débito, inclusive custos diretos (5.1) e investimentos (6.1): o "total de despesas" não é o "total de gastos fixos".

Comportamentos observados:
- Sem `empresa_ids` nem `todas_empresas=true`, a consulta falha pedindo a empresa.
- A resposta traz `filtros_efetivos` (empresas lidas), `atualizacao_fonte` (com `defasada`) e `avisos_qualidade`. Mostre-os ao usuário.
- O DRE pode repetir a mesma conta em mais de um bloco (4.1 e 4.2 apareceram em dois). Some por conta.
- No DRE de teste, R$ 20,2 mi (cerca de 75% da receita) ficaram em `fora_da_dre`: conferir antes de apresentar.

## Só lido na descrição da ferramenta, nunca executado (VERIFICAR NO MCP antes de usar)

| Ferramenta | O que falta confirmar |
|---|---|
| `consultar_folha_mensal` | Se `encargos_patronais`, `beneficios_patronais`, `provisao_registrada`, `um_terco` e `abono` vêm preenchidos em clientes reais (na base testada vieram `null`); o uso de `folha_codigo` em outras análises. Quando vierem `null` (como na base testada), a skill usa o grupo 4.9 do financeiro como base de pessoal e avisa o usuário em linguagem simples |
| `consultar_demonstrativo_financeiro` com `analise=serie_comparativa` | Formato da série comparada com o ano anterior (a `serie` simples foi testada) |
| `consultar_demonstrativo_financeiro` com `analise=projecao_caixa` | Se serve de apoio à projeção (usa títulos já lançados) |
| `consultar_contas_pagar` | Uso para conferir títulos já lançados em 2027 |
| `solicitar_exportacao_analitica` | Exportação em CSV de séries grandes |

## Não encontrado entre as ferramentas listadas

- Alíquotas, cronograma ou regime tributário da reforma tributária (CBS/IBS): **premissa do usuário**.
- Data-base, convenção coletiva ou percentual de reajuste do sindicato: **premissa do usuário**.
- Quadro de pessoal previsto para 2027 (contratações e desligamentos).
- Rótulo de "gasto fixo" no plano de contas: o ERP não marca; a classificação é feita com o usuário.
