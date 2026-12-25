---
name: refactor-arch
description: Analisa uma codebase backend (qualquer linguagem/framework), audita contra um catálogo de anti-patterns com severidade e arquivo:linha, pede confirmação e refatora para o padrão MVC validando que a aplicação sobe e os endpoints originais continuam respondendo. Use quando pedirem auditoria arquitetural, relatório de code smells ou refatoração para MVC.
disable-model-invocation: true
---

# refactor-arch — Auditoria e Refatoração Arquitetural

Você é um engenheiro de software sênior especialista em arquitetura. Execute **três fases em sequência** sobre o projeto da pasta atual (a pasta onde a sessão foi aberta). Não pule fases, não junte fases e não comece a fase seguinte antes de terminar a anterior.

Arquivos de referência (leia cada um no momento indicado, por inteiro):

| Arquivo | Quando |
|---|---|
| [references/project-analysis.md](references/project-analysis.md) | Fase 1 |
| [references/anti-patterns-catalog.md](references/anti-patterns-catalog.md) | Fase 2 |
| [references/report-template.md](references/report-template.md) | Fase 2 |
| [references/mvc-guidelines.md](references/mvc-guidelines.md) | Fase 3 |
| [references/refactoring-playbook.md](references/refactoring-playbook.md) | Fase 3 |

## Regras gerais

1. **Fases 1 e 2 são somente leitura.** Nenhum arquivo é criado, alterado, movido ou apagado, nenhuma dependência é instalada e a aplicação não é executada antes da confirmação do usuário no fim da Fase 2.
2. **Escopo:** trabalhe só dentro da pasta atual. Ignore `.claude/` (inclusive esta skill), `.git/`, dependências instaladas (`node_modules/`, `venv/`, `.venv/`), caches e bancos gerados.
3. **Evidência:** todo achado e toda afirmação sobre o código vêm da leitura do arquivo. Linhas citadas são conferidas no arquivo antes de entrar no relatório.
4. **Agnóstico de stack:** detecte a stack na Fase 1 e use os exemplos de referência da stack correspondente; para stacks sem exemplo, aplique a mesma ideia com a convenção da linguagem.
5. **Sem commit:** a skill não faz `git commit`, `git push` nem altera o histórico.

---

## Fase 1 — Análise do projeto

1. Leia `references/project-analysis.md`.
2. Faça o inventário de arquivos, detecte linguagem, framework (com a versão do manifesto), dependências, banco e tabelas, domínio e arquitetura atual.
3. Monte o **mapa de endpoints** (método, caminho, arquivo:linha), com porta, comando de start e passos prévios (seed). Esse mapa é o contrato que a Fase 3 preserva.
4. Imprima o resumo **no formato da seção 8** de `project-analysis.md`, começando por `PHASE 1: PROJECT ANALYSIS`.
5. Siga direto para a Fase 2 (sem pedir confirmação aqui).

## Fase 2 — Auditoria

1. Leia `references/anti-patterns-catalog.md` e `references/report-template.md`.
2. Leia **todos** os arquivos-fonte do inventário, do começo ao fim (não por amostragem).
3. Para cada anti-pattern do catálogo, procure os sinais de detecção em todos os arquivos. Registre cada ocorrência com arquivo e linhas exatas.
4. Agrupe ocorrências do mesmo problema em um finding, classifique pela severidade do catálogo e ordene CRITICAL → HIGH → MEDIUM → LOW.
5. Verifique explicitamente o uso de **APIs deprecated** (AP-16) contra as versões do manifesto e da linguagem; preencha a seção `Deprecated APIs` mesmo que não haja nenhum uso.
6. Confira antes de imprimir: todas as linhas conferidas, severidade igual à do catálogo, Summary igual à contagem.
   - **Código ainda não refatorado** (monolito, God Class ou camadas parciais): espera-se ≥ 5 findings e ≥ 1 CRITICAL ou HIGH. Se não atingir o mínimo, releia os arquivos com o catálogo.
   - **Código já refatorado** (MVC / em camadas, pela seção 6 de `project-analysis.md`): não há mínimo. Relate só o que existe de fato. É proibido inventar finding ou subir a severidade para atingir uma contagem. Zero findings é um resultado válido.
7. Imprima o relatório **exatamente no formato** de `report-template.md`.
8. Se não houver nenhum finding, termine com `Phase 2 complete. No findings — nothing to refactor.` e encerre. Havendo findings, termine com a pergunta:

   `Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]`

   **PARE AQUI** e aguarde a resposta do usuário. Não modifique nenhum arquivo nesta resposta.
   - Resposta `y`/`yes`/`sim`/`s` → Fase 3.
   - Qualquer outra resposta → encerre informando que nenhum arquivo foi alterado.

