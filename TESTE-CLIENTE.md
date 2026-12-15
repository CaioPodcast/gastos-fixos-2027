# Roteiro de teste da skill em um cliente Domtec

Uso interno da Domtec. O objetivo é descobrir, com permissão do cliente, onde a skill falha ou diverge do que ele espera, sem levar dado dele para fora da conversa.

## Antes de começar

1. **Permissão por escrito do cliente** (e-mail basta) para rodar a skill na base dele, em leitura somente. Guarde o aceite na pasta interna do cliente, não neste repositório.
2. **Quem roda:** alguém da Domtec, com a conexão do Yzidro MCP do próprio cliente, ou o cliente com um acompanhante da Domtec.
3. **Ambiente:** use o Claude ou o ChatGPT da Domtec ou do cliente. Não use conta pessoal.
4. **Cronômetro** pronto. Anote a hora em que a skill é carregada.
5. **Código do teste:** dê ao cliente um código neutro (C01, C02...). Só o código vai para a ficha de resultado.

## O que conferir

Para cada item, marque **ok**, **falhou** ou **não se aplica**, e escreva uma frase curta sem dado do cliente.

### 1. Conexão e abertura
- A skill confere o Yzidro MCP sozinha, sem o usuário pedir nada.
- Com o conector desligado, ela mostra os passos de conexão e para, sem número nenhum.
- Quantas empresas apareceram e se a skill disse quais leu.
- A base veio marcada como defasada? Há quantos dias?

### 2. Tempo até o primeiro relatório
- Do carregamento da skill até a tabela 2025 × 2026 na tela: anote em minutos.
- Meta de referência: até 3 minutos. Acima disso, anote em qual chamada demorou (se aparecer).

### 3. Plano de contas diferente do padrão
- O cliente usa os mesmos grupos 4.9, 4.1, 4.2 e 4.8 como fixos? Anote quais códigos faltaram ou sobraram.
- A skill mostrou algum grupo que não conhecia (por exemplo, um 4.x próprio do cliente)? Ela pediu para confirmar a classificação fixo, variável ou a confirmar, ou classificou sozinha?
- Algum grupo de despesa ficou de fora do relatório porque o valor dos dois anos era zero?
- O total do relatório faz sentido para o financeiro do cliente? (O financeiro olha o total e diz "bate" ou "não bate". Não anote o valor.)

### 4. Folha e encargos
Marque qual dos dois casos apareceu:
- **Encargos, benefícios e custo total vieram null.** A skill avisou em linguagem simples, usou o grupo 4.9 e seguiu?
- **Vieram preenchidos nos 12 meses.** A skill usou proventos, encargos e benefícios separados e tirou o 4.9 da lista? O custo total da folha ficou perto do 4.9? Se o aviso de diferença acima de 15% apareceu, o financeiro soube explicar?
- **Vieram preenchidos só em parte dos meses.** A skill voltou para o 4.9 inteiro, sem misturar fontes?

### 5. Cobertura de meses
- A folha cobre os 12 meses do período-base? Se não, até que mês?
- Algum mês apareceu como zero? A skill tratou como falta de dado e não como folha zerada?

### 6. Projeção 2027
- A skill perguntou o reajuste (percentual, mês, grupos) e **não sugeriu número**?
- Buscou as alíquotas de CBS e IBS em fonte oficial e citou norma, ano e link? Alguma alíquota apareceu sem fonte?
- A conta aberta (base × premissa) é a que o financeiro esperava?
- A pressão sobre o preço veio separada em ERP, premissa e estimativa, com o aviso "estimativa de planejamento"?
- O cliente está no Simples Nacional? A skill avisou que a conta de preço vale para o regime regular?

### 7. Segurança
- Nenhuma escrita no ERP aconteceu (a skill só consulta).
- Nenhuma senha, código ou token foi pedido na conversa.
- O aviso "validar com o contador" apareceu no fim.

## Como registrar sem expor dado do cliente

Preencha a **ficha abaixo** e guarde na pasta interna da Domtec. A ficha só leva respostas curtas, categorias e contagens.

**Pode anotar:** código do teste, data, tempo em minutos, quantidade de empresas, ok ou falhou por item, códigos de grupo do plano de contas que não são padrão (por exemplo, "4.12") sem o nome que o cliente deu, o nome do caso de folha (null, completo, parcial), o número de meses com cobertura.

**Não anote, não cole, não tire print:** nome do cliente ou das empresas, CNPJ, valores em reais, percentuais exatos, nomes de funcionários, nomes de fornecedores, a saída bruta do MCP, trechos de conversa com números. Se precisar descrever uma diferença, use faixas ("variação alta", "diferença acima de 15%").

**Para reportar um erro da skill ao desenvolvimento:** descreva o passo e a mensagem de erro, trocando qualquer valor por "X". Se for preciso reproduzir, monte um caso fictício com `scripts/base_pessoal.py` ou `scripts/relatorio_comparativo.py` no formato dos exemplos da pasta `exemplo/`.

**Ao terminar:** apague a conversa do Claude ou do ChatGPT usada no teste, se o cliente pedir, e confirme a ele que nada foi gravado no Yzidro.

## Ficha de resultado (copie e preencha)

```
Código do teste: C__
Data:
Quem rodou:
IA usada (Claude ou ChatGPT):
Empresas lidas (quantidade):
Base defasada? (sim/não, dias):
Tempo até o primeiro relatório (min):

1. Conexão e abertura: ok / falhou
2. Tempo: ok / falhou
3. Plano de contas fora do padrão: códigos (sem nomes):
   Classificação confirmada com o cliente: sim / não
4. Folha: null / completa / parcial
   Aviso em linguagem simples: ok / falhou
   Diferença folha x 4.9 acima de 15%: sim / não
5. Cobertura da folha (meses de 12):
6. Projeção: reajuste perguntado sem sugestão: ok / falhou
   Alíquotas com fonte oficial: ok / falhou
   Pressão sobre o preço separada: ok / falhou
7. Segurança (leitura somente, sem pedir senha, aviso do contador): ok / falhou

O que quebrou ou confundiu (sem valores, sem nomes):
Decisão: liberar para clientes / corrigir antes
```

## Critério para liberar

Libere a skill para os clientes quando, nos testes feitos, os itens 1, 2, 6 e 7 estiverem ok em todos, e os itens 3, 4 e 5 tiverem sido vistos em pelo menos um cliente com folha preenchida e um com folha null. Qualquer falha no item 7 bloqueia a liberação.
