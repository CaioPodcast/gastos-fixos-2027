# gastos-fixos-2027

<p align="center">
  <img src="demo/demo.gif" alt="Demonstração em 28 segundos, com dados fictícios: a skill carrega, valida o Yzidro MCP, mostra o relatório 2025 x 2026 e pergunta se deve projetar 2027" width="760">
</p>

<p align="center"><em>Demonstração com dados fictícios (selo amarelo em todos os quadros). Nenhum número é do Yzidro ou de algum cliente.</em></p>

Skill para Claude e ChatGPT. Ela lê o financeiro do seu Yzidro ERP, mostra quanto você gastou por plano de contas em 2025 e em 2026, e, se você quiser, projeta 2027 com o reajuste salarial que você informar e o efeito da reforma tributária (CBS e IBS), estimando também quanto isso pressiona o preço dos seus produtos.

Ela só lê dados. Não grava nada no seu ERP.

## O que acontece quando você carrega a skill

1. A IA confere se o Yzidro MCP está conectado. Se não estiver, ela mostra os passos de conexão (os mesmos deste arquivo) e para. Sem ERP, ela não inventa número.
2. Estando conectado, ela já responde, sem você pedir nada, com o relatório de despesas por plano de contas: 2025, 2026 e a variação percentual de cada grupo, com as empresas lidas e a data de atualização da base.
3. O relatório termina com a pergunta: "Quer que eu faça a projeção para 2027?"
4. Se você aceitar, ela pergunta o reajuste salarial e as premissas, busca as alíquotas oficiais da CBS e do IBS (citando fonte e ano), projeta os gastos fixos e estima a pressão sobre o preço.

Todo número vem com uma etiqueta: ERP (veio do Yzidro), PREMISSA (você informou), ESTIMATIVA (calculado pela skill) ou OFICIAL (alíquota de fonte oficial).

Pergunta de exemplo, se você quiser começar por ela: **"Quanto meus gastos fixos sobem com o reajuste e a reforma tributária?"**

## Antes de começar: o que você precisa

- Uma conta no Claude ou no ChatGPT, em um plano que aceite skills e conectores personalizados (veja as condições em cada passo a passo).
- O endereço do servidor do Yzidro MCP e a forma de autenticação. **Esses dados são fornecidos pela Domtec ao cliente.** Peça ao seu contato na Domtec. Este repositório não traz o endereço nem senha de ninguém.

## Baixar a skill (comece por aqui)

Baixe o arquivo pronto na página de downloads. Não é preciso clonar o repositório nem zipar pasta.

- Para o Claude: <a href="https://github.com/CaioPodcast/gastos-fixos-2027/releases/download/v1.0/gastos-fixos-2027.skill">gastos-fixos-2027.skill</a>
- Para o ChatGPT (ou se o Claude pedir ZIP): <a href="https://github.com/CaioPodcast/gastos-fixos-2027/releases/download/v1.0/gastos-fixos-2027.zip">gastos-fixos-2027.zip</a>
- Página da versão, com as notas: <a href="https://github.com/CaioPodcast/gastos-fixos-2027/releases/tag/v1.0">versão 1.0</a>

Se o link pedir login ou mostrar "página não encontrada", peça acesso ao repositório à Domtec ou peça que ela envie o arquivo. Os dois arquivos têm o mesmo conteúdo, só muda a extensão.

## Instalar no Claude

### 1. Instalar a skill

1. No Claude, abra **Customize** e entre em **Skills**.
2. Clique em **+** e depois em **+ Create skill**.
3. Escolha **Upload a skill** e envie o arquivo `gastos-fixos-2027.skill` (ou o `gastos-fixos-2027.zip`) que você baixou acima.
4. Ative a skill na lista.

Se a opção não aparecer: em **Settings**, **Capabilities**, ligue **Code execution and file creation** (em versões mais novas o nome é **Create and edit files**). Em planos Team e Enterprise, quem é Owner da organização precisa habilitar Skills em **Organization settings**, **Skills**.

### 2. Conectar o Yzidro MCP