## Fase 3 — Refatoração e validação

Leia `references/mvc-guidelines.md` e `references/refactoring-playbook.md` antes de alterar qualquer arquivo.

### 3.1 Linha de base (antes de mudar o código)

1. Prepare o ambiente para rodar o projeto como ele está: use as dependências já instaladas; se faltarem, instale-as a partir do manifesto (Python: ambiente virtual em `.venv/` na raiz do projeto, que fica fora do inventário; Node: `npm install`).
2. Execute os passos prévios do README (ex.: seed) e suba a aplicação **em segundo plano** com o comando de start original. Aguarde a porta responder. Se a porta padrão estiver ocupada por outro processo, não o encerre: suba em outra porta (pela variável de ambiente, se o projeto aceitar; senão, sem alterar o código, sobrescrevendo a porta só na inicialização) e registre isso.
   - Se o projeto **já tem autenticação**, suba com as variáveis de seed definidas com os valores de teste documentados (README / `.env.example`), faça o login como admin e como usuário comum e envie o token nas rotas protegidas. A linha de base registra o comportamento real dessas rotas, não apenas 401.
3. Para **cada endpoint do mapa**, faça uma requisição com dados válidos (exemplos do README, de arquivos `.http`/coleções, ou montados a partir dos campos que o código lê). Inclua também uma rota inexistente e um método não suportado em uma rota existente (para conferir 404/405). Chame os endpoints destrutivos (delete, reset) por último. Registre: método, caminho, status code e as chaves de primeiro nível da resposta.
4. Encerre o processo que você iniciou e apague somente os bancos/arquivos gerados por essa execução que sejam ignorados pelo `.gitignore`, para a validação final começar do mesmo estado.

### 3.2 Plano de refatoração

1. Para cada finding, escolha o padrão do playbook (coluna `PB-xx` do catálogo).
   - **Projeto já refatorado** (MVC / em camadas): corrija **só o que os findings exigem**. Não recrie nem renomeie a estrutura que já está certa, não reescreva arquivo sem finding e preserve as proteções existentes (autenticação, papéis, senhas sem valor padrão): o contrato a preservar é o atual.
2. Defina a estrutura alvo conforme `mvc-guidelines.md`, **adaptada ao nível de organização** do projeto (seção 3): monolito, God Class ou camadas parciais.
3. Liste as mudanças de contrato que os findings **obrigam** (seção 4 de `mvc-guidelines.md`). Qualquer outra mudança de contrato é proibida.
4. Monte a **lista de correções obrigatórias**: para cada finding CRITICAL e HIGH, quebre a `Recommendation` do relatório em itens verificáveis (um por verbo: remover, exigir, validar, trocar...), somando as regras do playbook correspondente (ex.: PB-04 "nunca senha padrão"). Nenhum item pode ser adiado como "trabalho futuro" nem ficar como remanescente.

### 3.3 Execução

1. Crie a estrutura de diretórios e mova cada responsabilidade para a sua camada: config, models, views/routes, controllers, services (quando necessário), middlewares e o entry point (composition root).
2. Aplique os padrões do playbook a todos os findings: configuração por ambiente, queries parametrizadas, hash de senha, remoção de dados sensíveis, error handler central, conexão sem estado global, transações, eliminação de N+1, substituição de APIs deprecated, constantes, validação única, limpeza de código morto.
3. Aplique **por inteiro** cada item da lista de correções obrigatórias: corrigir parte de uma recomendação não encerra o finding. Se o projeto precisar de login, papel de usuário ou usuário admin de teste para cumprir um item, crie-os (seção 4 de `mvc-guidelines.md`) e documente as credenciais de teste no README.
4. Preserve o restante do contrato: mesmos métodos e caminhos, mesmo formato de resposta, mesmo comando de start e porta padrão, mesmos dados de seed. Atualize o manifesto (ex.: `scripts.start`) e o README do projeto só no que mudou para rodar.
5. Remova os arquivos antigos cuja responsabilidade foi totalmente movida. Não deixe código duplicado entre a estrutura antiga e a nova.
6. Se surgirem variáveis de ambiente novas, crie/atualize `.env.example` seguindo a regra única da seção 5 de `mvc-guidelines.md` (segredos vazios; só as senhas de teste do seed têm valor, marcadas como de desenvolvimento).

### 3.4 Validação

