# Template do Relatório de Auditoria (Fase 2)

O relatório é impresso **exatamente** neste formato, em texto, na conversa. Ele é a saída da Fase 2. A skill **não grava arquivo** nem cria pasta nesta fase: quem salvar o relatório faz isso fora da skill.

## Regras

1. **Ordem:** findings ordenados por severidade — todos os CRITICAL, depois HIGH, MEDIUM e LOW. Dentro da mesma severidade, pela ordem do catálogo (AP-01, AP-02, …).
2. **Localização exata:** cada finding tem `File:` com `caminho/relativo:linha` ou `caminho:inicio-fim`. Vários trechos do mesmo problema vão na mesma linha, separados por vírgula (`models.py:28, 47-50, 92`). Nunca "vários arquivos" ou linha aproximada — confira lendo o arquivo.
3. **Um finding por problema, não por ocorrência:** ocorrências do mesmo anti-pattern com a mesma correção ficam juntas.
4. **Mínimo, só para código ainda não refatorado:** 5 findings, com pelo menos 1 CRITICAL ou HIGH; se não chegar a isso, a auditoria foi superficial — releia os arquivos com o catálogo. Em projeto **já refatorado** (MVC / em camadas) não há mínimo: relate só o que existe, sem inventar finding nem inflar severidade. A severidade é sempre a do catálogo. Zero findings é resultado válido: o Summary fica zerado, a seção Findings diz `Nenhum finding.` e a última linha é `Phase 2 complete. No findings — nothing to refactor.`
5. **Summary** confere com a contagem real dos findings; **Total** = soma do Summary.
6. **Deprecated APIs:** a seção existe sempre; lista os usos encontrados (com o equivalente moderno) ou diz `Nenhum uso de API deprecated encontrado para <stack e versões>`. Cada linha listada contém a chamada deprecated exata — confira lendo a linha; consulta que não usa a API (ex.: `.all()`, `filter_by()` no lugar de `.get()`) não entra.
7. Descrição, impacto e recomendação em português, objetivos, sem repetir o título.
8. Havendo findings, a última linha é a pergunta de confirmação. Depois dela, **pare** e espere a resposta do usuário.

## Formato

```
================================
ARCHITECTURE AUDIT REPORT
================================
Project: <nome da pasta do projeto>
Stack:   <Linguagem> + <Framework e versão>
Files:   <N> analyzed | ~<linhas> lines of code

## Summary
CRITICAL: <n> | HIGH: <n> | MEDIUM: <n> | LOW: <n>

## Findings

### [CRITICAL] <Nome do anti-pattern> (AP-xx)
File: <arquivo:linha[, arquivo:linha-linha]>
Description: <o que está errado neste código, citando o trecho ou o nome da função>
Impact: <consequência concreta: o que pode ser explorado, quebrado ou dificultado>
Recommendation: <correção, citando o padrão do playbook (PB-xx)>

### [HIGH] <...> (AP-xx)
File: ...
Description: ...
Impact: ...
Recommendation: ...

### [MEDIUM] <...>
...

### [LOW] <...>
...

## Deprecated APIs
- <arquivo:linha> — <API deprecated> → <equivalente moderno>
(ou: Nenhum uso de API deprecated encontrado para <stack e versões>.)

================================
Total: <n> findings
================================

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
```

## Exemplo de finding bem escrito

```
### [CRITICAL] SQL Injection (AP-02)
File: models.py:28, 47-50, 109-111
Description: Queries montadas por concatenação com dados da requisição, ex.: "SELECT * FROM usuarios WHERE email = '" + email + "' AND senha = '" + senha + "'" em login_usuario.
Impact: Um email "' OR '1'='1' --" autentica sem a senha correta; qualquer parâmetro permite ler ou alterar tabelas.
Recommendation: Trocar toda concatenação por queries parametrizadas (PB-02) dentro dos models.
```

## Exemplo de finding ruim (não fazer)

```
### [MEDIUM] Código ruim
File: vários arquivos
Description: O código tem problemas de qualidade.
```
Problemas: sem anti-pattern do catálogo, sem linha, sem impacto, sem recomendação acionável.
