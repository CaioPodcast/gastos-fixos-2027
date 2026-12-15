# gastos-fixos-2027

Skill que, ligada ao Yzidro MCP, mostra quanto os gastos fixos de uma indústria ou distribuidora sobem em 2027 com o reajuste salarial e a reforma tributária. Ela puxa os valores reais do ERP, pergunta as premissas que o ERP não tem, calcula com a conta aberta e fecha com 3 leituras práticas.

> Simulação de planejamento, não é consultoria tributária. Valide com o contador.

**Pergunta-exemplo:** "Quanto meus gastos fixos sobem com o reajuste e a reforma tributária?"

## O que tem na pasta

| Arquivo | Para quê |
|---|---|
| `SKILL.md` | As instruções que o Claude segue (5 passos, na ordem) |
| `scripts/calcular_impacto.py` | Faz as contas; recusa premissa sem percentual |
| `references/mcp-verificado.md` | O que foi testado no Yzidro MCP e o que ainda está `[VERIFICAR NO MCP]` |
| `exemplo/entrada_ficticia.json` e `exemplo/saida_ficticia.md` | Exemplo com **dados fictícios rotulados** |

## Instalação no Claude

1. **Instalar a skill.**
   - No app do Claude (web ou desktop): compacte a pasta `gastos-fixos-2027` em um `.zip` (ou use o `.skill` entregue) e envie em Configurações, na área de Skills. [CONFERIR TELA: nome e posição exatos do menu]. Se a opção não aparecer, a sua organização pode ter bloqueado o envio de skills.
   - No Claude Code: copie a pasta para `~/.claude/skills/gastos-fixos-2027/`.
2. **Conectar o Yzidro MCP.** Nas configurações do Claude, na parte de conectores, adicione um conector personalizado com o endereço do servidor MCP do Yzidro e faça o login quando pedir. [CONFERIR TELA: nome do menu] [VERIFICAR NO MCP: endereço do servidor e forma de autenticação; peça à Domtec]. Faça isso primeiro em uma base de teste.
3. **Usar.** Abra uma conversa nova e pergunte: "Quanto meus gastos fixos sobem com o reajuste e a reforma tributária?". O Claude vai confirmar o período e as empresas, depois perguntar o percentual de reajuste, a vigência e a mudança tributária que você quer simular.

## Instalação no ChatGPT

Não tenho certeza de que o ChatGPT instala skills nesse formato, então o caminho abaixo é o que costuma funcionar e precisa ser conferido na sua conta.

1. **Instruções.** Crie um GPT personalizado ou um Projeto e cole o conteúdo de `SKILL.md` (sem o bloco do topo entre `---`) nas instruções. [CONFERIR TELA: onde fica o campo de instruções no seu plano].
2. **Script.** Envie `scripts/calcular_impacto.py` como arquivo de conhecimento e deixe a execução de código ligada, para ele poder rodar o cálculo. [CONFERIR TELA].
3. **Yzidro MCP.** O ChatGPT só conecta servidores MCP em alguns planos e modos. Veja em Configurações, na parte de conectores ou aplicativos, se há a opção de adicionar um servidor próprio. [CONFERIR TELA: disponibilidade e nome do menu]. Se não houver, a skill funciona com os valores digitados ou em planilha, marcados como "informado pelo usuário" em vez de "ERP".

## Testar sem o Yzidro

```bash
python3 scripts/calcular_impacto.py exemplo/entrada_ficticia.json
```

A saída deve ser igual a `exemplo/saida_ficticia.md`. Os percentuais do exemplo (reajuste de 5% a partir de maio, variação tributária de 3%) são **fictícios** e só mostram a conta.

## Segurança e boas práticas

- Rode primeiro em base de teste. A skill pede confirmação antes de ler a base de produção.
- A skill só lê dados (consultas). Ela não grava nada no Yzidro.
- Confira a data da última atualização da base que o MCP devolve: se estiver defasada, os números do mês corrente não são finais.