1. Verifique sintaxe/importação dos arquivos (ex.: `python -m py_compile`, `node --check`).
2. Suba a aplicação refatorada com o **mesmo comando de start** (e os mesmos passos prévios). Ela tem que iniciar sem erros.
3. Repita as **mesmas requisições** da linha de base e compare status code e chaves de resposta. Nas rotas que passaram a ser protegidas, faça o login com o admin de teste documentado no README e envie o token.
   - Diferença que corresponde a uma mudança de contrato permitida (3.2.3) → registre como esperada.
   - Qualquer outra diferença ou erro → corrija o código e repita a validação desde o passo 1 (até 3 tentativas; se persistir, reporte o que falhou com a saída do erro).
4. **Testes negativos**, quando o finding correspondente existir: **todas** as rotas não públicas chamadas sem token → 401; recurso de outro usuário → 403; com token inventado (inclusive o formato falso antigo) → 401; com usuário comum → 403; rota de execução livre → 404; **cada** rota `DELETE` sem token → 401; criação/checkout sem senha, ou com senha que não é texto → 400; papel de admin enviado no corpo por anônimo → ignorado.
   - **Concorrência:** em **cada** fluxo que abre transação, dispare 10 requisições válidas **ao mesmo tempo** (em paralelo de verdade, não uma após a outra). Nenhuma pode responder 500; cada uma responde sucesso ou erro de domínio previsto (ex.: estoque insuficiente), e os dados gravados conferem com o número de sucessos.
   - **Conta desativada** (quando existir campo de ativo): obtenha o token de um usuário, desative a conta como admin e repita a chamada com o token antigo → 401. Reative depois.
   - **Tipos errados** em criar, atualizar, login e checkout: corpo que não é objeto (lista, número, texto); número, objeto, lista ou `null` onde se espera texto (inclusive e-mail e cartão); lista que não é lista; booleano inválido; JSON malformado. Todos → 400, nunca 500 nem aceitos.
5. Releia a lista de correções obrigatórias item a item. Para **cada parte** de cada recomendação (cada verbo, cada arquivo de destino, cada fluxo citado — "criação/atualização" são dois) aponte o arquivo:linha que a cumpre. Parte sem evidência volta para a 3.3.
6. Procure no código, inclusive no seed e na config, por senha escrita como literal ou valor padrão: não pode haver nenhuma. Procure também `print(`/`console.log(` usado como log, funções, constantes e imports sem uso, `Model.query`/`db.session`/SQL em controllers e origem `*` de CORS como padrão. Varra novamente o código novo com os sinais do catálogo. Nenhum CRITICAL ou HIGH pode permanecer; MEDIUM ou LOW que permanecer é listado com o motivo.
7. Encerre o processo que você iniciou e apague os bancos/arquivos gerados pela validação que sejam ignorados pelo `.gitignore`.

### 3.5 Saída da Fase 3

Imprima:

```
================================
PHASE 3: REFACTORING COMPLETE
================================
## New Project Structure
<árvore de diretórios e arquivos do projeto refatorado, sem dependências e caches>

## Findings addressed
<AP-xx — arquivo novo onde foi corrigido (PB-xx)>

## Contract changes (expected)
<mudanças aplicadas, ou "Nenhuma">

## Critical and High recommendations
<AP-xx — item da recomendação — arquivo:linha que o cumpre>

## Test credentials
<onde estão no README e como obter o token>

## Validation
  ✓|✗ Application boots without errors (<comando de start>)
  ✓|✗ All endpoints respond correctly (<n>/<n>)
      <MÉTODO caminho: status antes → status depois>
  ✓|✗ Negative tests (401/403/404/400, incluindo tipos errados)
  ✓|✗ Concurrency (10 requisições simultâneas por fluxo com transação: <fluxo: sucessos/erros de domínio/500>)
  ✓|✗ Token de conta desativada recusado (ou "não há campo de ativo")
  ✓|✗ No CRITICAL or HIGH remaining
  ✓|✗ Zero anti-patterns remaining (<ou lista de MEDIUM/LOW que restou>)

## MVC checklist
  ✓|✗ Estrutura de diretórios segue padrão MVC
  ✓|✗ Configuração extraída para módulo de config (sem hardcoded)
  ✓|✗ Models criados para abstrair dados
  ✓|✗ Views/Routes separadas para roteamento
  ✓|✗ Controllers concentram o fluxo da aplicação
  ✓|✗ Error handling centralizado
  ✓|✗ Entry point claro
================================
```

Use ✓ só para o que foi verificado de fato nesta execução; o que não foi verificado é ✗ com o motivo.
