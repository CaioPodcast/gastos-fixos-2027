# gastos-fixos-2027

Skill que **começa sozinha**. Ao ser carregada no Claude (ou no ChatGPT), ela confere se o Yzidro MCP está conectado, lê o financeiro da empresa e abre a conversa com o resumo do último ano por plano de contas. Só depois pergunta se você quer seguir para a estimativa de 2027 com o reajuste salarial e a reforma tributária.

> Simulação de planejamento, não é consultoria tributária. Valide com o contador.

**Pergunta-exemplo:** "Quanto meus gastos fixos sobem com o reajuste e a reforma tributária?"

## O que acontece quando você carrega a skill

1. Ela procura as ferramentas do Yzidro MCP na sessão. Se não achar, diz isso e mostra como conectar.
2. Lê as empresas autorizadas e o financeiro dos últimos 12 meses fechados, comparado com os 12 anteriores, só em modo leitura.
3. Mostra o resultado: "no último ano você teve tantas despesas, tanto em tal plano de contas, tanto em outro".
4. Pergunta: "com base nisso, quer que eu siga para uma estimativa de 2027?"
5. Se sim, pergunta o percentual do reajuste, a vigência e a mudança tributária (nunca assume número), calcula com a conta aberta e fecha com 3 leituras práticas.

Veja o formato em `exemplo/abertura_ficticia.md` (dados fictícios rotulados).

## O que tem na pasta

| Arquivo | Para quê |
|---|---|
| `SKILL.md` | As instruções que o Claude segue (Passo 0 automático e mais 5 passos) |
| `scripts/calcular_impacto.py` | Faz as contas; recusa premissa sem percentual |
| `references/mcp-verificado.md` | O que foi testado no Yzidro MCP e o que ainda está `[VERIFICAR NO MCP]` |
| `exemplo/abertura_ficticia.md` | Como é a primeira resposta da skill (fictício) |
| `exemplo/entrada_ficticia.json` e `exemplo/saida_ficticia.md` | Exemplo de cálculo com **dados fictícios rotulados** |

## Instalação no Claude

1. **Conectar o Yzidro MCP primeiro.** Nas configurações do Claude, na parte de conectores, adicione o servidor MCP do Yzidro e autorize o acesso quando pedir. [CONFERIR TELA: nome e posição do menu] [VERIFICAR NO MCP: endereço do servidor e forma de autenticação; peça à Domtec]. A skill só lê dados.
2. **Instalar a skill.**
   - No app do Claude (web ou desktop): compacte a pasta `gastos-fixos-2027` em um `.zip` (ou use o `.skill`) e envie na área de Skills das configurações. [CONFERIR TELA: nome e posição do menu]. Se a opção não aparecer, a sua organização pode ter bloqueado o envio de skills.
   - No Claude Code: copie a pasta para `~/.claude/skills/gastos-fixos-2027/`.
3. **Usar.** Abra uma conversa nova e escreva qualquer coisa, por exemplo "oi" ou a pergunta-exemplo. A skill já responde com os números do seu Yzidro.

## Instalação no ChatGPT

Não tenho certeza de que o ChatGPT instala skills nesse formato, então o caminho abaixo precisa ser conferido na sua conta.

1. **Instruções.** Crie um GPT personalizado ou um Projeto e cole o conteúdo de `SKILL.md` (sem o bloco do topo entre `---`) nas instruções. [CONFERIR TELA: onde fica o campo de instruções no seu plano].
2. **Prompt de partida.** Para ele começar sozinho, cole também isto no fim das instruções:

   > Em toda primeira mensagem, mesmo que seja só "oi", execute o Passo 0 sem perguntar nada antes: confira se o Yzidro MCP está conectado, leia o financeiro (somente leitura) e responda com o resumo do último ano por plano de contas. Depois pergunte se devo seguir para a estimativa de 2027.

3. **Script.** Envie `scripts/calcular_impacto.py` como arquivo de conhecimento e deixe a execução de código ligada, para ele rodar o cálculo. [CONFERIR TELA].
4. **Yzidro MCP.** O ChatGPT só conecta servidores MCP em alguns planos e modos. Veja em Configurações, na parte de conectores ou aplicativos, se há a opção de adicionar um servidor próprio. [CONFERIR TELA: disponibilidade e nome do menu]. Se não houver, o Passo 0 avisa e a skill segue com valores digitados ou em planilha, marcados como "informado pelo usuário" em vez de "ERP".

## Testar o cálculo sem o Yzidro

```bash
python3 scripts/calcular_impacto.py exemplo/entrada_ficticia.json
```

A saída deve ser igual a `exemplo/saida_ficticia.md`. Os percentuais do exemplo (reajuste de 5% a partir de maio, variação tributária de 3%) são **fictícios** e só mostram a conta.

## Segurança e boas práticas

- A leitura automática é **somente consulta**. A skill não grava nada no Yzidro e nunca pede senha, código ou token.
- Ela sempre diz quais empresas foram lidas. Com várias empresas, mostra o consolidado e oferece filtrar por uma.
- Confira a data da última atualização da base que o MCP devolve: se estiver defasada, os números do mês corrente não são finais.
- Meses sem cobertura na fonte (por exemplo, folha de RH que termina antes do financeiro) aparecem como "sem dado", nunca como zero.
