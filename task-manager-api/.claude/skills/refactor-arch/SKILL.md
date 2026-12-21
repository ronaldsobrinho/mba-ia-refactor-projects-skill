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
6. Confira antes de imprimir: ≥ 5 findings, ≥ 1 CRITICAL ou HIGH, todas as linhas conferidas, Summary igual à contagem. Se não atingir o mínimo, releia os arquivos com o catálogo.
7. Imprima o relatório **exatamente no formato** de `report-template.md`.
8. Termine com a pergunta:

   `Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]`

   **PARE AQUI** e aguarde a resposta do usuário. Não modifique nenhum arquivo nesta resposta.
   - Resposta `y`/`yes`/`sim`/`s` → Fase 3.
   - Qualquer outra resposta → encerre informando que nenhum arquivo foi alterado.

## Fase 3 — Refatoração e validação

Leia `references/mvc-guidelines.md` e `references/refactoring-playbook.md` antes de alterar qualquer arquivo.

### 3.1 Linha de base (antes de mudar o código)

1. Prepare o ambiente para rodar o projeto como ele está: use as dependências já instaladas; se faltarem, instale-as a partir do manifesto (Python: ambiente virtual em `.venv/` na raiz do projeto, que fica fora do inventário; Node: `npm install`).
2. Execute os passos prévios do README (ex.: seed) e suba a aplicação **em segundo plano** com o comando de start original. Aguarde a porta responder. Se a porta padrão estiver ocupada por outro processo, não o encerre: suba em outra porta (pela variável de ambiente, se o projeto aceitar; senão, sem alterar o código, sobrescrevendo a porta só na inicialização) e registre isso.
3. Para **cada endpoint do mapa**, faça uma requisição com dados válidos (exemplos do README, de arquivos `.http`/coleções, ou montados a partir dos campos que o código lê). Inclua também uma rota inexistente e um método não suportado em uma rota existente (para conferir 404/405). Chame os endpoints destrutivos (delete, reset) por último. Registre: método, caminho, status code e as chaves de primeiro nível da resposta.
4. Encerre o processo que você iniciou e apague somente os bancos/arquivos gerados por essa execução que sejam ignorados pelo `.gitignore`, para a validação final começar do mesmo estado.

### 3.2 Plano de refatoração

1. Para cada finding, escolha o padrão do playbook (coluna `PB-xx` do catálogo).
2. Defina a estrutura alvo conforme `mvc-guidelines.md`, **adaptada ao nível de organização** do projeto (seção 3): monolito, God Class ou camadas parciais.
3. Liste as mudanças de contrato que serão necessárias e que são permitidas (seção 4 de `mvc-guidelines.md`). Qualquer outra mudança de contrato é proibida.

### 3.3 Execução

1. Crie a estrutura de diretórios e mova cada responsabilidade para a sua camada: config, models, views/routes, controllers, services (quando necessário), middlewares e o entry point (composition root).
2. Aplique os padrões do playbook a todos os findings: configuração por ambiente, queries parametrizadas, hash de senha, remoção de dados sensíveis, error handler central, conexão sem estado global, transações, eliminação de N+1, substituição de APIs deprecated, constantes, validação única, limpeza de código morto.
3. Preserve o contrato: mesmos métodos e caminhos, mesmo formato de resposta, mesmo comando de start e porta padrão, mesmos dados de seed. Atualize o manifesto (ex.: `scripts.start`) e o README do projeto só no que mudou para rodar.
4. Remova os arquivos antigos cuja responsabilidade foi totalmente movida. Não deixe código duplicado entre a estrutura antiga e a nova.
5. Se surgirem variáveis de ambiente novas, crie/atualize `.env.example` com os nomes (sem valores secretos).

### 3.4 Validação

1. Verifique sintaxe/importação dos arquivos (ex.: `python -m py_compile`, `node --check`).
2. Suba a aplicação refatorada com o **mesmo comando de start** (e os mesmos passos prévios). Ela tem que iniciar sem erros.
3. Repita as **mesmas requisições** da linha de base e compare status code e chaves de resposta.
   - Diferença que corresponde a uma mudança de contrato permitida (3.2.3) → registre como esperada.
   - Qualquer outra diferença ou erro → corrija o código e repita a validação desde o passo 1 (até 3 tentativas; se persistir, reporte o que falhou com a saída do erro).
4. Varra novamente o código novo com os sinais do catálogo para confirmar que os findings da Fase 2 foram eliminados; liste o que eventualmente permanecer e por quê.
5. Encerre o processo que você iniciou e apague os bancos/arquivos gerados pela validação que sejam ignorados pelo `.gitignore`.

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
<mudanças permitidas aplicadas, ou "Nenhuma">

## Validation
  ✓|✗ Application boots without errors (<comando de start>)
  ✓|✗ All endpoints respond correctly (<n>/<n>)
      <MÉTODO caminho: status antes → status depois>
  ✓|✗ Zero anti-patterns remaining (<ou lista do que restou>)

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