**Planos Free, Pro e Max:**
1. Abra **Customize** e entre em **Connectors**.
2. Clique em **Add custom connector**.
3. Informe um nome (por exemplo, Yzidro) e o endereço do servidor que a Domtec forneceu.
4. Se a Domtec forneceu credenciais OAuth, preencha-as nas opções avançadas.
5. Clique em **Add** e depois em **Connect**, e faça o login do Yzidro na janela que abrir.

**Planos Team e Enterprise:**
1. Um Owner abre **Organization settings**, **Connectors**, clica em **Add**, escolhe **Custom** e **Web**, informa o endereço da Domtec e clica em **Add**.
2. Cada pessoa abre **Customize**, **Connectors**, localiza o conector marcado como **Custom** e clica em **Connect**.

### 3. Usar

Abra uma conversa nova, certifique-se de que o conector do Yzidro está ligado e escreva: **"Quanto meus gastos fixos sobem com o reajuste e a reforma tributária?"**. A skill começa sozinha.

## Instalar no ChatGPT

O ChatGPT só aceita skills e conectores personalizados em alguns planos, e depende da configuração do workspace. Se algo abaixo não aparecer para você, quem administra o workspace precisa liberar.

### 1. Instalar a skill

1. Na barra lateral, escolha **Plugins**.
2. Entre no **Plugin Directory** e abra a aba **Skills**.
3. Clique em **Add** ou **Create** e escolha **Upload from your computer**.
4. Envie o arquivo `gastos-fixos-2027.zip` que você baixou acima.

A OpenAI informa essa função para os planos Business, Enterprise, Healthcare e Edu. Uma skill enviada pelo navegador ou pelo celular precisa ser adicionada separadamente no app de computador. O ChatGPT faz uma verificação de segurança no arquivo enviado.

### 2. Conectar o Yzidro MCP

1. Um administrador do workspace habilita o modo desenvolvedor: em **Workspace Settings**, **Permissions & Roles**, **Connected Data** (plano Business), ou em **Settings**, **Apps**, **Advanced settings**, **Developer mode** (planos Enterprise e Edu).
2. Em **Settings**, **Apps** (ou **Workspace settings**, **Apps**), clique em **Create**.
3. Informe o nome, o endereço do servidor e a autenticação que a Domtec forneceu.
4. O aplicativo aparece como rascunho e depois em **Enabled Apps**, com o rótulo **Dev**. Ative-o na conversa.

### 3. Usar

Em uma conversa nova, ative a skill e o aplicativo do Yzidro e escreva: **"Quanto meus gastos fixos sobem com o reajuste e a reforma tributária?"**. Se a skill não começar sozinha, cole: "Use a skill gastos-fixos-2027. Confira o Yzidro MCP e comece pelo relatório 2025 x 2026."

## O que está nesta pasta

| Arquivo | Para que serve |
|---|---|
| `SKILL.md` | As instruções da skill, passo a passo |
| `scripts/relatorio_comparativo.py` | Monta a tabela 2025 x 2026 com a variação de cada grupo |
| `scripts/base_pessoal.py` | Escolhe a base de pessoal (folha do RH ou grupo 4.9) sem contar duas vezes |
| `scripts/calcular_impacto.py` | Projeta os gastos fixos de 2027 com a conta aberta |
| `scripts/impacto_preco.py` | Estima a pressão sobre o custo e o preço |
| `scripts/autoteste.py` | Roda o exemplo fictício de ponta a ponta e confere se os números fecham |
| `references/mcp-verificado.md` | O que já foi testado no Yzidro MCP e o que não existe nele |
| `references/aliquotas-oficiais.md` | Alíquotas oficiais conferidas em 15/12/2026, com a fonte |
| `exemplo/` | Exemplo com dados fictícios do fluxo completo, com folha vazia e com folha preenchida |
| `TESTE-CLIENTE.md` | Roteiro de teste controlado em cliente Domtec, para uso interno |
| `demo/` | A demonstração em GIF e o script que a gera |

## Avisos

- É uma simulação de planejamento. Não é consultoria tributária nem precificação fechada. Valide com o seu contador.
- Os exemplos da pasta `exemplo/` são fictícios. Nenhum número deles é do Yzidro ou de algum cliente.
- Se a base do Yzidro estiver defasada ou com meses sem dados, a skill avisa e mostra isso no relatório.
